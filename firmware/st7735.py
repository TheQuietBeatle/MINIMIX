"""Small ST7735 driver for the 1.8 inch 128 x 160 screen, used sideways (160 x 128)."""
import framebuf
import time

WIDTH = 160
HEIGHT = 128

# Screens sold as "1.8 inch ST7735" differ slightly. If the picture is upside
# down, use ROTATION = 0xA0. If red and blue are swapped, change BGR to 0x00.
# If there is a strip of coloured noise on two edges, set the offsets to 1 and 2
# (or 2 and 1).
ROTATION = 0x60
BGR = 0x08
X_OFFSET = 0
Y_OFFSET = 0


def rgb(r, g, b):
    """A colour in the byte order the screen wants."""
    c = ((r & 0xF8) << 8) | ((g & 0xFC) << 3) | (b >> 3)
    return ((c & 0xFF) << 8) | (c >> 8)


class ST7735(framebuf.FrameBuffer):
    def __init__(self, spi, cs, dc, rst):
        self.spi = spi
        self.cs = cs
        self.dc = dc
        self.buf = bytearray(WIDTH * HEIGHT * 2)
        self.view = memoryview(self.buf)
        super().__init__(self.buf, WIDTH, HEIGHT, framebuf.RGB565)
        self._glyph_buf = bytearray(8)
        self._glyph = framebuf.FrameBuffer(self._glyph_buf, 8, 8, framebuf.MONO_HLSB)

        cs(1)
        rst(1)
        time.sleep_ms(10)
        rst(0)
        time.sleep_ms(10)
        rst(1)
        time.sleep_ms(150)
        self._cmd(0x01)  # software reset
        time.sleep_ms(150)
        self._cmd(0x11)  # wake up
        time.sleep_ms(200)
        self._cmd(0xB1, b"\x01\x2c\x2d")  # frame rate
        self._cmd(0xB2, b"\x01\x2c\x2d")
        self._cmd(0xB3, b"\x01\x2c\x2d\x01\x2c\x2d")
        self._cmd(0xB4, b"\x07")
        self._cmd(0xC0, b"\xa2\x02\x84")  # power
        self._cmd(0xC1, b"\xc5")
        self._cmd(0xC2, b"\x0a\x00")
        self._cmd(0xC3, b"\x8a\x2a")
        self._cmd(0xC4, b"\x8a\xee")
        self._cmd(0xC5, b"\x0e")
        self._cmd(0x20)  # colours not inverted
        self._cmd(0x3A, b"\x05")  # 16 bits per pixel
        self._cmd(0x36, bytes([ROTATION | BGR]))
        self._cmd(0x13)
        time.sleep_ms(10)
        self.fill(0)
        self.show(0, HEIGHT)
        self._cmd(0x29)  # display on
        time.sleep_ms(100)

    def _cmd(self, command, data=None):
        self.dc(0)
        self.cs(0)
        self.spi.write(bytes([command]))
        if data:
            self.dc(1)
            self.spi.write(data)
        self.cs(1)

    def show(self, y, h):
        """Send rows y to y + h - 1 to the screen."""
        x0 = X_OFFSET
        x1 = X_OFFSET + WIDTH - 1
        y0 = Y_OFFSET + y
        y1 = y0 + h - 1
        self._cmd(0x2A, bytes([0, x0, 0, x1]))
        self._cmd(0x2B, bytes([0, y0, 0, y1]))
        self._cmd(0x2C, self.view[y * WIDTH * 2 : (y + h) * WIDTH * 2])

    def big_text(self, text, x, y, colour):
        """Text at double size, 16 x 16 pixels per letter."""
        for ch in text:
            self._glyph.fill(0)
            self._glyph.text(ch, 0, 0, 1)
            for row in range(8):
                bits = self._glyph_buf[row]
                if bits:
                    for col in range(8):
                        if bits & (0x80 >> col):
                            self.fill_rect(x + col * 2, y + row * 2, 2, 2, colour)
            x += 16
