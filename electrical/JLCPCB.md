# A6 Grip · JLCPCB Economic assembly

[Download the order kit](https://finger563.github.io/tab5-gamepad/Grip/Grip-A6-JLCPCB.zip) and unzip it once. Order **one design**, two copies per gamepad. Only the rear SMT parts are factory fitted.

1. Upload **JLC-Gerbers.zip** intact to [JLCPCB](https://jlcpcb.com/quote). Check 42 × 74 mm, two layers, FR-4, **1.2 mm**, 1 oz, green, lead-free HASL. Use a single PCB, no customer panel. Reject a 1.6 mm default because it changes deck fit.
2. Select **Economic PCBA, Bottom only**. Choose two assembled boards if available or assemble all five. Check bare board quantity separately. Leave all through-hole parts off the assembly order.
3. Upload **JLC-CPL.csv** and **one** BOM. Choose **JLC-BOM-basic-passives.csv** for lower feeder fees or **JLC-BOM-exact.csv** for the original KEMET and Yageo parts. Both use the same two TI chips. Quantities are per board. Check four matched part numbers and six placements. Do not accept PCF8574A or an ADS1115 substitution.
4. Enable **Confirm Parts Placement**. Compare against back.png with J1 upper right and J2 lower left. Both U3 and U4 have **pin 1 upper left** in that rear view. C7 sits above U3, C8 right of U4, R4 above R5. The reference shows the final hand-installed connectors too. The CPL preserves KiCad's Gerber origin, mm coordinates and bottom rotations. JLC library zero angles can differ. Resolve any offsets or rotations before approving production.
5. Inspect the 0.50 mm pitch U4 joints for bridges. Hand-fit the remaining parts and set JP1 left 1–2 and right 2–3 per the [assembly instructions](https://github.com/finger563/tab5-gamepad/blob/main/ASSEMBLY.md). Leave carrier R1/R2 empty.

## Parts and cost

JLCPCB public catalog snapshot, 2026-12-28. Each listing indicated Economic and Standard SMT. Inventory is shared and unreserved. Check the matched parts and final quote at checkout.

| Position | Part | JLC code | Class | Stock | USD each, small quantity |
|---|---|---|---|---:|---:|
| U3 | TI PCF8574DWR | [C2652271](https://jlcpcb.com/partdetail/PCF8574DWR/C2652271) | Extended | 3,849 | 2.2143 |
| U4 | TI ADS1015IDGSR | [C193969](https://jlcpcb.com/partdetail/TexasInstruments-ADS1015IDGSR/C193969) | Extended | 2,668 | 2.3336 |
| C7, C8 original | KEMET C0805C104K5RACTU | [C3018562](https://jlcpcb.com/partdetail/KEMET-C0805C104K5RACTU/C3018562) | Extended | 5,062 | 0.0994 |
| R4, R5 original | Yageo RC0805FR-074K7L | [C60816](https://jlcpcb.com/partdetail/YAGEO-RC0805FR074K7L/C60816) | Extended | 597,761 | 0.0029 |
| C7, C8 alternate | Yageo CC0805KRX7R9BB104 | [C49678](https://jlcpcb.com/partdetail/YAGEO-YAGEOCC0805KRX7R9BB104/C49678) | Basic | 12,862,545 | 0.0201 |
| R4, R5 alternate | UNI-ROYAL 0805W8F4701T5E | [C17673](https://jlcpcb.com/partdetail/C17673) | Basic | 4,473,582 | 0.0024 |

Both options use 0805 imperial, 100 nF ±10% X7R 50 V and 4.7 kΩ ±1% 125 mW. No layout or firmware change.

| Assembled Grips | Basic passives | Original passives |
|---:|---:|---:|
| 2 | $28–31 | $35–38 |
| 5 | $41–44 | $49–52 |
| 10 | $58–61 | $67–70 |

Estimates in USD per Grip **order** including a $2–5 bare board allowance. Excludes shipping, import charges, tax, optional services, hand-installed parts and other PCBs. For 10 boards the IC price breaks are $1.9005 and $1.9953. Budget at least 20 of each passive or fitted count plus 10 for attrition, whichever is higher. Actual loss allowances and board pricing depend on checkout.

Five boards with Basic passives cost about $22.74 in chips, $0.45 in passives, $8.18 setup, $1.53 stencil, $6.14 for two Extended feeders and $0.27 for 170 joints, plus bare boards. Original parts add two feeder fees and about $1.60 in passives. This is an estimate based on [assembly fees](https://jlcpcb.com/help/article/pcb-assembly-price) and [capabilities](https://jlcpcb.com/capabilities/pcb-assembly-capabilities). JLCPCB has not reviewed this specific job.

CI generates the [BOM](https://jlcpcb.com/help/article/bill-of-materials-for-pcb-assembly) and [CPL](https://jlcpcb.com/help/article/pick-place-file-for-pcb-assembly) and checks the six centers against the paste Gerber. Stock and prices are a manual snapshot.
