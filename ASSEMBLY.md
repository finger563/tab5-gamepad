# A5.5 assembly and bring-up

[Shopping list and order links](BOM.md) · [Fabrication archives](electrical/fabrication) · [Printed parts](mechanical/print)

All dimensions are in mm. Looking at the glass, +X points right, +Y points toward the shoulders and Z = 0 is the glass. Overall width is 290. The USB bay is 26 wide and the right gap is 12. Use the **A5.4 tubs with A5.5 decks**, A5.2 carrier and A5 Grip boards with A3 shoulders, A5.5 sliding North rail and **A5.1 South rail**. Use the [quick-print model](mechanical/quick/PRINT.md) for hand fit. For a wiring trial before PCB fabrication, use the [three printable gauges](mechanical/gauges/FIT.md) with the production enclosure.

![Back and wiring concept](renders/rear.png)

## Start with one set of controls

Print one deck and two plungers, then verify the real parts against a 1:1 board plot before ordering the full set. The model uses a simplified moving stick, connector and ribbon path. Check the full 16° sweep, center click and spring return with the actual hardware. The stick opening is 19.2 across. Do not scale the deck to tune the switch fit.

Each face and shoulder switch uses an identical captive plunger. Print flange down, 100% in mm. The 8.3 stem runs in an 8.9 bore. The 10.2 flange is 1.8 thick. A 6.3 gap between the board face and the inside panel leaves 0.2 nominal free play over a 4.3-high B3F-1000. The switch then travels about 0.25. Remove elephant's foot and check for free movement. If a key is held at rest, correct the print or lightly dress the flat underside of its plunger. Keep glue away from moving parts.

## Electrical assembly

1. Populate the [carrier](electrical) with U1 at the top, USB-C facing out. Square-ended pads indicate pin 1. Fit R3 and two five-pin PH headers J1 and J2 on the component side. Leave R1 and R2 unpopulated because both module pairs already pull up SDA and SCL. The XIAO supplies 3.3 V to the pots and expanders. D3/GPIO4 is active-low INT, D4/GPIO5 is SDA and D5/GPIO6 is SCL. Fit U1 on the two pin strips, trim the tails and insulate the underside. Check XIAO USB-C alignment before fixing the carrier.
2. Build two copies of [Grip](electrical/Grip). With JS1 at the top, SW5 is toward the bottom left on both boards. Fit the switches and sticks on the front. All PH headers on grip boards go on the rear. JS1 has six pins at 2 mm pitch. From pin 1 they are AD1, ground, click, AD2, ground and 3.3 V. Compare the [5628 drawing](https://cdn-shop.adafruit.com/product-files/5628/P5628_C17894-001-A+datasheet.png) with your sample. Seat the housing flush and solder all six leads. Reinforce the two stationary ears against the PCB with tiny epoxy fillets once the axes and click have passed testing. The two 1.25 clearance holes are left open. Keep epoxy out of the sensor and cap. SW1–5 use the 6.5 × 4.5 pin rectangle, with the two pins across the 6.5 span internally common.
3. Populate two [Shoulder](electrical/Shoulder) boards with SW1 and SW2. Their actuators face +Y. Install with the component-side markings upright when looking into the shoulder edge from outside, glass above. The square J1 pad is nearest the deck. Trim switch leads and solder the loom flat against the back of the PCB to preserve clearance above the Grip PCB.

### Address selection and modules on each Grip

Before fitting modules, solder a short clipped lead across exactly two JP1 pads. **Left 1–2 (L to center, GND) selects 0x20 and 0x48. Right 2–3 (center to R, 3.3 V) selects 0x21 and 0x49.** Pad 1 is square. Check SIDE continuity to U3 pin 6 and U4 pin 5, then confirm isolation from the opposite end. Bridging all three shorts the supply. Label the assemblies before rotating the right one.

1. Fit RN2 (common pin 1 to 3.3 V) and C5/C6 on the switch side. [Dry-fit the TDK leads](BOM.md#spring-and-capacitor-sourcing) before soldering and check the seated height against the deck. On the back fit J1 (5), J2 (3) and the four 2.54 mm sockets. Dry-fit the keyed headers by the square pin-1 lands. With the back facing you and the stick end up, both grip PH headers have pin 1 uppermost. Keep the shorter side of the J1 body toward the C5 solder pads. On the carrier, pin 1 is on the left with USB-C up. Check the housing orientation with a meter before docking. Trim protruding tails away from the buttons. Check the 12.7 mm row spacing and dry-fit the headers before soldering. Fit the matching male pins to the modules with their long ends facing the sockets.
2. U3 takes [Adafruit 5545](https://learn.adafruit.com/adafruit-pcf8574/pinouts), one 6-pin row and one 10-pin row. U4 takes [Adafruit 1083](https://learn.adafruit.com/adafruit-4-channel-adc-breakouts/pinouts), two 6-pin rows. On each, line up VIN with the square pad numbered 1. Mark both socket ends before soldering. **U4 can be reversed.** Confirm GND, SCL and SDA against the module labels before applying power. Leave QT sockets vacant.
3. JP1 drives both U3 A0 and U4 ADDR. Leave all Adafruit jumpers as shipped. The ADC reads AD1 on A0 and AD2 on A1. C5 and C6 filter these signals locally. The colors in Blender identify module roles only.

### Build four cables

[Installed routing and saddle cross section](https://finger563.github.io/tab5-gamepad/harness.svg) · [Printable gauge instructions](mechanical/gauges/FIT.md)

![A5.2 internal harnesses](electrical/wiring.svg)

Use [24 AWG pre-crimped JST leads and PH housings](BOM.md). Disconnect power before plugging anything in. Both five-wire harnesses connect **pin 1 to pin 1**, then pin 2 to pin 2 and so on. Use the board pad numbers, since mating views can appear reversed. Insert each terminal until retained and check continuity end to end before docking.

| Start | Destination | Signals in order from pin 1 |
|---|---|---|
| Carrier J1 | Left Grip J1 | 3.3 V, SCL, SDA, GND, INT |
| Carrier J2 | Right Grip J1 | 3.3 V, SCL, SDA, GND, INT |
| Left Grip J2 | Left Shoulder J1 | GND, L1, L2 |
| Right Grip J2 | Right Shoulder J1 | GND, R2, R1 |

The following measurements are **exposed paths in mm**, rounded to 0.1 mm from the [CI schedule](https://finger563.github.io/tab5-gamepad/harness.csv). A shoulder length starts where insulation ends at the solder joint. Pin numbers refer to each connector, including the right after rotation.

| Harness | 1 | 2 | 3 | 4 | 5 |
|---|---:|---:|---:|---:|---:|
| Carrier J1 to left J1 | 50.8 | 50.8 | 50.8 | 50.8 | 50.8 |
| Carrier J2 to right J1 | 304.8 | 304.8 | 304.8 | 304.8 | 304.8 |
| Left shoulder to J2 | 79.7 | 80.7 | 84.9 | | |
| Right shoulder to J2 | 43.7 | 39.4 | 36.1 | | |

* Keep both crimped ends on all five 2-inch and five 12-inch leads. Label by pin, click into PHR-5 housings and tug gently. Check continuity. The table gives nominal routes. Measure the actual exposed length with both terminals seated. Adjust the loops without tension or pinching.
* For each pin 1–3 use one 6-inch jumper. Mark about 96 mm from the inside edge of one contact for the left shoulder. Check the remainder gives at least 51 mm for the right including solder allowance. Dry-fit before splitting. An equal split leaves too little wire on the left. Load the crimped ends into the matching PHR-3 cavities. Trim and strip only the cut ends, then solder to the corresponding shoulder J1 lands. Verify pin numbers and continuity on both sides.
* Keep insulation OD at or below 1.5 mm. The model assumes the first 1.5 mm outside each housing is straight. Allow at least 4 mm centerline bend radius and observe any higher wire-specific minimum. Keep the shoulder switch solder tails within 0.8 mm of the PCB, Grip rear solder tails within 1.2 mm and carrier underside tails within 0.8 mm. Inspect the solder fillets after trimming and insulate exposed metal. Dress each shoulder pigtail flat toward the tablet before turning toward J2. The shoulder-to-grip board gap is only 3.1 mm.
* Left U3 ports P0–P7 are Up, Left, Right, Down, L2, L1, L3, Back. Rotate the right Grip 180° in its plane, switches toward the glass. U3 ports P0–P7 are A, B, X, Y, R1, R2, R3, Start. The firmware reverses both right axes. Check AD1/AD2 orientation and calibration with a physical stick. Correct axis mapping in firmware if necessary. Never reverse the supply.

## Mechanical sequence

**Check the sandwich fit unpowered first.** Use the [fit procedure](mechanical/gauges/FIT.md) with a 1.2 mm board. Correct any rocking, bowed board or visible gap before assembly. The grip and shoulder boards need no fasteners. The case and rails provide the clamp force.

1. Start with 0.4 nozzle, 0.2 layers and four PETG walls. Print rounded tubs rim down or tilted with supports, decks outer face down and South with its channel up. For North and the latch parts follow the [print and fit test](mechanical/gauges/FIT.md). Support the tabs, shoulder guides, openings and rear ledges. Remove supports and strings from all nine contact faces per tub. Tap only the 2.12 case pilots M2.5 × 0.45. Leave the six solid pins on each deck intact. Use a bottoming tap with a depth stop. Do not drive screws through the visible surfaces.
2. Dry-fit both shells 166 apart with the left one at X = −118 and right one at X = 104. The broad left stop faces the USB bay. Dry-fit both South tabs and the fixed dovetails. Check the decks seat flush and the studs register without forcing. Load-test with a dummy tablet before docking the Tab5.
3. Insert the shoulder plungers from inside. Hold them fully outward, for example with removable tape across the outside. Lower the populated 35 × 12 × 1.6 shoulder PCB straight down from the deck side into the two flared channels. Both switches face the plungers. Keep the three soldered leads toward the open cavity. Seat both ends on their ledges. Leave both Ø2.9 holes empty. Repeat on the other grip. Keep the tubs upright until the decks are attached. Use the [small shoulder test](mechanical/gauges/FIT.md) to check for rattle and button return.
4. Dry-fit the carrier at (−118, 20.7, −26), component side toward the screen. Trim all underside tails to 0.8 or less. Lower the board into the left heel, centered 39 mm below its final position. Keep the underside about 1.3 mm above the bosses while sliding toward the shoulder under the ledges. Align USB-C with the 19 × 9 opening before lowering the board onto the bosses. The three raised bosses have Ø1.6 blind pilots just 3.2 deep. Tap M2 × 0.4 with a depth-limited bottoming tap before fitting the board. Clear chips and confirm the fourth corner rests on its flat support. Start all three M2 × 4 socket caps through H1–H3. Snug by hand with a 1.5 hex key before plugging in the leads. Stop if a screw bottoms or the PCB bows. Check USB insertion and removal with the board secured. Leave the support pad free of glue.
5. Place each deck face down with room below it for the stick and keys to protrude. Insert five plungers from the inside. Lower each board over all six pins, with its joystick through the large opening. Rotate the right board 180°. Two diagonal pins locate the board and the other four give extra clearance. Check that the PCB rests on the six flat shoulders. The locators do not latch. Support the board near the connectors while inserting modules and plugs. Keep the board and plungers in place by hand as you turn the deck over. Avoid pulling on the short left lead.

   * Plug both shoulders into local J2. Route left shoulder wires beneath the inner support ledges, then turn back to enter J2 straight. Plug both buses into the grip J1s and then into the carrier. Form the short left loop toward the outside wall, away from R3. The long bus passes next to the ADC socket under its board overhang. Keep it off the module face.
   * Feed the five wires through the 8 mm slots, leaving the return loop in the right heel. Check that all nine ledges per tub are clear, especially the narrow right seat between the C5 and C6 tails. Lower each deck squarely, guiding its two small ribs into the slots above the board. Remove temporary tape. Confirm the seam closes by hand, both shoulder buttons click and return, and no insulation is caught before fitting the four outer 8 mm screws.
   * With the decks facing up, place one of the [matched springs](BOM.md#spring-and-capacitor-sourcing) in each deep round pocket. Set the button cup over the spring, nose up. Slide the dovetail over the nose with the counterbore toward the shoulder and the underside stud in the small recess toward the stick. Hold it flat and install one M2.5 × 12 screw per side. Both buttons must depress 2 mm and return freely. Leave these screws installed for docking.
   * Keep the bus loose behind the rail. Lift the middle span clear of the saddle lips while sliding South home. Secure both tabs with 12 mm screws.
   * Working from the rear, place pins 1, 3, 5 (3.3 V, SDA, INT) nearest the rail from the outer edge toward the screen. Nest pins 2 and 4 (SCL, GND) above them in the valleys. At each of the three saddles, bridge the lips with a strip of 6.35 mm insulating tape and fold the ends down the sides. Avoid covering speaker openings. Inspect for twist, pinching, taut wires and lifted plugs before docking.

6. With both USB ends disconnected, install the 100 mm ribbon in the 4109 and 4108 adapters according to their contact markings. Verify VBUS, GND and data continuity plus isolation before applying power. Cover exposed backs with insulating tape. The modeled path spans 85.7 mm between exits. Check insertion depth at both ends and form broad bends with the remaining slack. If tight, use the [200 mm alternative](https://www.adafruit.com/product/3561) and secure a loose loop behind the left grip. Avoid folds and tension. Exercise the cable on a bench before relying on it for mobile use.
7. With the Tab5 off, fit the NP-F550 and insert the USB-A adapter before lowering the tablet into the south channel. Keep the socket unloaded. The channels allow 12.8 thickness and 129 between end stops. Shim only against the outer frame as needed. Support everything over a padded table. Start both North channels together from the shoulder edge. Slide toward South until the stops meet. The ramps should depress both buttons automatically. **Both noses must rise into the openings.** Tug gently on each end before lifting. If either stays down, remove the rail and clear the obstruction. Check button and vent access, then connect USB-C.

8. To undock, power off and unplug the grip end first. Support the tablet. Press both buttons while sliding North toward the shoulders. Once moving, the roof holds the noses down. Slide at least 23 mm to disengage both tracks before lifting the rail away. Slide the tablet clear of South and lift it with the USB-A adapter. Undock before changing the battery.

For enclosure service only, disconnect USB and remove the tablet. Release the bus tape and South. Hold each dovetail down as you undo its screw, then lift it slowly to catch the button and spring. Support the loose PCB when separating the halves. Disconnect pigtails by their housings.

## Bench checks before handheld use

* Check rail continuity, polarity and resistance between supply and ground with power off. Flash from a PC and verify USB enumeration and neutral readings. Exercise diagonals, opposite directions, simultaneous key presses, both clicks, triggers and reconnects.
* Check INT at D3/GPIO4. It should idle high, go low on either bank's input change and release after both banks are read. Test press, release, simultaneous changes and startup with a button held. R3 is the carrier's 4.7 kΩ pull-up.
* Test each grip separately with power off between changes, then verify all four addresses 0x20, 0x21, 0x48 and 0x49 together at 100 kHz. Check the bus rise time at the right end, all four analog ranges, jitter and actual report period. Each nominal 4 ms scan requests X on both grips, then Y on both grips. Measure with and without simultaneous key changes.
* Disconnect the PC. Run an HID host on the Tab5, enable USB-A and measure VBUS and current on battery during attachment and steady use. The 250 mA descriptor setting is a design request. Verify host capability, pre-enumeration and suspend current before relying on it. No radio is required.
* Power flows from the Tab5 through the cable and onboard regulator. Leave XIAO BAT and 5V pads unconnected externally. No direct NP-F550 connection, boost circuit or second USB supply is part of A5.
* Check for a pinched cable, port strain or rail flex during normal hand loads. Measure axis range and control clearance on the first build before making copies.
