# A5.5 shopping list · one Tab5 gamepad

US sourcing, checked December 27, 2026. Links go to suppliers or fabrication files. Quantities are for one build. Buy only the supplies you lack. The two joystick clicks are integral, so there are 14 discrete switches and 16 digital inputs. This design is awaiting physical validation. Try the [printable wiring gauges](mechanical/gauges/FIT.md) before ordering boards. Use both A5.4 tubs with new A5.5 decks, North rail and latch parts. Keep the A5.2 carrier. The A5 Grip boards, A3 shoulders and A5.1 South rail still fit.

## Estimated cost for one A5.5 build

**Budget $123–163 delivered in the continental US before tax**, excluding the Tab5, battery, tools and consumables already on hand. This assumes home printing, hand assembly, socketed Adafruit modules and the spring four-pack below. Prices are estimates in USD. Check the seller at checkout, especially for surplus and PCB shipping.

| Order | Estimate |
|---|---:|
| XIAO, two joysticks and fourteen switches | $20.68 |
| Two PCF8574 and two ADS1015 Adafruit boards | $29.80 |
| Both USB adapters and ribbon | $11.40 |
| Sockets and headers | $5–7 |
| JST PH headers, housings and leads | $7–9 |
| Four TDK capacitors ($0.27 each) | $1.08 |
| Two resistor networks and R3 | ~$1 |
| Three minimum PCB batches | $6–15 |
| One pack of four springs, two spare | $14 |
| Screw packs and PETG used | $9–15 |
| **Subtotal** | **$105–125** |
| Other shipping allowance | $18–38 |

### Spring and capacitor sourcing

* Buy one [LC-016A-01-S four-pack](https://www.ebay.com/itm/273810640990) if available. The listing is for unused open-box stock with US standard shipping included. Verify the part number and delivered price. The [factory option](https://www.leespring.com/product/compression-spring-lc016a01s-stainless-steel) is $8.04 each plus [a $20 handling charge below $40](https://www.leespring.com/faq), or $36.08 for two before any further shipping. The four-pack saves $22.08 on the first order. Both sources specify the same spring. Check the 3.05 mm OD, 6.35 mm free length and return action in the [single-latch sample](mechanical/gauges/FIT.md) before installing.
* Four [TDK FG18X7R1H104KNT06](https://www.digikey.com/en/products/detail/tdk/FG18X7R1H104KNT06/5811870) save $4.88 against four [KEMET C320C104K5R5TA](https://www.digikey.com/en/products/detail/kemet/C320C104K5R5TA/818040) at $1.49 each. Order cut tape. Both are 100 nF ±10%, 50 V X7R. The [TDK dimensions](https://product.tdk.com/en/search/capacitor/ceramic/lead-mlcc/info?part_no=FG18X7R1H104KNT06) give a maximum 4.00 × 2.50 mm body footprint and 5.50 mm seated height. The Grip has 6.30 mm of deck space here. The fit check uses the TDK envelope including 0.20 mm extra seating height and 0.15 mm lateral allowance per side. Renders show a generic capacitor.
* **Dry-fit C5 and C6 on the switch side.** The 1.00 mm plated holes are 2.54 mm apart. Nominal lead spacing is 2.50 mm (2.30–3.00 mm range), with leads up to 0.60 mm diameter. If necessary, support the leads and gently adjust their spacing away from the ceramic before insertion. Avoid stressing the body. Aim for 5.50 mm or less above the PCB, reject anything above 5.70 mm, and trim rear solder tails to 1.20 mm or less. Check both decks close without pressure.

## Electronics

| Install | Buy | Reference | Manufacturer and order link | Fit or ordering detail |
|---:|---:|---|---|---|
| 2 | 2 | Grip JS1 × 2 | [Adafruit 5628](https://www.adafruit.com/product/5628) | K-Silver JP19-012, six inline leads at 2 mm, 10 kΩ axes, click and 15 mm cap included. [Drawing](https://cdn-shop.adafruit.com/product-files/5628/P5628_C17894-001-A+datasheet.png) |
| 14 | 14 | Grip SW1–5 × 2 and Shoulder SW1–2 × 2 | [Omron B3F-1000 · DigiKey SW400-ND](https://www.digikey.com/en/products/detail/aratas-formerly-omron-components/B3F-1000/33150) | 6 × 6 mm, 4.3 mm seated height, 100 gf, 0.25 mm travel. A different actuator height changes preload |
| 1 | 1 | Carrier U1 | [Seeed Studio 113991114](https://www.digikey.com/en/products/detail/seeed-technology-co-ltd/113991114/19285530) | Standard XIAO ESP32-S3, 8 MB flash, onboard USB-C and 3.3 V regulator |
| 2 | 2 | U1 interconnect | [Sullins PEC07SAAN](https://www.digikey.com/en/products/detail/sullins-connector-solutions/PEC07SAAN/859160) | Two seven-position 2.54 mm rows. Skip if equivalent headers ship with the XIAO. Trim both sides after soldering |
| 2 | 2 | Each Grip U3 | [Adafruit 5545 PCF8574](https://www.adafruit.com/product/5545) | QT board with 6 + 10 header positions. JP1 selects A0 and U4 ADDR together |
| 2 | 2 | Each Grip U4 | [Adafruit 1083 ADS1015](https://www.adafruit.com/product/1083) | 12-bit STEMMA QT revision with two 6-pin rows, 12.7 mm apart. Avoid the legacy single-row version |
| 6 | 6 | U3 and U4 sockets | [Sullins PPTC061LFBN-RC](https://www.digikey.com/en/products/detail/sullins-connector-solutions/PPTC061LFBN-RC/810145) | 1 × 6, 2.54 mm pitch, 8.51 mm height |
| 2 | 2 | U3 socket | [Sullins PPTC101LFBN-RC](https://www.digikey.com/en/products/detail/sullins-connector-solutions/PPTC101LFBN-RC/810149) | 1 × 10, same mounting height |
| 56 pins | 1 pack if needed | U3 and U4 male pins | [Adafruit 392](https://www.adafruit.com/product/392) | Per grip, break into three 6-pin rows and one 10-pin row. Use included pins if supplied |
| 4 | 4 | Grip C5, C6 × 2 | [TDK FG18X7R1H104KNT06 · DigiKey 445-173265-1-ND](https://www.digikey.com/en/products/detail/tdk/FG18X7R1H104KNT06/5811870) | $1.08 for four. 100 nF X7R radial, 2.50 mm lead spacing. See fit notes above |
| 2 | 2 | Grip RN2 × 2 | [Bourns 4609X-101-222LF](https://www.digikey.com/en/products/detail/bourns-inc/4609X-101-222LF/3593652) | Nine-pin SIP, eight bussed 2.2 kΩ resistors. Pin 1 common to 3.3 V |
| 1 | 1 | Carrier R3 | [Stackpole CF14JT4K70](https://www.digikey.com/en/products/detail/stackpole-electronics-inc/CF14JT4K70/1741428) | 4.7 kΩ, ¼ W, axial, form leads to 7.62 mm for INT. Leave R1 and R2 empty |
| 2 | 0 | Grip JP1 × 2 | Short clipped component leads | Bridge 1–2 on left and 2–3 on right. Never join all three |
| 1 | 1 | Host plug | [Adafruit 4109](https://www.adafruit.com/product/4109) | Straight USB-A male, 30 × 17 × 5 mm overall |
| 1 | 1 | Device plug | [Adafruit 4108](https://www.adafruit.com/product/4108) | Straight USB-C male, 23 × 17 × 3 mm overall |
| 1 | 1 | USB interconnect | [Adafruit 3560](https://www.adafruit.com/product/3560) | Matching 100 × 10 mm DIY ribbon for both adapters. The adapters alone do not include it |
| 1 if needed | 1 | Host and battery | [M5Stack K145 kit](https://shop.m5stack.com/products/m5stack-tab5-iot-development-kit-esp32-p4) | Select **With NP-F550 Battery**. Omit if already owned. No additional controller cell |

The estimate uses $4.50 per 5628 and the ten-piece price break of $0.299 per B3F-1000, or **$13.19** for all controls. Supplier inventory and prices can change.

## Removable harnesses

All six PCB headers are top-entry JST PH with 2 mm pitch. Buy four five-way and two three-way housings. Use 13 black double-ended 24 AWG PH jumpers. No crimp tool or loose terminals are needed.

| Qty | Item | Location |
|---:|---|---|
| 4 | [B5B-PH-K-S](https://www.digikey.com/en/products/detail/jst-sales-america-inc/B5B-PH-K-S/926614) | Carrier J1/J2 and both Grip J1s |
| 4 | [PHR-5](https://www.digikey.com/en/products/detail/jst-sales-america-inc/PHR-5/608605) | Both bus harnesses |
| 2 | [B3B-PH-K-S](https://www.digikey.com/en/products/detail/jst-sales-america-inc/B3B-PH-K-S/926612) | Both Grip J2s |
| 2 | [PHR-3](https://www.digikey.com/en/products/detail/jst-sales-america-inc/PHR-3/527357) | One per shoulder pigtail |
| 5 | [JST ASPHSPH24K51](https://www.digikey.com/en/products/detail/jst-sales-america-inc/ASPHSPH24K51/6009457) | [2 inch](https://gam-gec.com/wp-content/uploads/2018/10/GAM-058.pdf) · left bus, keep both ends |
| 5 | [JST ASPHSPH24K305](https://www.digikey.com/en/products/detail/jst-sales-america-inc/ASPHSPH24K305/6009459) | [12 inch](https://gam-gec.com/wp-content/uploads/2018/10/GAM-060.pdf) · right bus, keep both ends |
| 3 | [JST ASPHSPH24K152](https://www.digikey.com/en/products/detail/jst-sales-america-inc/ASPHSPH24K152/6009458) | [6 inch](https://gam-gec.com/wp-content/uploads/2018/10/GAM-059.pdf) · split each into one longer left and one shorter right shoulder lead |

Drawing lengths are 50.8, 304.8 and 152.4 mm inside the terminals, each ±5 mm. The [wire schedule](https://finger563.github.io/tab5-gamepad/harness.csv) measures free wire outside the housings. Check the actual jacket diameter and flexibility on receipt. The CAD envelope uses the [JST PH terminal limit](https://www.jst-mfg.com/product/pdf/eng/ePH.pdf) of 1.50 mm OD. Label both ends before loading the housings. Blender colors identify signals. Follow the [cut and solder instructions](ASSEMBLY.md) for the shoulders.

## Fabricated boards

Upload each ZIP separately to [JLCPCB](https://cart.jlcpcb.com/quote) or [PCBWay](https://www.pcbway.com/orderonline.aspx). Order bare two-layer FR-4 with 1 oz copper, solder mask and silkscreen on both sides. Use the smallest offered quantity covering the build. Five of each is sufficient for two controllers. All parts are hand-soldered through-hole. No stencil is needed.

| Install | Gerber and Excellon ZIP | Finished size | Thickness |
|---:|---|---|---|
| 1 | [Carrier](electrical/fabrication/Tab5-A5.2-1.6mm.zip) | 38.10 × 30.48 mm | 1.6 mm |
| 2 | [Universal Grip](electrical/fabrication/Grip-A5-1.2mm.zip) | 42 × 74 mm | **1.2 mm** |
| 2 | [Shoulder](electrical/fabrication/Shoulder-A3-1.6mm.zip) | 35 × 12 mm | 1.6 mm |

## Printed parts and fasteners

Print in PETG or upload the linked files to [JLC3DP](https://jlc3dp.com/3d-printing-quote). Choose mm, 100% scale. The colors in the renders are optional. One [1 kg spool of PETG](https://www.prusa3d.com/product/prusament-petg-jet-black-1kg/) covers the design with room for test prints.

| Install | Order or print | Purpose |
|---:|---|---|
| 1 each | [Left tub](mechanical/print/Left%20tub.stl) · [Right tub](mechanical/print/Right%20tub.stl) | Lower shells with shoulder guides and nine Grip support ledges each |
| 1 each | [Left deck](mechanical/print/Left%20deck.stl) · [Right deck](mechanical/print/Right%20deck.stl) | Faceplates with six Grip locator pins and two shoulder capture ribs each |
| 1 each | [South](mechanical/print/South.stl) · [North](mechanical/print/North.stl) | Fixed A5.1 South with three wire saddles and sliding A5.5 North |
| 2 each | [Dovetail](mechanical/print/Dovetail.stl) · [Latch button](mechanical/print/Latch%20button.stl) | Print identical pairs without mirroring. Use a contrasting button color to see engagement |
| 2 | [Lee Spring LC016A01S · $14 four-pack](https://www.ebay.com/itm/273810640990) · [Factory fallback](https://www.leespring.com/product/compression-spring-lc016a01s-stainless-steel) | One per button. Ground ends, 3.05 mm OD, 0.41 mm wire, 6.35 mm free length, 2.90 mm solid height, 2.56 N/mm |
| 14 | [Plunger](mechanical/print/Plunger.stl) | 10 face, 4 shoulder. Print at least two extra to check fit. Legends are optional paint |
| 4 | [M2.5 × 8 mm · buy one 10-pack](https://monsterbolts.com/products/m2-5-socket-head-cap-screws-stainless-steel-a2-18-8) | Outer deck screws |
| 4 | [M2.5 × 12 mm · buy one 10-pack](https://monsterbolts.com/products/m2-5-socket-head-cap-screws-stainless-steel-a2-18-8) | Two through South and one through each fixed dovetail. Leave installed when docking |
| 3 | [Accu SSCF-M2-4-A2](https://www.accu.co.uk/metric-cap-head-screws/3790-SSCF-M2-4-A2) | Carrier only, M2 × 0.4 × 4 mm socket caps, 1.5 mm hex. No washers |

**11 screws total.** Each Grip PCB and Shoulder PCB is captured by the enclosure. Omit all M2.5 × 6 screws. The two M2.5 links use the same length selector. Choose A2 stainless socket caps with 0.45 mm pitch. Tap the printed pilots before fitting. No nuts or heat-set inserts are used.

## Consumables

| Buy if needed | Item | Application |
|---:|---|---|
| 1 | [Gorilla 42001 clear two-part epoxy](https://www.homedepot.com/p/100670610) | Reinforce stationary stick housing edges. Test adhesion on printed scrap first |
| 1 roll | [Bertech PPTA-1/4 tape](https://www.digikey.com/en/products/detail/bertech/PPTA-1-4/14670888) | Insulate PCB backs, label the black leads, bridge the three 7 mm saddles with 6.35 mm tape, secure the loom and shim loose rails, shoulder board ends or individual Grip ledges after a fit check |
| 1 spool | [Adafruit 1930 SAC305 flux-core solder](https://www.adafruit.com/product/1930) | Board and wire joints |

Assumes access to a soldering iron, wire strippers, flush cutters, multimeter, calipers, 1.5 and 2 mm hex keys, M2 × 0.4 and M2.5 × 0.45 bottoming taps with depth stops and a USB data port for flashing. See the [assembly and pin map](ASSEMBLY.md) before placing an order.
