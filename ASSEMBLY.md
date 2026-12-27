# A1 assembly and bring-up

All dimensions in mm. Looking at the screen, +X goes right, +Y goes toward the shoulder buttons and Z = 0 is the glass. Shells span 264 across, with a 152 gap between the inner walls. The 128 × 80 × 12 tablet leaves 12 on each side. The kit is 26.7 deep with the battery. The 31-deep grips extend behind the pack.

![Back and wiring concept](renders/rear.png)

## Prototype bill of materials

| Qty | Item | Selection constraint |
| ---: | --- | --- |
| 1 | M5Stack Tab5 with NP-F550 | USB-A to the left as viewed in the render |
| 1 | [Seeed XIAO ESP32-S3](https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/) | Standard 8 MB, two 7-pin rows on 15.24 centers, USB-C facing board top |
| 1 | Carrier PCB | 38.10 × 55.88 × 1.6 FR4, two copper layers, 0.20 traces, 0.9 plated holes |
| 2 | [TI PCF8574N](https://www.ti.com/lit/ds/symlink/pcf8574.pdf) | PDIP-16, 7.62 rows. The A variant has different addresses |
| 2 each | R1/R2 4.7 kΩ and C1/C2 100 nF | Axial 7.62 lead span and radial ceramic 2.54 pitch respectively |
| 2 | Dual-pot thumbstick with NO click | 10 kΩ nominal, 3.3 V, 21.8 aperture, target 24 square × 10 deep inside. Select a compact module and adapt the mounting land to its measured dimensions |
| 14 | Normally open momentary switches | 10 face and 4 shoulder, 7.3 panel bores, bezel up to 10.3, 3 panel thickness. Aim for ≤12 behind panel including bent terminals |
| 1 | Short USB-A male to USB-C male data lead | Low profile A elbow, ≤10 projection, exits rearward. C plug must clear 15 × 10 slot. Mock up the run before choosing length |
| 2 | 12-wire looms | Flexible insulated wire, direct solder at J1/J2, 2.54 pitch. Bundle the right loom to fit the 6 × 6 shell ports |
| 6 + 2 | M2.5 thread-forming screws | 8 long for decks, 12 through north tabs, 2.3 pilots. Test retention in printed scrap |
| 1 set | Printed parts, insulating foam tape, shims, cable clips and compatible structural adhesive | No fasteners attach to the tablet |

The stick and panel controls are envelopes pending part selection. Verify nut clearance, full tilt and click travel on one deck first. Cosmetic caps, legends and status stripes are render details. There is no custom molded mechanism in this revision.

## Populate and wire

Pin 1 is the rounded-square pad. Face the component side with U1 at the top. Fit passives and expanders first. U2 left is 0x20 and U3 right is 0x21. Their P0–P7 inputs default high. Connect each switch from input to common ground. The XIAO supplies 3.3 V to both expanders and pots. D4/GPIO5 is SDA and D5/GPIO6 is SCL. Wire the XIAO via low-profile pins and trim protruding leads before mounting. Check pin spacing against an actual module or a 1:1 plot.

| Pad from top | J1 left | J2 right |
| ---: | --- | --- |
| 1 | 3.3 V | 3.3 V |
| 2 | GND | GND |
| 3 | LX · D0/GPIO1 | RX · D3/GPIO4 |
| 4 | LY · D1/GPIO2 | RY · D8/GPIO7 |
| 5 | Up | A |
| 6 | Right | B |
| 7 | Down | X |
| 8 | Left | Y |
| 9 | L1 | R1 |
| 10 | L2 | R2 |
| 11 | Stick click | Stick click |
| 12 | Back | Start |

Pot ends go to 1 and 2, wipers to 3 and 4. Arrange positive voltage toward right and down. Swap the relevant end connections if reversed. All 12 wires from J2 cross the lower rail. Keep the bundle clear of the battery latch. The render shows its path, omitting the individual internal conductors and clips.

## Print and assemble

1. Slice at 100% in mm. Start with PETG, a 0.4 nozzle, 0.2 layers and four walls. Place tubs open side up and decks flat. Print channels on the long outer wall with the slot upward. Support tabs, side bores and openings as needed. Test the rail cross-section before committing to both shells.
2. Dry-fit the two tubs 152 apart on a flat jig. The lower rail spans the inner walls at Y = −42, centered at Z = −6. Check the upper rail holes at X = ±82, Y = 39 align. Bond only the lower rail ends to the tubs. Keep adhesive out of the slot. Verify bond strength using a dummy load before inserting the Tab5.
3. Install switches and sticks. Mount the sticks under the decks with insulating adhesive or a module-specific adapter. Center the left PCB at (−104, 10), component side up. Four printed lands support insulating adhesive. Check solder points clear the lands and the USB-C plug enters without loading the socket. Fit the C end before closing the tub if necessary.
4. Secure the cross-grip loom behind the south rail with adhesive clips and leave slack at both ends. Fit the six ordinary screws, leaving the two inner north holes free.
5. With power off, fit the battery and plug the low-profile A end into the Tab5 before lowering it into the bottom channel. Guide the cable into the left gap. The channels provide 12.8 internal thickness and 129 between stops. Shim with thin soft tape to eliminate play without squeezing the glass.
6. Lower the north channel over the tablet and fasten both tabs through the decks. Check that the rail clears the tablet's buttons, vents and port openings. Remove the rail to undock. Always support the tablet independently until retention has been load-tested.

## Bench checks before handheld use

* Check rail continuity, polarity and resistance between supply and ground with power off. Flash from a PC and verify USB enumeration and neutral readings. Exercise diagonals, opposite directions, simultaneous key presses, both clicks, triggers and reconnects.
* Disconnect the PC. Run an HID host on the Tab5, enable USB-A and measure VBUS and current on battery during attachment and steady use. The 250 mA descriptor setting is a design request. Verify host capability, pre-enumeration and suspend current before relying on it. No radio is required.
* Power flows from the Tab5 through the cable and onboard regulator. Leave XIAO BAT and 5V pads unconnected externally. No direct NP-F550 connection, boost circuit or second USB supply is part of A1.
* Check for a pinched cable, port strain or rail flex during normal hand loads. Record actual tolerances and control SKUs before revising the printed parts.
