# A6 pre-order review

**CAD checks passed. Physical validation is still open.** Use A5.4 tubs and A5.5 decks with the A5.2 carrier. Use two A6 universal Grips and two A3 Shoulder boards. Keep the [A5.5 socketed design](https://github.com/finger563/tab5-gamepad/releases/tag/A5.5) separate. Try the [printed substitutes](mechanical/gauges/FIT.md) and the actual jumpers before ordering a batch. The smallest gaps are under half a millimetre.

## A6 integrated rear electronics

The board outline, six supports, controller inputs and harness locations stay fixed. The updated [printable gauge](mechanical/gauges/FIT.md) projects 2.75 mm behind the board at U3 instead of the old 15.65 mm module stack. The controller’s outside dimensions are unchanged. The extra space belongs to the wiring and carrier.

[The fit test](mechanical/clearance.py) checks the rear devices, their lands and solder tails against both shells, one another, the carrier and connectors. Each board is checked in its actual orientation. The six placement centers in [rear.json](electrical/Grip/rear.json) feed Blender and KiCad. CI compares the assembled centers to the placement export and independently checks land sizes, pitches, mirroring, paste layers and net assignments. It checks the 34 rear paste flashes on each board. Remaining through-hole footprints use simplified models. Check physical pin 1 and actual component availability before ordering.

## A5.5 sliding North rail

The two upper M2.5 × 12 screws now secure keyed dovetails to the grips. The undercuts resist lift. The closed ends stop insertion and each button independently blocks withdrawal. The nominal roof gap is 0.30 mm. Each Ø5.2 mm nose runs in a Ø5.7 mm guide, enters a Ø6.2 mm hole and sits 0.45 mm below the rail surface. A 2.0 mm stroke takes the nose from 1.50 mm engagement to 0.50 mm clear.

| Per [LC016A01S spring](https://www.leespring.com/product/compression-spring-lc016a01s-stainless-steel) | Installed length | Above nominal solid | Force | Spring tolerance range |
|---|---:|---:|---:|---:|
| Locked | 5.50 mm | 2.60 mm | 2.18 N | 0.90–3.69 N |
| Fully pressed | 3.50 mm | 0.60 mm | 7.30 N | 5.50–9.33 N |

For the Lee reference spring, force equals rate times compression. The [CSV](https://finger563.github.io/tab5-gamepad/latches.csv) combines the extremes of free length (6.35 ± 0.46 mm) and rate (2.56 ± 0.26 N/mm) at nominal seat positions. A 3.13 mm maximum OD leaves 0.285 mm radial clearance in the 3.70 mm cups. These values exclude print error, friction and spring bow. They do not predict pull-out strength. The worst independent combination gives 9.33 N, just above the catalog’s nominal 9.27 N at solid height. The catalog figure describes a nominal spring at full compression, not a cycle-life rating. For the prototype, select springs near nominal free length and check the actual printed seats. At 6.35 mm free length and 3.40 mm installed, even the high rate predicts 8.32 N. Verify the stroke ends on the flange before coil bind.

**Acxess lighter option** — [PC012-120-5750-SST-0250-CG-N-IN](https://www.thespringstore.com/pc012-120-5750-sst-0250-cg-n-in.html) is 3.048 mm OD, 6.35 mm free, 1.753 mm solid and 0.956 N/mm. The [catalog](https://www.thespringstore.com/media/download-pdf-entire/Stock-Compression-Spring-Catalog.pdf#page=16) and [tolerances](https://www.thespringstore.com/standard-dimension-tolerances-for-stock-springs.html) give a 3.175 mm maximum OD, 6.35 ± 0.381 mm free length and ±10% rate. Nominal preload is 0.81 N, dropping to 0.40 N at the low tolerance corner on nominal seats. Nominal full press is 2.72 N. At 3.40 mm minimum pressed length, worst calculated travel is 3.331 mm and force is 3.50 N, close to the listing’s 3.71 mm and 3.55 N limits. Check actual cup depths and avoid a shorter stop. At 5.60 mm maximum locked length, minimum predicted return is only 0.32 N before friction. The lighter spring needs a physical return test, especially with rough printed guides. Keep the Lee pair if the lighter buttons stick or unlock too easily. Blender shows the Lee coil. CI evaluates the Acxess option from the measured seats and catalog dimensions.

[CI](mechanical/latch_check.py) samples 261 offsets over 26 mm for insertion and release, checks both stops, individual catches, spring lengths and seats, and tests the [single-latch sample](mechanical/gauges/FIT.md). The ramp motion is prescribed. Print the sample first, then exercise the assembled pair with a dummy load over padding. Check independent return, one-sided release, twisting and repeated cycles. Reject binding, cracking or a catch that slips. Wear, fatigue, accidental release and drop resistance remain untested.

### Screwless Grip boards

Each deck has six Ø6.1 mm bearing shoulders. Two diagonal Ø2.44 mm pins and four Ø2.06 mm pins extend 1.0 mm into the existing Ø2.9 mm holes. Nine ledges per tub contact the opposite face at nominal thickness. They reach inward from the sidewalls above the carrier and harness. The right outer ledge passes between the C5 and C6 tails. **Keep the boards supported during assembly.** They are captive only after closing the enclosure.

The [plate calculation](mechanical/flex.py) reads the same [support dimensions](mechanical/seats.json) as Blender. Each row gives side sign, world Y, width, depth and inward edge distance from the grip center in mm. CI probes the built ledges, board faces and locator depths, verifies pin positions against plotted drills, and sweeps the rear components past the ledges as the case closes.

#### Predicted out-of-plane movement

Peak absolute values in mm over the full board, with all seats fitted. Each control is tested independently. The design target for service cases is under 0.10 mm.

| Applied load | Left | Right | Worst thin board, fitted |
|---|---:|---:|---:|
| 2 N button, worst of five | 0.0363 | 0.0362 | 0.0543 |
| 5 N centered stick click | 0.0626 | 0.0601 | 0.0931 |
| 2 N lateral stick load at 12 mm, worst of four directions | 0.0177 | 0.0187 | 0.0276 |
| 10 N click overload | 0.1252 | 0.1202 | 0.1862 |

[Displacement maps](https://finger563.github.io/tab5-gamepad/flex.svg) · [All cases and mesh comparison](https://finger563.github.io/tab5-gamepad/flex.csv)

These are screening loads. The [Omron B3F-1000](https://omronfs.omron.com/en_US/ecb/products/pdf/en-b3f.pdf) has 0.98 N nominal operating force. The stick loads are assumptions to verify on the physical assembly. Lateral inputs apply a 24 N·mm couple across a 12 mm span. The solver uses a free-edge, homogeneous Kirchhoff plate with unilateral spring contacts. It assumes E = 17 GPa, thickness 1.2 mm and Poisson ratio 0.15. The softer case uses 14 GPa and 1.1 mm. Each front post is modeled at 200 N/mm. Rear cantilevers use 1.4 GPa with shear and a 180 N/mm wall spring in series. Effective rear bearing points are at 19 mm from center, 16.5 mm for the longer stick seat and 20 mm for the narrow carrier pass-through. These stiffnesses are engineering assumptions. A separate simply supported plate benchmark gives 0.01138 mm/N at the center versus 0.01137 mm/N from the Navier series. This checks the plate solver independently of the support assumptions. CI checks force and moment balance and compares 1 mm and 0.5 mm grids within 0.005 mm.

**Fit is critical.** A 1.1 mm PCB in the nominal 1.2 mm space can move about 0.193 mm under a 5 N click, including gap take-up. A 10 N overload exceeds the service target even with all seats fitted. Check with the [gauge procedure](mechanical/gauges/FIT.md) and verify the actual assembly. The model omits hole and copper detail, component stiffening, pin shear, case twist, local solder stress, print anisotropy, creep and switch travel. It cannot establish fatigue life or physical button feel.

### Shoulder retention

Each end slides into a flared channel, resting on a 2 mm ledge. The channel walls resist button presses. Two 3.6 × 1.4 mm ribs on the deck block upward motion. Only the existing case screws are needed to close the grip. The Ø2.9 board holes remain unused. The carrier, plungers, wiring and switch positions are unchanged.

| Constraint | Housing span | Board size | Total nominal play |
|---|---:|---:|---:|
| End to end | 35.5 | 35 | 0.5 mm |
| Across the slot | 2.0 | 1.6 | 0.4 mm |
| Stop to deck rib | 12.3 | 12 | 0.3 mm |

CI checks the KiCad outline and thickness, probes the finished slot walls, stops and tabs, and sweeps the populated boards past the extended plungers in 0.25 mm steps. A separate check tests the closed seam near the recessed outer collar. The [small print test](mechanical/gauges/FIT.md) uses the actual guide and deck sections. Test both buttons under repeated presses. Clearance can translate into free movement before the click. Check for rattle, tight slots, preload and flex before printing the full grips. The model does not simulate switch force or wear.

### Carrier retention

Insert the carrier from the heel and slide 39 mm under the shelves, maintaining 1.3 mm clearance over the bosses until aligned. Three M2 × 4 socket caps clamp the 1.6 mm carrier through Ø2.4 non-plated holes. Two support the USB end. The third sits near J2, leaving a flat support under the left loop. Nominal engagement is 2.4 mm in a 3.2 mm blind pilot with 1 mm of floor underneath. CI compares the plotted drills to the Blender axes and checks shanks, pilot depth, boss seat and access above each head with a Ø4 mm shaft before the deck and harness go on. The nearest track edge is 3.49 mm from a mount axis. The conservative pad estimate is 2.95 mm. CI reserves a 2.8 mm radius for the Ø5.2 boss plus hole play. The smallest sampled shaft margin is 0.66 mm beside R3. Test the tap on scrap, check for bottoming and inspect for flex during repeated USB insertion. Thread strength and wear remain untested.

### Nominal installed geometry

| Installed check | Result in mm |
|---|---:|
| Left U3 / U4 to shell, sampled | 7.92 / 11.91 |
| Right U3 / U4 to shell, sampled | 7.92 / 11.71 |
| Closest new rear component to support or shell (C7) | 6.83 |
| Left U4 to conservative PH envelope | 6.78 |
| Wire insulation to wire insulation | 0.319 |
| Insulation to rigid part, left shoulder solder tail | 0.354 |
| Smallest modeled centerline bend radius | 4.72 |

### Pre-crimped lead fit

CI checks four separately dressed sets of 1.50 mm OD wires. These exposed spans bracket the [jumper drawings](BOM.md) with an extra case allowing 4 mm total housing inset on short stock.

| Bus paths | Left / right (mm) | Closest insulation gap (mm) |
|---|---:|---:|
| Short with inset | 41.8 / 295.8 | 0.340 |
| Short | 45.8 / 299.8 | 0.340 |
| Nominal | 50.8 / 304.8 | 0.319 |
| Long | 55.8 / 309.8 | 0.286 |

The drawing dimensions are measured between terminals. Actual free length depends on the seated contacts. Check each lead. These cases do not cover every mixture of lengths or prove that the insulation will hold the bends. The three 6-inch jumpers each supply one left and one right shoulder wire. Paired routes consume under 125 mm of the minimum 147.4 mm inside length, leaving over 22 mm combined for seating, stripping and trimming.

The [automated check](mechanical/clearance.py) compares the 16 evaluated Blender wire surfaces against fixed obstacles and one another. It samples centerlines at intervals up to 0.12 mm, checks nonlocal self-approach, connector positions, axial exit segments and cubic curvature. It rejects sampled gaps at or below 0.25 mm, bends below 4 mm, or unintended intersections. The fixed-part model adds 1.2 mm Grip and 0.8 mm shoulder solder projections plus a 5.6 mm wide symmetric PH shroud envelope for the off-center pin row. The intended wire contacts at their own terminations are excluded locally. The [wire schedule](https://finger563.github.io/tab5-gamepad/harness.csv) reports exposed paths and sampled distances. Treat these as design checks, not guaranteed manufacturing tolerances.

The assembly test sweeps the carrier and fasteners through their installation paths, allowing contact at the seating faces and ignoring intentional thread engagement. The shape keys lift the cross-grip bundle over the three South guides. The animation test checks all 70 installation frames against the rail, the two tubs and other bus conductors. The harness is schematic during plugging and deck closure. The checks do not simulate stiffness, compression, strain, tape creep, solder quality, print shrinkage or hand access. The assumed 4 mm bend threshold is an engineering target. Verify your actual leads tolerate the bends without lifting the plugs. The backside of the carrier has only 1.2 mm to the shell floor off the mounting lands. Keep tails there within 0.8 mm and inspect for contact.

## A6 universal Grip

Both boards share one layout. Each uses a non-A PCF8574 and a 12-bit ADS1015 on the back. Preserve the JST PH cable order and the existing ESPP addresses.

| Connection | Left | Right |
|---|---|---|
| Grip JP1 | 1–2 to ground | 2–3 to 3.3 V |
| U3 PCF8574DWR | 0x20 | 0x21 |
| U4 ADS1015IDGSR | 0x48 | 0x49 |
| Shoulder | Grip J2, GND/L1/L2 | Grip J2, GND/R2/R1 |
| Grip J1 | Carrier J1 | Carrier J2 |

### Package and bus checks

* [TI PCF8574 DW](https://www.ti.com/lit/ds/symlink/pcf8574.pdf) uses 2.00 × 0.60 mm pads on 1.27 mm pitch with 9.30 mm row centers. U3 P0 through P7 map to N, E, S, W, SH2, SH1, CLICK and AUX. A0 follows JP1. Ground A1 and A2.
* [TI ADS1015 DGS](https://www.ti.com/lit/ds/symlink/ads1015.pdf) uses 1.45 × 0.30 mm pads on 0.50 mm pitch with 4.40 mm row centers. ADDR follows JP1. AIN0 and AIN1 sense the two filtered wipers. AIN2 and AIN3 are grounded. Leave pin 2 open.
* C7 and C8 bypass the two ICs on the same copper side. Each Grip adds 4.7 kΩ to 3.3 V on SCL and SDA. Together they present about 2.35 kΩ per line, roughly 1.4 mA when pulled fully low. Leave the carrier R1/R2 open. Verify rise time, noise and voltage at the far end of the harness during simultaneous button and stick activity.
* Both layers have ground pours. Confirm the 0.20 mm spaces between VSSOP pads, solder mask registration, via tenting and fine-pitch assembly capabilities with the fabricator. The rear placement file uses KiCad’s origin and rotation conventions. Inspect the fabricator’s preview before authorizing assembly.

### Button interrupts

Both [PCF8574 open-drain outputs](https://www.ti.com/lit/ds/symlink/pcf8574.pdf) share one line. Pin 5 on carrier J1 and J2 join R3 (4.7 kΩ to 3.3 V) and XIAO D3/GPIO4. On each grip J1 pin 5 goes to U3 INT. Carrier R3 provides the single external pull-up for both U3 pin 13 outputs. The ADS1015 ALERT output is separate and unused.

The ESPP falling-edge callback posts a flag. On the next input iteration, the task reads both expanders to acknowledge changes. It repeats while the line stays low or debounce is pending. It also resynchronizes every eight idle reports (nominally 32 ms). An interrupt can clear if the inputs revert before the read. Very short taps may be lost. Button events do not wake the Tab5 from USB suspend.

### Check on the bench

* With power off, check for shorts, verify the five-wire link and confirm both IC pin 1 pads connect to the selected JP1 end. Power each Grip separately before testing both addresses together.
* Leave carrier R1 and R2 empty. Four nominal 10 kΩ pull-ups in parallel give roughly 2.5 kΩ per bus line. Scope both ends at 100 kHz with the complete dressed harness fitted. Check rise time, low voltage and intermittent reads while exercising the controls.
* The ADS1015 uses gain 1, nominal ±4.096 V full scale with a 3.3 V supply. The firmware normalizes 0–3300 mV into the existing calibration range. The [ADS1015 timing](https://www.ti.com/lit/ds/symlink/ads1015.pdf) allows overlapping single shots at 3300 SPS. The ESPP subclass splits start and read, disables ALERT and waits at least 400 µs from the configuration write. Four configuration writes and four register reads use 324 clocks, about 3.24 ms at 100 kHz. Two button reads add 0.36 ms. The nominal 4 ms budget leaves little time for driver overhead and scheduling. Measure the actual update interval and test diagonals and centering. Unplug only with power off.
* Inspect the U4 leads under magnification and check the clearance of the trimmed tails. The PH shells and flexible paths are estimates. Check bend clearance and slack with the real leads. The shoulder PCBs retain short, soldered leads due to their tight internal gap. The connectors at the other ends let the decks and shoulders separate.
* Recheck battery-powered USB current with all four ICs active. A successful CAD or firmware build does not establish physical fit or timing.

## A3.1 fit history

Both stick centers moved 3 mm toward the screen to (−118, 14) and (104, −24) mm. Each is centered on its grip. The USB bay adds 14 mm to the left gap. The stick-to-button-group distance is now 32.4 mm. Use matching A3.1 decks and Grip boards. The carrier, shoulders and rails are unchanged. Start with the [fixed-control fit model](mechanical/quick/PRINT.md).

## A3 hardware review history

**Prototype status** — Print and test the fit before ordering a batch. Use matching A3 decks and Grip PCBs. The five face switches on each side moved 4 mm relative to A2. The carrier adds six parts. The harness pin order stayed the same.

## Hand fit

| Dimension | A2 | A3 | Reason |
|---|---:|---:|---|
| Stick shaft to four-button group center | 36.9 mm | 33.0 mm | Shorter thumb movement while keeping the 11 mm center-to-key radius |
| Shell length | 108 mm | 119 mm | More support for the ring and little fingers |
| Rear depth at heel from glass | 31 mm | 39 mm | Fill the palm without thickening the shoulder area |
| Overall width | 278 mm | 290 mm | Flare each heel outward 6 mm while retaining stick locations |

The palm surface deepens gradually below the controls. The back has a 9.5 mm outer radius and a 6.5 mm inner radius. The decks have rounded edges and recessed screw heads. Larger heels may feel too full for smaller hands. Test both hands with the battery installed because the pack shifts weight to the right.

## Battery and retention

I incorrectly centered the battery in A2. The [M5Stack housing mesh](https://github.com/m5stack/M5_Hardware/tree/master/Products/C145_Tab5/Structures) and [product photos](https://shop.m5stack.com/products/m5stack-tab5-iot-development-kit-esp32-p4) place the bay along the short edge opposite USB-A. With USB-A on the left as you face the display, the pack is on your right. It appears on the left in the rear render.

The reference body uses [M5Stack dimensions](https://docs.m5stack.com/en/core/Tab5). The modeled battery is 38.4 × 70.8 × 20.7 mm at (+36.3, +2.4, −16.35) mm from glass center, with 6 mm recessed. Treat the pack envelope, vertical offset and latch travel as estimates. The north rail has a relief behind the pack and openings for the latch and power button. Undock to swap batteries. Check SD and tripod access if needed.

A5.5 replaces the original screw-on North rail with a sliding latch assembly. The south rail no longer relies on adhesive. The channels allow 0.8 mm total thickness clearance and 1 mm total end play for the nominal 128 × 80 × 12 mm body. Shim against the frame if needed. Print tolerances, retention force and thread life remain unmeasured.

## Electrical findings

* The [PCF8574](https://www.ti.com/lit/ds/symlink/pcf8574.pdf) sources only tens to hundreds of microamps on a released input subsequently pulled low. That is below the normal 1 mA lower rating of the [B3F-1000](https://omronfs.omron.com/en_US/ecb/products/pdf/en-b3f.pdf), though above its minimum reference load. Both RN2 networks add 2.2 kΩ pull-ups. Budget an extra 1.5 mA per closed contact at 3.3 V, up to 24 mA for all 16.
* Each Grip has local C5 and C6 filters of 100 nF. A nominal 10 kΩ pot gives at most 2.5 kΩ source resistance and a 0.25 ms RC time constant.
* The USB ribbon spans 85.7 mm in the model. Verify seating, bend radius, strain relief and insulation. The 100 mm cable leaves about 14 mm total for insertion and slack. Secure the cross-grip wires behind the south rail, clear of the screw tabs.

## What to verify on the first build

1. Try a deck and plungers with real switches. Check free return, full stick sweep and click. The nominal 0.2 mm free play is small relative to print variation.
2. Assemble both grips around a dummy load first. Test rail retention, then check the real pack, latch, speaker holes and plugs without forcing the dock. The USB socket must carry no structural load.
3. With forearms relaxed, alternate between stick and keys, hold diagonals and reach both shoulder buttons for ten minutes. Look for grip shifts, accidental presses, pressure at the heel and wrist rotation. Try smaller and larger hands.
4. Follow the [bench sequence](ASSEMBLY.md). Verify axis direction and jitter, USB enumeration, voltage and current under battery power, suspend and reconnect. The 250 mA USB descriptor does not establish the available current.

KiCad checks connectivity, schematic parity and routing. Additional tests compare pin maps and placements. Blender checks selected mesh intersections including the pack, rails, cable surface and PCB envelopes. Printable meshes are checked for connectedness and edge orientation. These tests omit manufacturing tolerances, flexible cable mechanics, solder joints, sustained loads and real hand contact.
