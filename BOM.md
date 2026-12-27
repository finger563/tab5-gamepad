# A3.1 shopping list · one Tab5 gamepad

US sourcing, checked December 27, 2026. Links go to suppliers or fabrication files. Quantities are for one build. Buy only the supplies you lack. The two joystick clicks are integral, so there are 14 discrete switches and 16 digital inputs. This design is awaiting physical validation. Start with the control samples and a test print.

## Electronics

| Install | Buy | Reference | Manufacturer and order link | Fit or ordering detail |
|---:|---:|---|---|---|
| 2 | 2 | Grip JS1 × 2 | [Adafruit 5628](https://www.adafruit.com/product/5628) | K-Silver JP19-012, six inline leads at 2 mm, 10 kΩ axes, click and 15 mm cap included. [Drawing](https://cdn-shop.adafruit.com/product-files/5628/P5628_C17894-001-A+datasheet.png) |
| 14 | 14 | Grip SW1–5 × 2 and Shoulder SW1–2 × 2 | [Omron B3F-1000 · DigiKey SW400-ND](https://www.digikey.com/en/products/detail/aratas-formerly-omron-components/B3F-1000/33150) | 6 × 6 mm, 4.3 mm seated height, 100 gf, 0.25 mm travel. A different actuator height changes preload |
| 1 | 1 | Carrier U1 | [Seeed Studio 113991114](https://www.digikey.com/en/products/detail/seeed-technology-co-ltd/113991114/19285530) | Standard XIAO ESP32-S3, 8 MB flash, onboard USB-C and 3.3 V regulator |
| 2 | 2 | U1 interconnect | [Sullins PEC07SAAN](https://www.digikey.com/en/products/detail/sullins-connector-solutions/PEC07SAAN/859160) | Two seven-position 2.54 mm rows. Skip if equivalent headers ship with the XIAO. Trim both sides after soldering |
| 2 | 2 | Carrier U2, U3 | [TI PCF8574N](https://www.digikey.com/en/products/detail/texas-instruments/PCF8574N/484957) | 16-pin PDIP, 7.62 mm rows. The PCF8574A uses different addresses |
| 6 | 6 | Carrier C1–C6 | [KEMET C320C104K5R5TA](https://www.digikey.com/en/products/detail/kemet/C320C104K5R5TA/818040) | 100 nF X7R radial, 2.54 mm pitch |
| 2 | 2 | Carrier RN1, RN2 | [Bourns 4609X-101-222LF](https://www.digikey.com/en/products/detail/bourns-inc/4609X-101-222LF/3593652) | Nine-pin SIP, eight bussed 2.2 kΩ resistors. Pin 1 common to 3.3 V |
| 2 | 2 | Carrier R1, R2 | [Stackpole CF14JT4K70](https://www.digikey.com/en/products/detail/stackpole-electronics-inc/CF14JT4K70/1741428) | 4.7 kΩ, ¼ W, axial, form leads to 7.62 mm |
| 1 | 1 | Host plug | [Adafruit 4109](https://www.adafruit.com/product/4109) | Straight USB-A male, 30 × 17 × 5 mm overall |
| 1 | 1 | Device plug | [Adafruit 4108](https://www.adafruit.com/product/4108) | Straight USB-C male, 23 × 17 × 3 mm overall |
| 1 | 1 | USB interconnect | [Adafruit 3560](https://www.adafruit.com/product/3560) | Matching 100 × 10 mm DIY ribbon for both adapters. The adapters alone do not include it |
| 2 looms | 3 × 1 m | All J pads | [Adafruit 3889](https://www.adafruit.com/product/3889) | Four-conductor 30 AWG silicone ribbon, 12 conductor-metres total. Peel apart, mark and direct-solder. No crimp connectors |
| 1 if needed | 1 | Host and battery | [M5Stack K145 kit](https://shop.m5stack.com/products/m5stack-tab5-iot-development-kit-esp32-p4) | Select **With NP-F550 Battery**. Omit if already owned. No additional controller cell |

The 5628 was listed at $4.50 and DigiKey listed the B3F-1000 at $0.35 in single quantities. That puts the sticks and discrete switches at **$13.90** before volume breaks, tax or shipping. Supplier inventory and prices can change.

## Fabricated boards

Upload each ZIP separately to [JLCPCB](https://cart.jlcpcb.com/quote) or [PCBWay](https://www.pcbway.com/orderonline.aspx). Order bare two-layer FR-4 with 1 oz copper, solder mask and top silk. Use the smallest offered quantity covering the build. Five of each is sufficient for two controllers. All parts are hand-soldered through-hole. No stencil is needed.

| Install | Gerber and Excellon ZIP | Finished size | Thickness |
|---:|---|---|---|
| 1 | [Carrier](electrical/fabrication/Tab5-A3-1.6mm.zip) | 38.10 × 55.88 mm | 1.6 mm |
| 2 | [Grip](electrical/fabrication/Grip-A3.1-1.2mm.zip) | 42 × 74 mm | **1.2 mm** |
| 2 | [Shoulder](electrical/fabrication/Shoulder-A3-1.6mm.zip) | 35 × 12 mm | 1.6 mm |

## Printed parts and fasteners

Print in PETG or upload the linked files to [JLC3DP](https://jlc3dp.com/3d-printing-quote). Choose mm, 100% scale. The colors in the renders are optional. One [1 kg spool of PETG](https://www.prusa3d.com/product/prusament-petg-jet-black-1kg/) covers the design with room for test prints.

| Install | Order or print | Purpose |
|---:|---|---|
| 1 each | [Left tub](mechanical/print/Left%20tub.stl) · [Right tub](mechanical/print/Right%20tub.stl) | Lower shells |
| 1 each | [Left deck](mechanical/print/Left%20deck.stl) · [Right deck](mechanical/print/Right%20deck.stl) | Faceplates with six board bosses per side |
| 1 each | [South](mechanical/print/South.stl) · [North](mechanical/print/North.stl) | Two removable retention rails |
| 14 | [Plunger](mechanical/print/Plunger.stl) | 10 face, 4 shoulder. Print at least two extra to check fit. Legends are optional paint |
| 16 | [M2.5 × 6 mm · buy two 10-packs](https://monsterbolts.com/products/m2-5-socket-head-cap-screws-stainless-steel-a2-18-8) | Twelve Grip and four Shoulder screws |
| 4 | [M2.5 × 8 mm · buy one 10-pack](https://monsterbolts.com/products/m2-5-socket-head-cap-screws-stainless-steel-a2-18-8) | Outer deck screws |
| 4 | [M2.5 × 12 mm · buy one 10-pack](https://monsterbolts.com/products/m2-5-socket-head-cap-screws-stainless-steel-a2-18-8) | Two per rail through the inner deck mounts |

All three links use the same length selector. Choose A2 stainless socket caps with 0.45 mm pitch. Tap the printed pilots before fitting. No nuts or heat-set inserts are used.

## Consumables

| Buy if needed | Item | Application |
|---:|---|---|
| 1 | [Gorilla 42001 clear two-part epoxy](https://www.homedepot.com/p/100670610) | Tack insulated carrier landing pads and reinforce stationary stick housing edges. Test adhesion on printed scrap first |
| 1 roll | [Bertech PPTA-1/4 tape](https://www.digikey.com/en/products/detail/bertech/PPTA-1-4/14670888) | Insulate PCB backs, label the black leads, secure the loom and build up thin rail shims where needed |
| 1 spool | [Adafruit 1930 SAC305 flux-core solder](https://www.adafruit.com/product/1930) | Board and wire joints |

Assumes access to a soldering iron, wire strippers, flush cutters, multimeter, calipers, a 2 mm hex key, an M2.5 × 0.45 bottoming tap and a USB data port for flashing. See the [assembly and pin map](ASSEMBLY.md) before placing an order.
