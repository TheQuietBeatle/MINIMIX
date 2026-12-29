"""Mini Mix Desk: 5 knobs, 8 buttons, a jog dial and a screen, as a USB MIDI device.

Needs MicroPython 1.23 or newer for the Pico W and the usb-device-midi package.
Every pin number comes from pins.py. Hold PAGE while plugging in to skip MIDI.
"""
import time

import machine
from machine import Pin, SPI

import pins
from st7735 import ST7735, WIDTH, rgb

# ---- Settings you may want to change ----------------------------------------
COUNTS_PER_CLICK = 4  # use 2 if a knob needs two clicks for one step
REVERSED = (False, False, False, False, False, False)  # knobs 1-5, jog
FAST_CLICK_MS = 30  # clicks closer together than this count as FAST_STEP
FAST_STEP = 4
DEBOUNCE_MS = 8
SCAN_MS = 2
FEEDBACK_PAUSE_MS = 300  # ignore the computer this long after a knob moved

PAGES = 4
KNOB_NAMES = ("VOL", "PAN", "SEND", "GAIN", "EQ")
KNOB_CC = (20, 21, 22, 23, 24)
KNOB_RESET = (100, 64, 0, 64, 64)
JOG = 5
JOG_CC = 110

# Rows and columns of the button matrix. A number is a push on that knob.
KEYS = (
    ("MUTE", "SOLO", "PAGE", "UNDO"),
    ("PLAY", "STOP", "REC", "LOOP"),
    (0, 1, 2, 3),
    (4, "JOG PUSH", None, None),
)
BUTTON_CC = {
    "MUTE": 102,
    "SOLO": 103,
    "UNDO": 104,
    "PLAY": 105,
    "STOP": 106,
    "REC": 107,
    "LOOP": 108,
    "JOG PUSH": 109,
}

BLACK = 0
WHITE = rgb(255, 255, 255)
CYAN = rgb(127, 227, 242)
GREY = rgb(50, 58, 70)
ORANGE = rgb(255, 140, 40)

HEADER_H = 18
ROW_H = 18
FOOTER_Y = HEADER_H + 5 * ROW_H
FOOTER_H = 128 - FOOTER_Y
HEADER = 5  # screen band numbers: 0-4 are the knob rows
FOOTER = 6


class Encoder:
    """Counts turns in pin interrupts, so nothing is lost while the screen draws."""

    # Index is previous AB, then new AB.
    TABLE = (0, 1, -1, 0, -1, 0, 0, 1, 1, 0, 0, -1, 0, -1, 1, 0)

    def __init__(self, pin_a, pin_b, reverse):
        self.a = Pin(pin_a, Pin.IN, Pin.PULL_UP)
        self.b = Pin(pin_b, Pin.IN, Pin.PULL_UP)
        self.sign = -1 if reverse else 1
        self.state = (self.a() << 1) | self.b()
        self.count = 0
        self.used = 0
        handler = self._edge  # made once here: interrupts must not use memory
        both = Pin.IRQ_RISING | Pin.IRQ_FALLING
        self.a.irq(handler=handler, trigger=both, hard=True)
        self.b.irq(handler=handler, trigger=both, hard=True)

    def _edge(self, _pin):
        s = ((self.state << 2) & 15) | (self.a() << 1) | self.b()
        self.state = s & 3
        self.count += self.TABLE[s]

    def clicks(self):
        """Clicks since the last call, right is positive."""
        irq = machine.disable_irq()
        count = self.count
        state = self.state
        machine.enable_irq(irq)
        diff = count - self.used
        if diff == 0:
            return 0
        n = COUNTS_PER_CLICK
        if state == 3:
            # Resting in a click: round, so a missed edge cannot add up.
            steps = (abs(diff) + n // 2) // n
            self.used = count
        else:
            steps = abs(diff) // n
            self.used += steps * n if diff > 0 else -steps * n
        return steps * self.sign if diff > 0 else -steps * self.sign


class Matrix:
    """4 x 4 switches with a diode each. One column is low at a time."""

    def __init__(self, rows, cols):
        self.rows = [Pin(p, Pin.IN, Pin.PULL_UP) for p in rows]
        self.cols = [Pin(p, Pin.OPEN_DRAIN, value=1) for p in cols]
        self.down = [[False] * len(cols) for _ in rows]
        self.changed = [[0] * len(cols) for _ in rows]

    def raw(self, r, c):
        self.cols[c](0)
        time.sleep_us(5)
        pressed = not self.rows[r]()
        self.cols[c](1)
        time.sleep_us(20)
        return pressed

    def scan(self, now):
        """List of (row, column, pressed) for keys that changed."""
        events = []
        for c, col in enumerate(self.cols):
            col(0)
            time.sleep_us(5)
            for r, row in enumerate(self.rows):
                pressed = not row()
                if pressed != self.down[r][c]:
                    if time.ticks_diff(now, self.changed[r][c]) >= DEBOUNCE_MS:
                        self.down[r][c] = pressed
                        self.changed[r][c] = now
                        events.append((r, c, pressed))
            col(1)
            time.sleep_us(20)  # let the rows rise again before the next column
        return events


class Desk:
    def __init__(self, screen, encoders, matrix):
        self.screen = screen
        self.encoders = encoders
        self.matrix = matrix
        self.midi = None
        self.page = 0
        self.values = [list(KNOB_RESET) for _ in range(PAGES)]
        self.touched = [[None] * 5 for _ in range(PAGES)]
        self.unsent = [[False] * 5 for _ in range(PAGES)]
        self.queue = []  # button and jog messages waiting for USB
        self.last_click = [0] * 5
        self.last_scan = time.ticks_ms()
        self.message = "READY"
        self.online = False
        self.redraw = set(range(7))

    # ---- Input ---------------------------------------------------------------
    def set_value(self, knob, value, now):
        self.touched[self.page][knob] = now
        value = max(0, min(127, value))
        if value != self.values[self.page][knob]:
            self.values[self.page][knob] = value
            self.unsent[self.page][knob] = True
            self.redraw.add(knob)

    def say(self, text):
        if text != self.message:
            self.message = text
            self.redraw.add(FOOTER)

    def read_knobs(self, now):
        for k in range(5):
            clicks = self.encoders[k].clicks()
            if clicks:
                gap = time.ticks_diff(now, self.last_click[k]) // abs(clicks)
                self.last_click[k] = now
                step = FAST_STEP if 0 <= gap < FAST_CLICK_MS else 1
                self.set_value(k, self.values[self.page][k] + clicks * step, now)
        clicks = self.encoders[JOG].clicks()
        if clicks:
            self.say("JOG RIGHT" if clicks > 0 else "JOG LEFT")
            for _ in range(min(abs(clicks), 8)):
                self.queue.append((0, JOG_CC, 1 if clicks > 0 else 127))

    def read_buttons(self, now):
        for r, c, pressed in self.matrix.scan(now):
            key = KEYS[r][c]
            if key is None:
                continue
            if key in BUTTON_CC:
                self.queue.append((0, BUTTON_CC[key], 127 if pressed else 0))
                if pressed:
                    self.say(key)
            elif pressed and key == "PAGE":
                self.page = (self.page + 1) % PAGES
                self.redraw.update(range(6))
                self.say("PAGE %d" % (self.page + 1))
            elif pressed:
                self.set_value(key, KNOB_RESET[key], now)
                self.say(KNOB_NAMES[key] + " RESET")

    # ---- MIDI ----------------------------------------------------------------
    def received(self, channel, controller, value):
        """A control change from the computer."""
        if channel >= PAGES or controller not in KNOB_CC:
            return
        k = KNOB_CC.index(controller)
        t = self.touched[channel][k]
        if t is not None and time.ticks_diff(time.ticks_ms(), t) < FEEDBACK_PAUSE_MS:
            return
        self.touched[channel][k] = None
        self.values[channel][k] = value
        self.unsent[channel][k] = False
        if channel == self.page:
            self.redraw.add(k)

    def _cc(self, channel, controller, value):
        return self.midi.send_event(0xB, 0xB0 | channel, controller, value)

    def send(self):
        online = self.midi is not None and self.midi.is_open()
        if online != self.online:
            self.online = online
            self.redraw.add(HEADER)
        if not online:
            self.queue.clear()
            for page in self.unsent:
                for k in range(5):
                    page[k] = False
            return
        while self.queue:
            if not self._cc(*self.queue[0]):
                return  # USB is busy, try again on the next round
            self.queue.pop(0)
        for p in range(PAGES):
            for k in range(5):
                if self.unsent[p][k]:
                    if not self._cc(p, KNOB_CC[k], self.values[p][k]):
                        return
                    self.unsent[p][k] = False

    # ---- Screen --------------------------------------------------------------
    def draw_one(self):
        """Draw one changed band, so buttons are still read in between."""
        if not self.redraw:
            return
        band = min(self.redraw)
        self.redraw.discard(band)
        s = self.screen
        if band == HEADER:
            s.fill_rect(0, 0, WIDTH, HEADER_H, GREY)
            s.big_text("PAGE %d" % (self.page + 1), 4, 1, WHITE)
            s.text("USB" if self.online else "---", 130, 5, CYAN if self.online else ORANGE)
            s.show(0, HEADER_H)
        elif band == FOOTER:
            s.fill_rect(0, FOOTER_Y, WIDTH, FOOTER_H, GREY)
            s.big_text(self.message[:10], 0, FOOTER_Y + 2, ORANGE)
            s.show(FOOTER_Y, FOOTER_H)
        else:
            y = HEADER_H + band * ROW_H
            v = self.values[self.page][band]
            s.fill_rect(0, y, WIDTH, ROW_H, BLACK)
            s.big_text(KNOB_NAMES[band], 2, y + 1, CYAN)
            s.fill_rect(69, y + 6, 40, 6, GREY)
            if KNOB_NAMES[band] == "PAN":
                x = 69 + v * 39 // 127
                s.fill_rect(min(x, 89), y + 6, abs(x - 89) + 1, 6, WHITE)
                text = "C" if v == 64 else ("L%d" % (64 - v) if v < 64 else "R%d" % (v - 64))
            else:
                s.fill_rect(69, y + 6, v * 40 // 127, 6, WHITE)
                text = str(v)
            s.big_text(text, WIDTH - 16 * len(text), y + 1, WHITE)
            s.show(y, ROW_H)

    def step(self):
        now = time.ticks_ms()
        self.read_knobs(now)
        if time.ticks_diff(now, self.last_scan) >= SCAN_MS:
            self.last_scan = now
            self.read_buttons(now)
        self.send()
        self.draw_one()


def start_midi(desk):
    import usb.device
    from usb.device.midi import MIDIInterface

    class DeskMIDI(MIDIInterface):
        def on_control_change(self, channel, controller, value):
            desk.received(channel, controller, value)

    midi = DeskMIDI(rxlen=64, txlen=64)
    # builtin_driver keeps the normal serial port, so Thonny still works.
    usb.device.get().init(midi, builtin_driver=True)
    desk.midi = midi


def make_desk():
    # The bus comes first: SPI0 also claims GP16 as its input, and GP16 is the
    # screen's data/command pin here, so that pin must be set up afterwards.
    spi = SPI(0, baudrate=15_000_000, sck=Pin(pins.PIN_TFT_SCK), mosi=Pin(pins.PIN_TFT_MOSI))
    screen = ST7735(
        spi,
        cs=Pin(pins.PIN_TFT_CS, Pin.OUT, value=1),
        dc=Pin(pins.PIN_TFT_DC, Pin.OUT, value=1),
        rst=Pin(pins.PIN_TFT_RST, Pin.OUT, value=1),
    )
    pairs = (
        (pins.PIN_VOLUME_A, pins.PIN_VOLUME_B),
        (pins.PIN_PAN_A, pins.PIN_PAN_B),
        (pins.PIN_SEND_A, pins.PIN_SEND_B),
        (pins.PIN_GAIN_A, pins.PIN_GAIN_B),
        (pins.PIN_EQ_A, pins.PIN_EQ_B),
        (pins.PIN_JOG_A, pins.PIN_JOG_B),
    )
    encoders = [Encoder(a, b, REVERSED[i]) for i, (a, b) in enumerate(pairs)]
    matrix = Matrix(
        (pins.PIN_ROW1, pins.PIN_ROW2, pins.PIN_ROW3, pins.PIN_ROW4),
        (pins.PIN_COL1, pins.PIN_COL2, pins.PIN_COL3, pins.PIN_COL4),
    )
    return Desk(screen, encoders, matrix)


def main():
    desk = make_desk()
    if desk.matrix.raw(0, 2):  # PAGE held while plugging in
        desk.message = "NO MIDI"
    else:
        try:
            start_midi(desk)
        except ImportError:
            desk.message = "NO USB LIB"  # install usb-device-midi, see README
    while True:
        desk.step()


if __name__ == "__main__":
    main()
