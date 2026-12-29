# Wiring — Mini Mix Desk

**Board:** Raspberry Pi Pico W (RP2040 + CYW43439)  

## Bill of materials

| ID | Part | Value / part no. | Notes |
|---|---|---|---|
| ENC1 | Volume knob | EC11 | D-shaft, 20 clicks, with push. Bare 5-leg part: C is the middle of the three legs, S1 and S2 are the pair on the other side |
| ENC2 | Pan knob | EC11 | D-shaft, 20 clicks, with push. Bare 5-leg part: C is the middle of the three legs, S1 and S2 are the pair on the other side |
| ENC3 | Send knob | EC11 | D-shaft, 20 clicks, with push. Bare 5-leg part: C is the middle of the three legs, S1 and S2 are the pair on the other side |
| ENC4 | Gain knob | EC11 | D-shaft, 20 clicks, with push. Bare 5-leg part: C is the middle of the three legs, S1 and S2 are the pair on the other side |
| ENC5 | EQ knob | EC11 | D-shaft, 20 clicks, with push. Bare 5-leg part: C is the middle of the three legs, S1 and S2 are the pair on the other side |
| ENC6 | Jog dial | EC11 | D-shaft, 20 clicks, with push. Bare 5-leg part: C is the middle of the three legs, S1 and S2 are the pair on the other side |
| SW1 | Mute button | 12x12x7.3 mm | 4-leg part: use two legs from diagonal corners |
| D1 | Mute diode | 1N4148 | Stripe (K) goes to the column wire |
| SW2 | Solo button | 12x12x7.3 mm | 4-leg part: use two legs from diagonal corners |
| D2 | Solo diode | 1N4148 | Stripe (K) goes to the column wire |
| SW3 | Page button | 12x12x7.3 mm | 4-leg part: use two legs from diagonal corners |
| D3 | Page diode | 1N4148 | Stripe (K) goes to the column wire |
| SW4 | Undo button | 12x12x7.3 mm | 4-leg part: use two legs from diagonal corners |
| D4 | Undo diode | 1N4148 | Stripe (K) goes to the column wire |
| SW5 | Play button | 12x12x7.3 mm | 4-leg part: use two legs from diagonal corners |
| D5 | Play diode | 1N4148 | Stripe (K) goes to the column wire |
| SW6 | Stop button | 12x12x7.3 mm | 4-leg part: use two legs from diagonal corners |
| D6 | Stop diode | 1N4148 | Stripe (K) goes to the column wire |
| SW7 | Rec button | 12x12x7.3 mm | 4-leg part: use two legs from diagonal corners |
| D7 | Rec diode | 1N4148 | Stripe (K) goes to the column wire |
| SW8 | Loop button | 12x12x7.3 mm | 4-leg part: use two legs from diagonal corners |
| D8 | Loop diode | 1N4148 | Stripe (K) goes to the column wire |
| D9 | Volume push diode | 1N4148 | Stripe (K) goes to the column wire |
| D10 | Pan push diode | 1N4148 | Stripe (K) goes to the column wire |
| D11 | Send push diode | 1N4148 | Stripe (K) goes to the column wire |
| D12 | Gain push diode | 1N4148 | Stripe (K) goes to the column wire |
| D13 | Eq push diode | 1N4148 | Stripe (K) goes to the column wire |
| D14 | Jog push diode | 1N4148 | Stripe (K) goes to the column wire |
| TFT1 | ST7735 screen | 8-pin SPI | 1.8 inch, 128 x 160. A0 is data/command, SDA is SPI data in. 60 mA is an allowance, the shop gives no figure |

## Connections (one row per physical wire — numbers match the diagram)

| # | From | To | Net | Purpose |
|---|---|---|---|---|
| 1 | `BOARD.GP0` | `ENC1.A` |  | Volume knob turn, input with pull-up |
| 2 | `BOARD.GP1` | `ENC1.B` |  | Volume knob turn, input with pull-up |
| 3 | `BOARD.GND` | `ENC1.C` |  | Volume knob common |
| 4 | `BOARD.GP2` | `ENC2.A` |  | Pan knob turn, input with pull-up |
| 5 | `BOARD.GP3` | `ENC2.B` |  | Pan knob turn, input with pull-up |
| 6 | `BOARD.GND` | `ENC2.C` |  | Pan knob common |
| 7 | `BOARD.GP4` | `ENC3.A` |  | Send knob turn, input with pull-up |
| 8 | `BOARD.GP5` | `ENC3.B` |  | Send knob turn, input with pull-up |
| 9 | `BOARD.GND` | `ENC3.C` |  | Send knob common |
| 10 | `BOARD.GP6` | `ENC4.A` |  | Gain knob turn, input with pull-up |
| 11 | `BOARD.GP7` | `ENC4.B` |  | Gain knob turn, input with pull-up |
| 12 | `BOARD.GND` | `ENC4.C` |  | Gain knob common |
| 13 | `BOARD.GP8` | `ENC5.A` |  | EQ knob turn, input with pull-up |
| 14 | `BOARD.GP9` | `ENC5.B` |  | EQ knob turn, input with pull-up |
| 15 | `BOARD.GND` | `ENC5.C` |  | EQ knob common |
| 16 | `BOARD.GP10` | `ENC6.A` |  | Jog dial turn, input with pull-up |
| 17 | `BOARD.GP11` | `ENC6.B` |  | Jog dial turn, input with pull-up |
| 18 | `BOARD.GND` | `ENC6.C` |  | Jog dial common |
| 19 | `BOARD.GP21` | `SW1.1` | ROW1 | Row 1, input with pull-up |
| 20 | `SW1.2` | `D1.A` |  | Mute switch to its diode |
| 21 | `D1.K` | `BOARD.GP12` | COL1 | Column 1, pulled low while it is read |
| 22 | `BOARD.GP21` | `SW2.1` | ROW1 | Row 1, input with pull-up |
| 23 | `SW2.2` | `D2.A` |  | Solo switch to its diode |
| 24 | `D2.K` | `BOARD.GP13` | COL2 | Column 2, pulled low while it is read |
| 25 | `BOARD.GP21` | `SW3.1` | ROW1 | Row 1, input with pull-up |
| 26 | `SW3.2` | `D3.A` |  | Page switch to its diode |
| 27 | `D3.K` | `BOARD.GP14` | COL3 | Column 3, pulled low while it is read |
| 28 | `BOARD.GP21` | `SW4.1` | ROW1 | Row 1, input with pull-up |
| 29 | `SW4.2` | `D4.A` |  | Undo switch to its diode |
| 30 | `D4.K` | `BOARD.GP15` | COL4 | Column 4, pulled low while it is read |
| 31 | `BOARD.GP22` | `SW5.1` | ROW2 | Row 2, input with pull-up |
| 32 | `SW5.2` | `D5.A` |  | Play switch to its diode |
| 33 | `D5.K` | `BOARD.GP12` | COL1 | Column 1, pulled low while it is read |
| 34 | `BOARD.GP22` | `SW6.1` | ROW2 | Row 2, input with pull-up |
| 35 | `SW6.2` | `D6.A` |  | Stop switch to its diode |
| 36 | `D6.K` | `BOARD.GP13` | COL2 | Column 2, pulled low while it is read |
| 37 | `BOARD.GP22` | `SW7.1` | ROW2 | Row 2, input with pull-up |
| 38 | `SW7.2` | `D7.A` |  | Rec switch to its diode |
| 39 | `D7.K` | `BOARD.GP14` | COL3 | Column 3, pulled low while it is read |
| 40 | `BOARD.GP22` | `SW8.1` | ROW2 | Row 2, input with pull-up |
| 41 | `SW8.2` | `D8.A` |  | Loop switch to its diode |
| 42 | `D8.K` | `BOARD.GP15` | COL4 | Column 4, pulled low while it is read |
| 43 | `BOARD.GP26` | `ENC1.S1` | ROW3 | Row 3, input with pull-up |
| 44 | `ENC1.S2` | `D9.A` |  | Volume switch to its diode |
| 45 | `D9.K` | `BOARD.GP12` | COL1 | Column 1, pulled low while it is read |
| 46 | `BOARD.GP26` | `ENC2.S1` | ROW3 | Row 3, input with pull-up |
| 47 | `ENC2.S2` | `D10.A` |  | Pan switch to its diode |
| 48 | `D10.K` | `BOARD.GP13` | COL2 | Column 2, pulled low while it is read |
| 49 | `BOARD.GP26` | `ENC3.S1` | ROW3 | Row 3, input with pull-up |
| 50 | `ENC3.S2` | `D11.A` |  | Send switch to its diode |
| 51 | `D11.K` | `BOARD.GP14` | COL3 | Column 3, pulled low while it is read |
| 52 | `BOARD.GP26` | `ENC4.S1` | ROW3 | Row 3, input with pull-up |
| 53 | `ENC4.S2` | `D12.A` |  | Gain switch to its diode |
| 54 | `D12.K` | `BOARD.GP15` | COL4 | Column 4, pulled low while it is read |
| 55 | `BOARD.GP27` | `ENC5.S1` | ROW4 | Row 4, input with pull-up |
| 56 | `ENC5.S2` | `D13.A` |  | Eq switch to its diode |
| 57 | `D13.K` | `BOARD.GP12` | COL1 | Column 1, pulled low while it is read |
| 58 | `BOARD.GP27` | `ENC6.S1` | ROW4 | Row 4, input with pull-up |
| 59 | `ENC6.S2` | `D14.A` |  | Jog switch to its diode |
| 60 | `D14.K` | `BOARD.GP13` | COL2 | Column 2, pulled low while it is read |
| 61 | `BOARD.3V3` | `TFT1.VCC` |  | Screen power |
| 62 | `BOARD.GND` | `TFT1.GND` |  | Screen ground |
| 63 | `BOARD.GP17` | `TFT1.CS` |  | Screen select |
| 64 | `BOARD.GP20` | `TFT1.RESET` |  | Screen reset |
| 65 | `BOARD.GP16` | `TFT1.A0` |  | Data or command |
| 66 | `BOARD.GP19` | `TFT1.SDA` |  | SPI0 data out |
| 67 | `BOARD.GP18` | `TFT1.SCK` |  | SPI0 clock |
| 68 | `BOARD.3V3` | `TFT1.LED` |  | Backlight always on |

> No mains voltage anywhere in this build. Power from USB or a low-voltage DC supply only.
