# Archived A5 pre-order review · 7a070a4

This report concerns the old A5 harness only. See [current results](HARDWARE_REVIEW.md) for the revised lower rail, wire paths and fit gauges.

**Hold the PCB order pending a left harness fit check.** The socketed boards fit the nominal rigid model. The illustrated wiring does not. There is space for straight bundles and no demonstrated need to move a module. The turns at the left plugs and the assembly motion remain unproven. The A5 animation is unsuitable as a routing or cut-length template.

## Rigid stack

I compared Adafruit's [5545](https://github.com/adafruit/Adafruit-PCF8574-PCB) and [1083 QT](https://github.com/adafruit/ADS1X15-Breakout-Board-PCBs) Eagle outlines, header locations and net order with Grip. Both outlines are 25.4 × 17.78 mm with rows 12.70 mm apart. The two board centers are 23 mm apart, leaving 5.22 mm edge to edge. Do not substitute the older ADS1015 footprint. Neither QT connector takes a cable here.

The grip PCB rear is at Z = −8.50 mm and the nominal flat floor at −28.00 mm. Allow 8.51 mm for the [Sullins socket](https://www.digikey.com/en/products/detail/sullins-connector-solutions/PPTC061LFBN-RC/810145), 2.54 for male header plastic, 1.60 for the breakout PCB and 3.00 for the tallest modeled component. That totals 15.65 mm and leaves **3.85 mm**. Check actual seated height including pins, solder, connectors and any unseated gap. The model uses 8.50 mm sockets.

| Stack | Sampled shell gap | Nearest mounting screw gap | Nearest local PH body gap |
|---|---:|---:|---:|
| Left PCF8574 U3 | 4.46 mm | 2.22 mm | 3.82 mm |
| Left ADS1015 U4 | 3.86 mm | 7.57 mm | 9.88 mm |
| Right PCF8574 U3 | 3.86 mm | 2.22 mm | 3.82 mm |
| Right ADS1015 U4 | 3.86 mm | 7.57 mm | 9.88 mm |

The left U4 edge stops 2.92 mm short of the carrier in plan view. The sampled three-dimensional gap to the nearest carrier PH body is 4.48 mm. The closer shoulder board is 8.13 mm from right U3. No module-to-tub, screw, PH body or carrier mesh crossing was found. These are nominal vertex-to-surface samples, not guaranteed minimum tolerances. Keep looms off module faces. The carrier backside has just **1.2 mm** to the flat floor away from the bond lands. Trim, insulate and check every solder tail. Allow for printed wall variation.

## Harness issues

* All five local left bus wires and all three left shoulder wires approach their grip plug from the PCB side. Their first segment away from the plug must point toward the tub floor (−Z). A wire crosses each left PH shroud. Two shoulder leads cross the middle screw head near world (−101, 4), Grip coordinates (38, 28). The existing drawings omit realistic strain relief.
* The audit detects 21 wire-pair surface intersections, including every pair in the long bus. Some crossings are at the fan-outs. The long wires converge near the right connector. No long bus wire penetrated a rigid obstacle other than its intended plugs.
* The cross-grip curves measure 286.7–297.5 mm between simplified exits. The listed 304.8 mm leads have only about 7 mm nominal excess on the longest route before accounting for crimp engagement, exit bends and service slack. Test a longer harness first, around 330 mm as a starting estimate. The local curves measure 18–24 mm against 50.8 mm stock. Do not cut the shoulder stock at 100/52 until the two real routes have been measured.
* [JST PH](https://www.jst-mfg.com/product/pdf/eng/ePH.pdf) top entry mates at 8 mm height and accepts up to 1.5 mm insulation OD. Five at that limit span 7.5 mm in an 8 mm slot before tape, leaving just 0.25 mm per side. Prefer three plus two. The modeled bus uses 1.26 mm OD. Check actual leads and bend limits. PH shrouds are asymmetric about the pins and Blender uses centered envelopes.

## Space available for a routing trial

The following rectangular regions cleared the modeled rigid parts individually. Coordinates in mm use glass center as origin, X toward the right grip, Y toward the shoulders, Z toward the user. These are disconnected space checks. They exclude turns, wire stiffness, solder joints and simultaneous motion.

| Region | X | Y | Z | Use |
|---|---|---|---|---|
| Left shoulder | −103.5…−98.5 | −21…28 | −15.5…−13.5 | Three abreast, behind the screw heads |
| Left bus | −99.5…−94.5 | −40.2…1 | −21.3…−17.8 | Separate deeper 3+2 bundle |
| Lower rail | −95…93 | −45.2…−40.2 | −20.2…−16.7 | 3+2, clear of tabs |
| Left outer pocket | −139…−133 | 7…22 | −24…−17 | Trial slack, avoid R3 above this region |
| Right lower pocket | 96…112 | −39…−16 | −26…−19 | Trial long bus slack |

A straight 1.5 mm OD wire swept axially from each modeled exit first meets an obstruction at about 8 mm for both carrier plugs and left Grip J1, 11.3 mm for left J2 and right J1, and 10.8 mm for right J2. These distances are not bend radii.

## Release check before buying boards

1. Use the production left deck and tub, carrier and Grip 1:1 layer plots on 1.6 and 1.2 mm stock, real mating PH pairs and the screw heads. The fixed-stick quick print lacks the internal hardware. Mount dummy stacks 25.4 × 17.78 × 15.65 mm or the actual seated modules. Include the XIAO, header tails and shoulder board.
2. Seat the plugs with the case open. Start each wire straight out of its plug, route behind the middle screw and keep the two looms at separate depths. Check the transition into left J2 and the short bus loop first. Repeat with the right grip and lower rail in place.
3. Close without using screws to pull the shell shut. Reopen and check for marks, connector lift, flattened insulation and tension. Verify service access and measure actual crimp-to-crimp lengths. I would aim for at least 1 mm residual hard-part clearance at module tops after tolerances. If the left leads need a kink or push the deck up, revise the connector positions or orientation before fabrication.

Reproduce the audit using the original 7a070a4 Blender file with `blender -b mechanical/Tab5.blend --python-exit-code 1 -P mechanical/review_a5.py`. It reports contacts for manual review, including intentional plug and solder endpoints. Negative exit alignment means the wire bends back into its plug. No production files were changed.
