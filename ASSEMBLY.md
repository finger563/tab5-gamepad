# A3.1 assembly and bring-up

[Shopping list and order links](BOM.md) · [Fabrication archives](electrical/fabrication) · [Printed parts](mechanical/print)

All dimensions are in mm. Looking at the glass, +X points right, +Y points toward the shoulders and Z = 0 is the glass. Overall width is 290. The USB bay is 26 wide and the right gap is 12. Use A3.1 Grip boards and A3.1 decks together. A3 stick holes are offset by 3. Try the [six-piece fit model](mechanical/quick/PRINT.md) first.

![Back and wiring concept](renders/rear.png)

## Start with one set of controls

Print one deck and two plungers, then verify the real parts against a 1:1 board plot before ordering the full set. The model uses a simplified moving stick, connector and ribbon path. Check the full 16° sweep, center click and spring return with the actual hardware. The stick opening is 19.2 across. Do not scale the deck to tune the switch fit.

Each face and shoulder switch uses an identical captive plunger. Print flange down, 100% in mm. The 8.3 stem runs in an 8.9 bore. The 10.2 flange is 1.8 thick. A 6.3 gap between the board face and the inside panel leaves 0.2 nominal free play over a 4.3-high B3F-1000. The switch then travels about 0.25. Remove elephant's foot and check for free movement. If a key is held at rest, correct the print or lightly dress the flat underside of its plunger. Keep glue away from moving parts.

## Electrical assembly

1. Populate the [carrier](electrical) with U1 at the top, USB-C facing out. Square-ended pads indicate pin 1. Fit R1/R2 and C1–C6 first, then both PDIPs and RN1/RN2. Align each resistor network’s marked common end with square pad 1 at 3.3 V. U2 is 0x20, U3 is 0x21. The XIAO supplies 3.3 V to the pots and expanders. D4/GPIO5 is SDA and D5/GPIO6 is SCL. Fit U1 on the two pin strips, trim the tails and insulate the underside. Check XIAO USB-C alignment before fixing the carrier.
2. Make two identical [Grip](electrical/Grip) assemblies. On the component side, J1 is at left, JS1 at top and SW5 toward the bottom left. JS1 has six pins at 2 mm pitch. From pin 1 they are AD1, ground, click, AD2, ground and 3.3 V. Compare the [5628 drawing](https://cdn-shop.adafruit.com/product-files/5628/P5628_C17894-001-A+datasheet.png) with your sample. Seat the housing flush and solder all six leads. Reinforce the two stationary ears against the PCB with tiny epoxy fillets once the axes and click have passed testing. The two 1.25 clearance holes are left open. Keep epoxy out of the sensor and cap. SW1–5 use the 6.5 × 4.5 pin rectangle, with the two pins across the 6.5 span internally common.
3. Populate two [Shoulder](electrical/Shoulder) boards with SW1 and SW2. Their actuators face +Y. Install with the component-side markings upright when looking into the shoulder edge from outside, glass above. The square J1 pad is nearest the deck. Trim switch leads and solder the loom flat against the back of the PCB to preserve clearance above the Grip PCB.

### Solder harnesses

The carrier has two 12-pad outputs. Feed one ten-pad Grip and one three-pad Shoulder per side. Branch GND to both boards per side. Solder to a single ground wire and split it at the Grip GND joint, or use an insulated splice. The carrier pads run from top to bottom. Use the numbered pads on the control boards even when rotated. All switches close to ground.

| Carrier pad | J1 left destination | J2 right destination |
|---:|---|---|
| 1 | Grip 1 · 3.3 V | Grip 1 · 3.3 V |
| 2 | Grip 2 and Shoulder 1 · GND | Grip 2 and Shoulder 1 · GND |
| 3 | Grip 3 · LX, GPIO1 | Grip 3 · RX, GPIO4 |
| 4 | Grip 4 · LY, GPIO2 | Grip 4 · RY, GPIO7 |
| 5 | Grip 6 · Up | Grip 6 · A |
| 6 | Grip 7 · Right | Grip 9 · B |
| 7 | Grip 8 · Down | Grip 7 · X |
| 8 | Grip 9 · Left | Grip 8 · Y |
| 9 | Shoulder 2 · L1 | Shoulder 3 · R1 |
| 10 | Shoulder 3 · L2 | Shoulder 2 · R2 |
| 11 | Grip 5 · L3 | Grip 5 · R3 |
| 12 | Grip 10 · Back | Grip 10 · Start |

The right Grip PCB turns 180° in its plane, components facing the glass. Its SW1 moves to the bottom and SW5 to the upper right. Firmware reverses both right axes. The part drawing calls the wipers AD1 and AD2 without specifying a screen convention. Confirm AD1 is horizontal and AD2 vertical with the real stick. If exchanged, swap harness 3/4 on both sides. Correct shared polarity in the axis calibration in main/inputs.hpp. Never reverse the supply pins. Cut to the actual route with service loops, provisionally 100–150 per left wire and 300–360 per right wire. Route the right loom through both 7 × 6 internal slots behind the lower rail.

## Mechanical sequence

1. Start with 0.4 nozzle, 0.2 layers and four PETG walls. Print rounded tubs rim down or tilted with supports, decks outer face down and rails with channels up. Support the tabs, shoulder bosses and openings. Clear and tap the 2.12 pilots M2.5 × 0.45. The blind PCB pilots are only about 6 deep. Use a bottoming tap with a depth stop. Do not drive screws through the visible surfaces.
2. Dry-fit both shells 166 apart with the left one at X = −118 and right one at X = 104. The broad left stop faces the USB bay. Dry-fit all four rail tabs and check that the deck seats flush. Both rails are removable. Load-test with a dummy tablet before docking the Tab5.
3. Insert two plungers into each tub from the inside. Fit Shoulder boards at Y = 36.7 using two M2.5 × 6 screws each before installing the carrier or decks. Use the short leg of a hex key. Check switch return with the screws snug.
4. Insert five plungers from the inside of each deck. Place the populated Grip boards with joysticks passing through the large holes. Fasten each board with six M2.5 × 6 screws. The two additional bosses near the center reduce board flex. Check all keys and both sticks for interference.
5. Dry-fit the carrier at (−118, 8, −26), component side toward the screen. Fit USB-C through the 19 × 9 slot. Trim solder tails to clear the shell. Secure only the four insulated lands with small epoxy dots after verifying alignment. Avoid pressure on the XIAO. Tape the looms in place and fit four outer 8 mm deck screws. Secure the south rail with two inner 12 mm screws. Keep wires clear of the rail tabs.
6. With both USB ends disconnected, install the 100 mm ribbon in the 4109 and 4108 adapters according to their contact markings. Verify VBUS, GND and data continuity plus isolation before applying power. Cover exposed backs with insulating tape. The modeled path spans 85.7 mm between exits. Check insertion depth at both ends and form broad bends with the remaining slack. If tight, use the [200 mm alternative](https://www.adafruit.com/product/3561) and secure a loose loop behind the left grip. Avoid folds and tension. Exercise the cable on a bench before relying on it for mobile use.
7. With the Tab5 off, fit the NP-F550 and insert the USB-A adapter before lowering the tablet into the south channel. Keep the socket unloaded. The channels allow 12.8 thickness and 129 between end stops. Shim only against the outer frame as needed. Fit the top rail with the two 12 mm screws, then connect the USB-C end. Check access to buttons and vents. Support the tablet during docking and removal. Undock before changing the battery.

## Bench checks before handheld use

* Check rail continuity, polarity and resistance between supply and ground with power off. Flash from a PC and verify USB enumeration and neutral readings. Exercise diagonals, opposite directions, simultaneous key presses, both clicks, triggers and reconnects.
* Disconnect the PC. Run an HID host on the Tab5, enable USB-A and measure VBUS and current on battery during attachment and steady use. The 250 mA descriptor setting is a design request. Verify host capability, pre-enumeration and suspend current before relying on it. No radio is required.
* Power flows from the Tab5 through the cable and onboard regulator. Leave XIAO BAT and 5V pads unconnected externally. No direct NP-F550 connection, boost circuit or second USB supply is part of A3.
* Check for a pinched cable, port strain or rail flex during normal hand loads. Measure axis range and control clearance on the first build before making copies.
