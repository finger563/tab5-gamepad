# A5.5 latch, board and harness fit tests

## Test one latch

[Download the four-part latch kit](https://finger563.github.io/tab5-gamepad/latch-fit.zip). The receiver and base reproduce the right grip. Both sides use identical dovetails and buttons. Use one [Lee Spring LC016A01S](https://www.leespring.com/product/compression-spring-lc016a01s-stainless-steel) and one M2.5 × 12 mm socket cap screw.

1. Print one each of Latch base, Receiver sample, Dovetail and Latch button in PETG at 100%, 0.16 mm layers and four walls. Put the base flat on its bottom. Stand the receiver on its closed end so the track prints vertically, mouth up. Use this orientation for North as well. Put the broad dovetail crown down. Print the button cup down, bridging its small opening. Clear all bores, tracks and the ramp of strings and first-layer bulges.
2. Tap the base pilot M2.5 × 0.45. Test the dovetail without spring or button first. Seat the stud in the small recess and tighten the screw gently. Slide the receiver on from the screw end toward the stud. Check that it runs to the stop and resists lifting off.
3. Remove the block. Seat the spring in the larger well, place the button cup down on top and guide the block over the nose. Hold the block flat while refitting the screw. Check 2 mm of smooth button travel and positive return.
4. Slide the receiver on again. The nose should pop into its hole and block withdrawal. Press the nose down, slide back toward the screw and repeat. Check fingertip access and force before printing the full pair. If it binds, inspect the guide, ramp and spring seating. Keep the locking edge square. Support the block when disassembling so the spring stays contained.

Measure free length before assembly. For the first build, select springs near 6.35 mm and compare their return and feel side by side. Check the seated length by adding the two cup depths and the gap between the button flange and base. With the button against its stop the gap is zero, leaving 3.50 mm nominal. Require at least 3.40 mm on the print and check for a smooth stroke without coil bind. If the button feels unusually stiff or fails to return, stop and inspect the seats and guide.

The single sample checks local fit. Test both sides together with a dummy tablet before trusting a device to the rail.

## Small shoulder test

[Download the shoulder kit](https://finger563.github.io/tab5-gamepad/shoulder-fit.zip). The two shell sections are cropped from the right grip. Both grips use the same channel dimensions. No fasteners are needed for this test.

1. Print **Guide section**, **Capture deck** and **Shoulder gauge** once each at 100% in mm, in the supplied orientations. Use your production material and settings. Keep support out of the slots. For a button test also print two copies of **Plunger**.
2. Measure the flat board gauge away from the bumps. It should be 35 × 12 × 1.6 mm. Clean any first-layer flare on the edges. A piece of 1.6 mm FR-4 of the same size gives a more representative fit.
3. With the channel mouths up, lower both short edges into the slots together. Point the flat side toward the round openings. Check that the board reaches both stops under light finger pressure. It should also lift straight out.
4. Flip the deck section over and align its collar with the recessed case post. Hold the two sections flush by hand. The narrow tabs on the underside should enter the slots above the board. Invert the sample over a soft surface. The board should remain trapped without bowing. Check for rattling and binding. Do not force the seam shut.
5. For a button test, remove the gauge, insert the plungers from inside and hold them outward while sliding in an **unpowered populated A3 shoulder**. Test return and click on both switches with the cover held down. The flat gauge has no switches and cannot verify button travel.
6. If the board rocks in the button direction, try a single layer of thin insulating tape on each bare end of the PCB, on the side facing the plungers. Trim it flush. Test again and remove it if the board binds. Keep the switches and solder joints clear.

## Grip board fit

Use the A5.5 decks and A5.4 tubs together. Check gauge thickness at the bare edges with calipers. The nominal PCB thickness is **1.2 mm**. Six deck posts set the front plane. Nine ledges per tub set the rear plane. The ledges have zero nominal gap to the PCB. Check the actual board again after fabrication.

1. Slip the board over the six smooth pins. Hold it against the deck and close the tub without wiring. Look for rocking, a seam that needs force, or a bowed board. Correct support residue and high spots first.
2. To find a low ledge, use a narrow strip of thin paper as a feeler on one ledge at a time. Close gently and compare drag at the other ledges. Alternatively check contact with a small removable witness mark on a dummy board. Verify all seats, including the two beside each stick. Recheck after the normal case and rail fasteners are fitted.
3. If there is measurable play, use a small piece of thin insulating tape on the low ledge only. Trim flush, remeasure and check that the seam closes freely. Stop if the back bows or any switch is preloaded. A thin board may need shimming on multiple seats. Reprint parts with corrected dimensions if the mismatch is substantial.
4. The plastic gauge checks geometry only. On the unpowered real assembly, check button return and stick centering, repeat clicks and listen for rattle. To measure flex use a displacement indicator on the PCB relative to the fixture with a force gauge at the control. Isolate switch travel from board movement. Test first on a spare or instrumented assembly with access to the board.

## Full harness test

Use the [production shell files](https://finger563.github.io/tab5-gamepad/print.zip) with these gauges. The quick ergonomics kit is solid inside. Test the left side first. Use no electricity, tablet, solder or permanent glue.

1. Print a Grip gauge and Shoulder gauge twice and a Carrier gauge once. Print flat side down, millimetres, 100%, 0.2 mm layers. Support the breakout overhangs. Remove all support under the module edges. Clear the carrier holes to 2.4 mm and Grip mounting holes to 2.9 mm, PH pilot holes to about 1.15 mm and shoulder wire holes to 1.65 mm as needed. Confirm each PH row is on 2 mm centers.
2. The Grip gauge replaces a 1.2 mm PCB. Its two raised stacks project 15.65 mm behind it. Slide the real PH5 and PH3 headers through from the raised side. Viewed from the raised side with the stick end up, pin 1 of each header goes at the top. Keep the narrow side of PH5 toward the adjacent simulated capacitor tails. Use removable tape to hold them. With the gauge flat against the six **deck bosses**, the stacks face the tub. PH5 is at the left stick end and PH3 is near the heel. Rotate the other copy 180° in its plane for the right hand. Leave out the plungers. Use the six smooth pins. Hold the gauge against the deck until the tub captures it. The right inner edge of the capacitor pair has a gap for a narrow ledge.
3. Install each Shoulder gauge with the small switch-tail bumps toward the wiring and the flat face toward the empty button holes. Slide each gauge down the two guides to the stops. Leave the large holes empty. The deck captures both ends in step 6. Feed the loose ends of three wires through the center row with ground nearest the glass. Tape the ends on the flat side and dress the wires inward across the bumps, keeping the 3.1 mm gap to the deck PCB clear.
4. Put two PH5 headers into the raised side of the Carrier gauge, both pin 1 ends on the left with the tall block above them. Clip temporary pins to clear the tub floor or use spare headers. Tap the three Ø1.6 mm pilots in the A5.4 left tub M2 × 0.4 with a depth stop at 3.2 mm. Lower the gauge into the heel and slide it 39 mm toward the shoulder under the ledges, then seat the flat side directly on the bosses and support pad, tall block toward USB, headers toward the heel. Fit three M2 × 4 mm screws with a 1.5 mm hex key. Check seating and tool clearance. The block stands in for the XIAO. The carrier center is 20.7 mm toward the shoulders from the horizontal tablet centerline. Its lower edge is 5.46 mm above that line.
5. Follow the [harness pin map and assembly sequence](https://github.com/finger563/tab5-gamepad/blob/main/ASSEMBLY.md). Use real mating shells, 24 AWG PH pre-crimped leads up to 1.5 mm OD and the [exposed lengths](https://finger563.github.io/tab5-gamepad/harness.csv). Measure between housing exits. Keep the bus leads intact and trim only the bare shoulder ends. Leave the five long wires free to lift away as the South rail slides in.
6. Lower each deck with light finger pressure. Stop if a header lifts, wires spring the seam open or screws are needed to pull the halves together. Seat the bus in the three saddles. Reopen and inspect for pinching under all nine rear ledges on each side, both shoulder boards, ADC overhang, right heel and both slots. Check the largest module will have at least 1 mm to the floor using a soft witness pad. Verify actual seated module height against the gauge.

These are mechanical stand-ins. They simplify pin tails, the XIAO, breakout components and solder joints. They cannot test electrical operation, plug retention after soldering, or your exact component tolerances.
