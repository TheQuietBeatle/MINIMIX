```
## Objective
Build "Mini Mix Desk" on a Raspberry Pi Pico W (RP2040 + CYW43439): A 21 x 5 cm USB MIDI controller with 5 endless knobs, 8 buttons, a jog dial and a 1.8 inch screen that shows the five knob values.

## Locked hardware — MUST match exactly
BOARD = the Raspberry Pi Pico W (RP2040 + CYW43439). Other names are the parts listed under Parts.
The wiring below is final and has been checked for boot-strap, flash, USB and logic-level conflicts. Use these exact pins. NEVER reassign a pin, add a part, or remove a resistor/diode without asking first.
1. BOARD.GP0 → ENC1.A  (Volume knob turn, input with pull-up)
2. BOARD.GP1 → ENC1.B  (Volume knob turn, input with pull-up)
3. BOARD.GND → ENC1.C  (Volume knob common)
4. BOARD.GP2 → ENC2.A  (Pan knob turn, input with pull-up)
5. BOARD.GP3 → ENC2.B  (Pan knob turn, input with pull-up)
6. BOARD.GND → ENC2.C  (Pan knob common)
7. BOARD.GP4 → ENC3.A  (Send knob turn, input with pull-up)
8. BOARD.GP5 → ENC3.B  (Send knob turn, input with pull-up)
9. BOARD.GND → ENC3.C  (Send knob common)
10. BOARD.GP6 → ENC4.A  (Gain knob turn, input with pull-up)
11. BOARD.GP7 → ENC4.B  (Gain knob turn, input with pull-up)
12. BOARD.GND → ENC4.C  (Gain knob common)
13. BOARD.GP8 → ENC5.A  (EQ knob turn, input with pull-up)
14. BOARD.GP9 → ENC5.B  (EQ knob turn, input with pull-up)
15. BOARD.GND → ENC5.C  (EQ knob common)
16. BOARD.GP10 → ENC6.A  (Jog dial turn, input with pull-up)
17. BOARD.GP11 → ENC6.B  (Jog dial turn, input with pull-up)
18. BOARD.GND → ENC6.C  (Jog dial common)
19. BOARD.GP21 → SW1.1  (Row 1, input with pull-up)
20. SW1.2 → D1.A  (Mute switch to its diode)
21. D1.K → BOARD.GP12  (Column 1, pulled low while it is read)
22. BOARD.GP21 → SW2.1  (Row 1, input with pull-up)
23. SW2.2 → D2.A  (Solo switch to its diode)
24. D2.K → BOARD.GP13  (Column 2, pulled low while it is read)
25. BOARD.GP21 → SW3.1  (Row 1, input with pull-up)
26. SW3.2 → D3.A  (Page switch to its diode)
27. D3.K → BOARD.GP14  (Column 3, pulled low while it is read)
28. BOARD.GP21 → SW4.1  (Row 1, input with pull-up)
29. SW4.2 → D4.A  (Undo switch to its diode)
30. D4.K → BOARD.GP15  (Column 4, pulled low while it is read)
31. BOARD.GP22 → SW5.1  (Row 2, input with pull-up)
32. SW5.2 → D5.A  (Play switch to its diode)
33. D5.K → BOARD.GP12  (Column 1, pulled low while it is read)
34. BOARD.GP22 → SW6.1  (Row 2, input with pull-up)
35. SW6.2 → D6.A  (Stop switch to its diode)
36. D6.K → BOARD.GP13  (Column 2, pulled low while it is read)
37. BOARD.GP22 → SW7.1  (Row 2, input with pull-up)
38. SW7.2 → D7.A  (Rec switch to its diode)
39. D7.K → BOARD.GP14  (Column 3, pulled low while it is read)
40. BOARD.GP22 → SW8.1  (Row 2, input with pull-up)
41. SW8.2 → D8.A  (Loop switch to its diode)
42. D8.K → BOARD.GP15  (Column 4, pulled low while it is read)
43. BOARD.GP26 → ENC1.S1  (Row 3, input with pull-up)
44. ENC1.S2 → D9.A  (Volume switch to its diode)
45. D9.K → BOARD.GP12  (Column 1, pulled low while it is read)
46. BOARD.GP26 → ENC2.S1  (Row 3, input with pull-up)
47. ENC2.S2 → D10.A  (Pan switch to its diode)
48. D10.K → BOARD.GP13  (Column 2, pulled low while it is read)
49. BOARD.GP26 → ENC3.S1  (Row 3, input with pull-up)
50. ENC3.S2 → D11.A  (Send switch to its diode)
51. D11.K → BOARD.GP14  (Column 3, pulled low while it is read)
52. BOARD.GP26 → ENC4.S1  (Row 3, input with pull-up)
53. ENC4.S2 → D12.A  (Gain switch to its diode)
54. D12.K → BOARD.GP15  (Column 4, pulled low while it is read)
55. BOARD.GP27 → ENC5.S1  (Row 4, input with pull-up)
56. ENC5.S2 → D13.A  (Eq switch to its diode)
57. D13.K → BOARD.GP12  (Column 1, pulled low while it is read)
58. BOARD.GP27 → ENC6.S1  (Row 4, input with pull-up)
59. ENC6.S2 → D14.A  (Jog switch to its diode)
60. D14.K → BOARD.GP13  (Column 2, pulled low while it is read)
61. BOARD.3V3 → TFT1.VCC  (Screen power)
62. BOARD.GND → TFT1.GND  (Screen ground)
63. BOARD.GP17 → TFT1.CS  (Screen select)
64. BOARD.GP20 → TFT1.RESET  (Screen reset)
65. BOARD.GP16 → TFT1.A0  (Data or command)
66. BOARD.GP19 → TFT1.SDA  (SPI0 data out)
67. BOARD.GP18 → TFT1.SCK  (SPI0 clock)
68. BOARD.3V3 → TFT1.LED  (Backlight always on)

NEVER use these pins on this board: 3V3_EN, GP23, GP24, GP25, GP29.
NEVER include mains voltage (110–240 V AC). Low-voltage DC only.

## Pin constants (firmware MUST use these names and values)
- PIN_VOLUME_A = 0
- PIN_VOLUME_B = 1
- PIN_PAN_A = 2
- PIN_PAN_B = 3
- PIN_SEND_A = 4
- PIN_SEND_B = 5
- PIN_GAIN_A = 6
- PIN_GAIN_B = 7
- PIN_EQ_A = 8
- PIN_EQ_B = 9
- PIN_JOG_A = 10
- PIN_JOG_B = 11
- PIN_ROW1 = 21
- PIN_COL1 = 12
- PIN_COL2 = 13
- PIN_COL3 = 14
- PIN_COL4 = 15
- PIN_ROW2 = 22
- PIN_ROW3 = 26
- PIN_ROW4 = 27
- PIN_TFT_CS = 17
- PIN_TFT_RST = 20
- PIN_TFT_DC = 16
- PIN_TFT_MOSI = 19
- PIN_TFT_SCK = 18

## Parts
- ENC1: Volume knob — EC11
- ENC2: Pan knob — EC11
- ENC3: Send knob — EC11
- ENC4: Gain knob — EC11
- ENC5: EQ knob — EC11
- ENC6: Jog dial — EC11
- SW1: Mute button — 12x12x7.3 mm
- D1: Mute diode — 1N4148
- SW2: Solo button — 12x12x7.3 mm
- D2: Solo diode — 1N4148
- SW3: Page button — 12x12x7.3 mm
- D3: Page diode — 1N4148
- SW4: Undo button — 12x12x7.3 mm
- D4: Undo diode — 1N4148
- SW5: Play button — 12x12x7.3 mm
- D5: Play diode — 1N4148
- SW6: Stop button — 12x12x7.3 mm
- D6: Stop diode — 1N4148
- SW7: Rec button — 12x12x7.3 mm
- D7: Rec diode — 1N4148
- SW8: Loop button — 12x12x7.3 mm
- D8: Loop diode — 1N4148
- D9: Volume push diode — 1N4148
- D10: Pan push diode — 1N4148
- D11: Send push diode — 1N4148
- D12: Gain push diode — 1N4148
- D13: Eq push diode — 1N4148
- D14: Jog push diode — 1N4148
- TFT1: ST7735 screen — 8-pin SPI

## Behaviour
The board is a class-compliant USB MIDI device powered from USB. Wi-Fi stays off.
- Knobs: each click changes that knob's value by 1 (by 4 when clicks are under 30 ms apart), limited to 0-127, and sends the value as an absolute control change (CC): Volume 20, Pan 21, Send 22, Gain 23, EQ 24. The MIDI channel is the page number.
- PAGE steps through pages 1 to 4, so the five knobs hold 20 values. PAGE sends no MIDI.
- Knob push: resets that value on the current page (Volume 100, Pan 64, Send 0, Gain 64, EQ 64) and sends it.
- Buttons send CC value 127 on press and 0 on release, on channel 1: MUTE 102, SOLO 103, UNDO 104, PLAY 105, STOP 106, REC 107, LOOP 108, jog push 109.
- Jog dial: relative CC 110 on channel 1, value 1 per click right and 127 per click left.
- Screen, 160 x 128 landscape: page number, five rows with name, bar and value, and the last button or jog move at the bottom. A change is on screen within 100 ms.
- CC 20-24 received from the computer on channels 1-4 update the matching value and the screen, and are not sent back. They are ignored for 0.3 s after that knob was last turned.
- Pan is shown as L64 to C to R63; the other values as 0-127.
- Holding PAGE while plugging in skips the MIDI start, as a way back in for editing.
- Encoder A/B use both-edge interrupts with internal pull-ups, 4 counts per click. The matrix is scanned about every 2 ms by pulling one column low at a time with the other columns floating, rows use internal pull-ups, debounce is 8 ms.

## Constraints
- Firmware language: MicroPython. Libraries: machine, framebuf, time, usb-device-midi (official micropython-lib package).
- All inputs use the Pico's internal pull-ups; no external resistors are needed.
- Create the SPI bus before setting up the data/command pin, because GP16 is also SPI0's default input pin.
- Deliver only what is described. Do not add features, sensors or UI beyond this brief.

## Acceptance criteria
- [ ] The computer lists the desk as a USB MIDI device
- [ ] One click right on Volume sends exactly one CC 20 message on channel 1 with the value up by 1
- [ ] All five knob values are visible on the screen at the same time
- [ ] Holding MUTE, SOLO and PLAY together reports only those three buttons
- [ ] Pressing PAGE four times returns to page 1 with its values unchanged
- [ ] Turning the jog dial left sends CC 110 with value 127
- [ ] Every wire in the generated diagram matches one numbered line under Locked hardware, and none are extra.
- [ ] Every pin number in the firmware matches the Pin constants list.

## Stop and ask before
- Changing any pin, part or value above.
- Flashing or deploying to a physical board.
- Adding any dependency not listed under Constraints.

## Output
1. Wiring diagram that matches the Locked hardware list one-to-one.
2. Complete MicroPython firmware using the Pin constants above.
3. A short note listing any assumption you made, and the result of each acceptance check.
```

---

🎯 Target: Schematik, 💡 Pins, parts and forbidden pins are locked in the first section so the tool builds around the validated wiring instead of re-picking pins.

Paste the block above into Schematik. This prompt targets a tool that can flash real hardware — review the locked pins and the stop-and-ask list before you let it deploy.
