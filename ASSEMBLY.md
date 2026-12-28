# A5 assembly and bring-up

[Shopping list and order links](BOM.md) · [Fabrication archives](electrical/fabrication) · [Printed parts](mechanical/print)

All dimensions are in mm. Looking at the glass, +X points right, +Y points toward the shoulders and Z = 0 is the glass. Overall width is 290. The USB bay is 26 wide and the right gap is 12. Use the A5 left deck, left tub and electronics together. The right enclosure, rails and shoulder boards carry over from A4. Try the [six-piece fit model](mechanical/quick/PRINT.md) first.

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

1. Fit RN2 (common pin 1 to 3.3 V) and C5/C6 on the switch side. On the back fit J1 (5), J2 (3) and the four 2.54 mm sockets. Trim protruding tails away from the buttons. Check the 12.7 mm row spacing and dry-fit the headers before soldering. Fit the matching male pins to the modules with their long ends facing the sockets.
2. U3 takes [Adafruit 5545](https://learn.adafruit.com/adafruit-pcf8574/pinouts), one 6-pin row and one 10-pin row. U4 takes [Adafruit 1083](https://learn.adafruit.com/adafruit-4-channel-adc-breakouts/pinouts), two 6-pin rows. On each, line up VIN with the square pad numbered 1. Mark both socket ends before soldering. **U4 can be reversed.** Confirm GND, SCL and SDA against the module labels before applying power. Leave QT sockets vacant.
3. JP1 drives both U3 A0 and U4 ADDR. Leave all Adafruit jumpers as shipped. The ADC reads AD1 on A0 and AD2 on A1. C5 and C6 filter these signals locally. The colors in Blender identify module roles only.

### Build four cables

![A5 internal harnesses](electrical/wiring.svg)

Use [the pre-crimped leads and housings](BOM.md). Disconnect power before plugging anything in. Both five-wire harnesses connect **pin 1 to pin 1**, then pin 2 to pin 2 and so on. Use the board pad numbers, since mating views can appear reversed. Insert each terminal until retained and check continuity end to end before docking.

| Start | Destination | Signals in order from pin 1 |
|---|---|---|
| Carrier J1 | Left Grip J1 | 3.3 V, SCL, SDA, GND, INT |
| Carrier J2 | Right Grip J1 | 3.3 V, SCL, SDA, GND, INT |
| Left Grip J2 | Left Shoulder J1 | GND, L1, L2 |
| Right Grip J2 | Right Shoulder J1 | GND, R2, R1 |

* Left grip uses five intact 51 mm leads. The cross-grip cable uses five intact 305 mm leads. This is a custom PH pinout. Never substitute a QT cable.
* For the two shoulder pigtails, dry-route three 152 mm leads and cut each about 100 mm from one end for the left and 52 mm for the right. Check before cutting. Load the six crimp ends into two PHR-3 plugs. Trim the bare ends to fit and solder flat to the back of each shoulder board in the order above. Insulate and strain-relieve the joints. Each shoulder unplugs at the other end. The shoulder-to-grip board gap is only 3.1 mm.
* Left U3 ports P0–P7 are Up, Left, Right, Down, L2, L1, L3, Back. Rotate the right Grip 180° in its plane, switches toward the glass. U3 ports P0–P7 are A, B, X, Y, R1, R2, R3, Start. The firmware reverses both right axes. Check AD1/AD2 orientation and calibration with a physical stick. Correct axis mapping in firmware if necessary. Never reverse the supply.

## Mechanical sequence

1. Start with 0.4 nozzle, 0.2 layers and four PETG walls. Print rounded tubs rim down or tilted with supports, decks outer face down and rails with channels up. Support the tabs, shoulder bosses and openings. Clear and tap the 2.12 pilots M2.5 × 0.45. The blind PCB pilots are only about 6 deep. Use a bottoming tap with a depth stop. Do not drive screws through the visible surfaces.
2. Dry-fit both shells 166 apart with the left one at X = −118 and right one at X = 104. The broad left stop faces the USB bay. Dry-fit all four rail tabs and check that the deck seats flush. Both rails are removable. Load-test with a dummy tablet before docking the Tab5.
3. Insert two plungers into each tub from the inside. Fit Shoulder boards at Y = 36.7 using two M2.5 × 6 screws each before installing the carrier or decks. Use the short leg of a hex key. Check switch return with the screws snug.
4. Insert five plungers from the inside of each deck. Place the populated Grip boards with joysticks passing through the large holes. Fasten each board with six M2.5 × 6 screws. The two additional bosses near the center reduce board flex. Check all keys and both sticks for interference.
5. Dry-fit the carrier at (−118, 20.7, −26), component side toward the screen. Fit USB-C through the 19 × 9 slot. Trim solder tails to clear the shell. Secure only the four insulated lands with small epoxy dots after verifying alignment. Avoid pressure on the XIAO. Connect all four cables while the decks are loose. Drop the five-wire link into the 8 mm wide open slots at Y = −42.7 and tape it below the south channel, near Z = −19. Fold excess wire into loose loops inside the grips. Keep wires away from the carrier and module sockets, screw posts and moving controls. Tape the looms in place and fit four outer 8 mm deck screws. Secure the south rail with two inner 12 mm screws. Keep wires clear of the rail tabs.
6. With both USB ends disconnected, install the 100 mm ribbon in the 4109 and 4108 adapters according to their contact markings. Verify VBUS, GND and data continuity plus isolation before applying power. Cover exposed backs with insulating tape. The modeled path spans 85.7 mm between exits. Check insertion depth at both ends and form broad bends with the remaining slack. If tight, use the [200 mm alternative](https://www.adafruit.com/product/3561) and secure a loose loop behind the left grip. Avoid folds and tension. Exercise the cable on a bench before relying on it for mobile use.
7. With the Tab5 off, fit the NP-F550 and insert the USB-A adapter before lowering the tablet into the south channel. Keep the socket unloaded. The channels allow 12.8 thickness and 129 between end stops. Shim only against the outer frame as needed. Fit the top rail with the two 12 mm screws, then connect the USB-C end. Check access to buttons and vents. Support the tablet during docking and removal. Undock before changing the battery.

## Bench checks before handheld use

* Check rail continuity, polarity and resistance between supply and ground with power off. Flash from a PC and verify USB enumeration and neutral readings. Exercise diagonals, opposite directions, simultaneous key presses, both clicks, triggers and reconnects.
* Check INT at D3/GPIO4. It should idle high, go low on either bank's input change and release after both banks are read. Test press, release, simultaneous changes and startup with a button held. R3 is the carrier's 4.7 kΩ pull-up.
* Test each grip separately with power off between changes, then verify all four addresses 0x20, 0x21, 0x48 and 0x49 together at 100 kHz. Check the bus rise time at the right end, all four analog ranges, jitter and actual report period. Each nominal 4 ms scan requests X on both grips, then Y on both grips. Measure with and without simultaneous key changes.
* Disconnect the PC. Run an HID host on the Tab5, enable USB-A and measure VBUS and current on battery during attachment and steady use. The 250 mA descriptor setting is a design request. Verify host capability, pre-enumeration and suspend current before relying on it. No radio is required.
* Power flows from the Tab5 through the cable and onboard regulator. Leave XIAO BAT and 5V pads unconnected externally. No direct NP-F550 connection, boost circuit or second USB supply is part of A5.
* Check for a pinched cable, port strain or rail flex during normal hand loads. Measure axis range and control clearance on the first build before making copies.
