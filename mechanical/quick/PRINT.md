# Tab5 fit model · A6 (A5.5 enclosure)

Start with the two thin **controls** prints. Rest them flat, 166 mm apart between the straight inside edges, with the left stick high and the right stick low. Check thumb reach before printing the deeper parts. Each stick moved 3 mm toward the screen and now sits on its grip centerline. The shaft-to-button-group distance is 32.4 mm.

## Ten pieces from eight files

Import the STLs as separate objects in mm at 100%. Keep the scale fixed when arranging them. A 0.4 mm nozzle, 0.24–0.28 mm layers and PLA are a starting point. Use your slicer's preview to check the first layers and supports.

| Pieces | Suggested settings | Orientation |
|---|---|---|
| Left controls, Right controls | 2 walls, 10% infill, 3 solid layers top and bottom | Flat backs down, fixed caps up as supplied |
| Left palm, Right palm | 2 walls, 6–8% infill, 3 solid layers top and bottom | Flat joint down as supplied. Support the small shoulder button overhangs if needed |
| South | 4 walls, 20% infill | Channel up. Support projecting lugs and windows |
| North | 4 walls, 0.16 mm layers | Closed end down, mouths of the tracks upward |
| Dovetail × 2, Latch button × 2 | 4 walls, 0.16 mm layers | Flat crown down for blocks, cup down for buttons. Clear bores and ramps |

For a full fit test use two [Acxess PC012-120-5750-SST-0250-CG-N-IN](https://www.thespringstore.com/pc012-120-5750-sst-0250-cg-n-in.html) springs (see [spring options](https://github.com/finger563/tab5-gamepad/blob/main/BOM.md#spring-and-capacitor-sourcing)), four M2.5 × 12 mm socket cap screws and a 2 mm hex key. Tap the 2.12 mm palm pilots M2.5 × 0.45 with a depth stop before assembly. The pilot depth is 11 mm. Check the fit of the screws without the tablet. Use a thin layer of removable double-sided tape between the flat palm and faceplate surfaces to hold the outer edges down.

1. Flip each palm over and align its shoulder bumps with the top. Match the two faceplate holes to the palm pilots. The sticks should be high on the left and low on the right. The broad heels point down.
2. Attach South (speaker slots) over the lower faceplate holes with two screws. The wider end stop goes on the left, leaving room for USB-A. Place one spring in each deep well and a button over it, cup down. Fit the dovetails over the buttons with the studs in the smaller recesses. Hold them down while fitting the remaining two screws. Test North on both tracks without the tablet. Check that both noses rise and lock. Press both and slide North toward the shoulders to remove it.
3. Over a padded table, seat the powered-off Tab5 with its battery fitted and USB-A on your left. Slide North evenly onto both dovetails toward South. Verify both buttons rise and tug gently on the rail. Stop if the rails bow, the screen is under pressure or either tablet button is pressed. Support the tablet from below throughout the test. Press both releases and slide North off before lifting out the tablet. Leave all screws in place.
4. Test alternating thumbs between the 15 mm stick caps and all four buttons while keeping your index fingers on the shoulders. Check little-finger support, wrist angle, battery clearance and rocking in the channels. Note any desired change in millimetres toward the screen, away from it, up or down.

These grips have solid geometry for sparse slicing. They cannot take electronics. The shoulders, face buttons and thumb pads are fixed at rest height. This tests reach and fit only. It cannot validate stick sweep, button feel, final weight, wiring or retention under load. The South rail includes the A5.1 cable saddles. Reuse both rails if they fit well and are strong enough for the final build. To check the wiring use [the PCB gauges](../gauges/FIT.md) and production shells instead.
