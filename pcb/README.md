# Mini Mix Desk main board, v1

191.5 x 38.5 mm, 2 layers, 1.6 mm thick. It carries the 8 buttons, 6 encoders, 14 diodes and the Pico W. The screen connects with 8 short wires.

## Files
- `Mini Mix Desk gerbers.zip`: upload this to the PCB maker.
- `MiniMixDesk.sch` and `MiniMixDesk.brd`: to open and edit in Fusion. Use **File > Upload**, pick **both** together, and leave **Create Electronics Design** ticked. In the PCB editor run **Ratsnest** to fill the ground areas, then **DRC**.
- `Print and check at real size.pdf`: test your parts on paper before ordering.
- `preview.png`: top and bottom.

## Order settings
2 layers, 1.6 mm, 1 oz copper, any colour. Smallest track 0.3 mm, smallest gap 0.25 mm, smallest hole 0.4 mm. The eight notches on the back edge are part of the outline.

## Before you order
Print the PDF at 100 % and test your real parts on it. These sizes come from common parts, not from yours:
1. **Buttons:** legs 12.5 mm apart front to back and 5 mm side to side. With a multimeter, check that the two **front** legs connect only while you press. If they are always connected, stop: the board would need changing.
2. **Encoders:** three legs 2.5 mm apart on one side, two legs 5 mm apart on the other, 14.5 mm between the rows.
3. **Encoder height:** 6.5 mm from the board to the flat face around the threaded neck. If yours differs, the case or caps need a small change.
4. **Pico W:** no header pins soldered on.

## Soldering order
1. Pico W, on the **bottom**: parts facing away from the board, USB at the edge marked "USB THIS EDGE". Tack two corners, check that the pins line up, then solder all the edges. The corner marked GP0 is pin 1.
2. Diodes, on the top. The stripe goes to the double line.
3. Buttons, on the top. Only the two front legs are soldered. The back legs sit free in the notches.
4. Encoders, on the top, pushed flat against the board. The three legs face the front edge.
5. Screen: 8 wires of about 5 cm from the holes marked SCREEN to the same names on the screen. Check the names, because some screens use another order.
6. With a multimeter, check that 3V3 and GND on the screen holes are not connected to each other. Then plug in USB.

## Checked
The finished gerber files were read back and the wiring rebuilt from the copper alone. All 68 connections in `../wiring/wiring.md` are there and nothing else is joined. Smallest gap between tracks: 0.25 mm. The board fits the case in the 3D design with no overlaps. Not checked: opening the files in Fusion, or a real board. Have someone who designs circuit boards look it over before you order.

## Regenerate the board
The scripts in `source/` read the wiring from `../wiring/spec.json`. On Linux or macOS, with `g++`:

```
pip install shapely Hershey-Fonts pillow
cd source
g++ -O2 -o router router.cpp
python3 route.py
python3 fab.py
python3 verify.py out/gerbers/MiniMixDesk-
python3 eagle.py
```

The results go to `source/out/`. The paper test PDF and the 3D files are not made by these scripts.
