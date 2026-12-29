# Mini Mix Desk with Nuendo 14

With this script the five knobs work on the selected track, and the screen shows its real name, colour and values. Wiring and PCB stay as they are. The Pico W is a normal USB MIDI device with its own input and output, so you need no virtual ports and no extra program.

## Put it on
1. **Firmware.** Copy the new `main.py` to the Pico W. In the `firmware` folder run `mpremote cp main.py :`, then unplug the desk and plug it in again. On a new Pico W, follow the full steps in the main README first.
2. **Folder.** In Nuendo open a project and click the MIDI Remote tab in the lower zone once. This makes the scripts folder. Close Nuendo.
3. **Script.** Copy the whole `MiniMix` folder into
   `Documents\Steinberg\Nuendo\MIDI Remote\Driver Scripts\Local\`
   so that this file exists: `...\Local\MiniMix\MiniMixDesk\MiniMix_MiniMixDesk.js`
4. **Start.** Plug in the desk and start Nuendo. The desk appears in the MIDI Remote tab, and the track name appears on the screen.
5. **Keep it out of recordings.** In Studio > Studio Setup > MIDI Port Setup, clear "In All MIDI Inputs" for Mini Mix Desk.

## If it does not appear
Windows can remember the board's old name. In the MIDI Remote tab click the plus button (Add MIDI Controller Surface), choose MiniMix and MiniMixDesk, and pick the desk's MIDI input and output yourself. After you change the script, open the Script Console from the same tab and press Reload Scripts. Errors show there too.

## Controls
| Page | Knob 1 | Knob 2 | Knob 3 | Knob 4 | Knob 5 |
|---|---|---|---|---|---|
| MIX | Volume | Pan | Send 1 | Pre-gain | EQ 1 gain |
| EQ | EQ 1 gain | EQ 2 gain | EQ 3 gain | EQ 4 gain | Low cut |
| FREQ | EQ 1 frequency | EQ 2 frequency | EQ 3 frequency | EQ 4 frequency | High cut |
| SENDS | Send 1 | Send 2 | Send 3 | Send 4 | Send 5 |

- **Knob push:** volume arms the track for recording, pan and pre-gain go to the middle, all others switch that send, EQ band or filter on or off. A row is grey while it is off.
- **Page** changes the page. **Mute** and **Solo** work on the selected track. **Undo, Play, Stop, Rec** and **Loop** do what they say.
- **Jog dial:** moves the cursor. Push it to pick tracks instead, push again to go back.
- **Letters at the bottom right:** mute, solo, armed, playing, recording, loop.

To change what a knob does, edit `makePages` at the top of the script. The names travel to the screen from there.

## Good to know
- The screen has only plain English letters. Accents are dropped, and a name with no such letters, for example an Arabic one, shows as `(name)`.
- Without Nuendo the desk goes back to plain MIDI (CC 20 to 24 and 102 to 110) for Studio One and FL Studio.
- One knob step is 1/127 of the range.

## Messages
Desk to Nuendo: knobs CC 30-34 (relative, channel = page), pushes CC 40-44 (channel = page), buttons CC 102-108, jog CC 111-114. Nuendo to desk: short system exclusive messages that start with `F0 7D 4D 44`; the list is at the top of the script.

## Checked and not checked
The firmware ran in MicroPython against a simulated Pico W, together with this script against a small stand-in for Nuendo. The stand-in accepts only names from Steinberg's API reference. It has not run in real Nuendo or on a real Pico W. Things to look at first there: the desk being found by itself, the knob directions, and the cursor steps.
