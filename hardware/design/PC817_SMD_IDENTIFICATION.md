# PC817 SMD Identification — ECA Item 2101009006

Status: **official Sharp SMT-gullwing family land pattern is now documented and assigned as a provisional placement candidate; exact ECA stock MPN and sample-to-datasheet match remain unverified. Do not release for fabrication yet.**

## Evidence from the supplied seller listing

ECA item **2101009006** is titled “PC817 SMD” and describes the part as “PC817C, phototransistor output, SMD SOIC-4.” The listing names Sharp Microelectronics as the brand and publishes headline ratings including 80 V collector-emitter, 50 mA collector current, 5000 Vrms isolation and 1.2 V forward voltage.

The listing does not publish a complete manufacturer ordering code, package suffix, CTR test conditions/rank limits, a dimensioned package drawing, or a recommended PCB land pattern. The product photographs show a small four-lead surface-mount package, but photographs are not dimensioned mechanical evidence.

A customer comment on the listing explicitly questions whether the attached datasheet belongs to the PC817; the seller replies that it was checked. This exchange does not resolve the identity. The linked PDF filename is `PC817XxNSZ1B_07Oct16_Sp.pdf`; the file could not be independently retrieved and cross-checked during this review. Therefore, do not treat that PDF as proof that the stock item is a particular Sharp suffix.

## Important correction to the earlier candidate

The previously mentioned Sharp candidate `PC817X3NIP1B` is **not confirmed as the ECA stock part**. Do not enter it as the purchased MPN, do not assume its package drawing applies, and do not use a footprint based on that assumption.

Likewise, do not infer that the seller's phrase “SOIC-4” means the narrow-body `Package_SO:SOP-4_3.8x4.1mm_P2.54mm` footprint. Optocoupler suppliers use inconsistent package naming. Some four-pin SMD PC817 variants retain a wide optocoupler body and 2.54 mm lead pitch; others use a genuinely smaller SOP/SOIC outline. These geometries are not interchangeable.

## Electrical interface compatibility

The logical pin functions required by the captured STATUS_OUTPUT circuit are:

| Pin | Function |
|---:|---|
| 1 | LED anode |
| 2 | LED cathode |
| 3 | Phototransistor emitter |
| 4 | Phototransistor collector |

This is the conventional PC817 pin assignment, but it must still be checked against the exact delivered component's manufacturer drawing and pin-1 mark before assembly. The circuit's present current-limiting resistor and transistor-side pull-up/sink conditions also require a final CTR/temperature/current check once the exact grade is known.

## What is needed to release the footprint

Obtain at least one of the following, tied unambiguously to the physical stock:
1. Manufacturer and complete MPN printed on the reel/bag label, with the matching manufacturer datasheet;
2. A clear top-marking and package photograph plus a seller confirmation of manufacturer/MPN;
3. A dimensioned drawing and recommended land pattern from the actual manufacturer, matched to the purchased part.

Then verify, in millimetres:
- body length, width and height;
- lead pitch within each row;
- row-to-row centre spacing;
- lead width/thickness and gullwing toe length;
- pin-1 orientation and pin numbering;
- recommended copper pad length/width and solder-mask clearance.

If only a loose sample is available, measure the body and lead geometry under magnification and compare it with a manufacturer drawing. A visual resemblance alone is not enough for footprint release.

## Current project decision

- Keep the symbol as a generic four-pin PC817 phototransistor optocoupler with pins 1–4 as listed above.
- Use the Sharp SMT-gullwing land pattern as a provisional candidate for the 21 PC817 placements; keep the exact stock MPN and 1:1 sample match as a fabrication hold.
- Keep BOM item 9 as “PC817C SMD — stock identity TBD”; do not assign Sharp or another manufacturer as confirmed.
- Do not generate manufacturing Gerbers or release the PCB until the exact ECA stock package is confirmed against the candidate land pattern.
- Once the exact part is identified, update the BOM MPN, symbol datasheet field, footprint, 3D model (if available), and CI footprint/netlist checks together.

## Sources

- ECA product listing, item 2101009006: https://eshop.eca.ir/تراشه-اپتوکوپلر-و-اپتوکانتر/1703-تراشه-اپتوکوپلر-pc817-پکیج-smd.html
- ECA-linked PDF (not independently retrieved/verified): https://server4.eca.ir/eshop/000/Optocouplers_IC/PC817XxNSZ1B_07Oct16_Sp.pdf
- ECA product photos: linked from the listing; useful for visual inspection only, not mechanical dimensions.


## New manufacturer-datasheet evidence — 2026-12-12

The official SHARP document for the **PC817XxNSZ1B Series** has now been independently retrieved from SHARP's public site and cross-checked against the ECA-linked PDF filename. The ECA listing identifies the brand as Sharp, describes “PC817C, SMD SOIC-4”, and links a file named `PC817XxNSZ1B_07Oct16_Sp.pdf`. The public SHARP datasheet has the same series identity and explicitly documents both through-hole and SMT gullwing lead-form versions.

The manufacturer datasheet gives:
- SMT gullwing body outline: approximately 6.5 mm long × 4.6 mm wide, with tolerances shown in the drawing;
- pin-row spacing: 7.62 ±0.30 mm on the package outline;
- within-row lead pitch: 2.54 ±0.25 mm;
- recommended PCB land pattern: **8.2 mm pad-column centre spacing, 2.54 mm pad-row pitch, 2.2 × 1.7 mm rectangular pads**;
- conventional pin map: 1 Anode, 2 Cathode, 3 Emitter, 4 Collector;
- model-lineup entry `PC817X3NIP1B` is the SMT gullwing grade-C variant (CTR rank C; the datasheet's listed collector-current range is 10–20 mA under its stated test conditions).

This is materially stronger than a visual guess and is enough to create a project-specific **reference land pattern**. It does not prove that the loose/stock ECA part is exactly `PC817X3NIP1B`; the complete suffix and physical sample marking still need confirmation. The footprint is therefore named and tracked as a candidate, not as a confirmed purchased MPN.

### Provisional custom footprint added

- Library: `hardware/kicad/footprints/Toughening.pretty`
- Footprint: `PC817_Sharp_SMT_Gullwing_8.2x2.54`
- Project library table: `hardware/kicad/fp-lib-table`
- Assigned provisionally to the 16 PLC input optocouplers, 4 MUX-address optocouplers and 1 status-output optocoupler (21 instances).
- Pad numbering follows the SHARP internal connection diagram: top-left 1, bottom-left 2, bottom-right 3, top-right 4.

This candidate is intentionally the wide-body 2.54 mm-pitch SMT gullwing land pattern, **not** `Package_SO:SOP-4_3.8x4.1mm_P2.54mm`. Before fabrication, compare the actual ECA part body, lead toe span, lead width/thickness and pin-1 mark with the SHARP drawing; if the delivered part differs, keep it blocked and replace the candidate footprint.

Official manufacturer sources:
- SHARP datasheet, package outline and SMT gullwing dimensions: https://global.sharp/products/device/lineup/data/pdf/datasheet/PC817XxNSZ1B_e.pdf
- SHARP/Mouser-hosted datasheet page with recommended land pattern: https://www.mouser.com/datasheet/2/365/SHRP_S_A0005881936_1-2563516.pdf
