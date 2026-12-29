# MINIMIX

A 21 x 5 cm USB MIDI desk for mixing music, built around a Raspberry Pi Pico W: 5 endless knobs, 8 buttons, a jog dial and a 1.8 inch screen that shows the knob values.

![Main board, top and bottom](pcb/preview.png)

## What is here

| Folder | Contents |
|---|---|
| [`firmware/`](firmware) | MicroPython code for the Pico W. All three files go on the board. |
| [`wiring/`](wiring) | Every wire, numbered ([`wiring.md`](wiring/wiring.md)), and the diagrams. `spec.json` is the source for the pins, the diagrams and the circuit board. |
| [`pcb/`](pcb) | The circuit board: gerbers to order, Fusion files, a paper test sheet, and the scripts that generate them. Start with [its README](pcb/README.md). |

## Put the firmware on

1. Hold BOOTSEL, plug in the Pico W, and copy the current **Pico W** MicroPython file (1.23 or newer) from https://micropython.org/download/RPI_PICO_W/ onto the drive that appears.
2. On the computer, with Python installed, run `pip install mpremote`, then `mpremote mip install usb-device-midi`.
3. In the `firmware` folder run `mpremote cp pins.py st7735.py main.py :` and unplug and replug the board.
4. The screen shows READY, and USB at the top right once the computer has opened it.

To edit the files later, hold PAGE while plugging in. That starts the desk without MIDI.

## MIDI

| Control | Message |
|---|---|
| Volume, Pan, Send, Gain, EQ | CC 20, 21, 22, 23, 24, value 0-127, channel = page 1 to 4 |
| Mute, Solo, Undo, Play, Stop, Rec, Loop, jog push | CC 102 to 109, channel 1, 127 pressed, 0 released |
| Jog dial | CC 110, channel 1, 1 = right, 127 = left |
| Page | nothing, it only changes the page |

## Buttons and knob pushes

Each switch sits between its row wire and a 1N4148 diode. The diode's stripe goes to the column wire.

| | GP12 | GP13 | GP14 | GP15 |
|---|---|---|---|---|
| **GP21** | Mute | Solo | Page | Undo |
| **GP22** | Play | Stop | Rec | Loop |
| **GP26** | Volume push | Pan push | Send push | Gain push |
| **GP27** | EQ push | Jog push | | |

## If something is off

| What you see | Change |
|---|---|
| A knob goes the wrong way | its entry in `REVERSED` in `main.py` |
| A knob needs two clicks per step | `COUNTS_PER_CLICK = 2` in `main.py` |
| Picture upside down | `ROTATION = 0xA0` in `st7735.py` |
| Red and blue swapped | `BGR = 0x00` in `st7735.py` |
| Noise along two edges | `X_OFFSET`, `Y_OFFSET` in `st7735.py` |
| NO USB LIB on the screen | step 2 above |

## Status

Not yet tried on real hardware or in a DAW. The firmware has only run against a simulated Pico W, and the board has not been made. Have someone who knows electronics look over the wiring and the board before you power or order anything.

## Licence

MIT, see [LICENSE](LICENSE).
