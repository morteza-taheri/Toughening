# PC817 SMD Identification — ECA Item 2101009006

Status: **electrical family is plausible; exact manufacturer part number and PCB land pattern are not verified. Do not freeze the footprint.**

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
- Keep the footprint field empty for `U_STATUS_OPTO` and all other stock PC817 SMD placements until identity is resolved.
- Keep BOM item 9 as “PC817C SMD — stock identity TBD”; do not assign Sharp or another manufacturer as confirmed.
- Do not generate manufacturing Gerbers or release the PCB while this footprint is unresolved.
- Once the exact part is identified, update the BOM MPN, symbol datasheet field, footprint, 3D model (if available), and CI footprint/netlist checks together.

## Sources

- ECA product listing, item 2101009006: https://eshop.eca.ir/تراشه-اپتوکوپلر-و-اپتوکانتر/1703-تراشه-اپتوکوپلر-pc817-پکیج-smd.html
- ECA-linked PDF (not independently retrieved/verified): https://server4.eca.ir/eshop/000/Optocouplers_IC/PC817XxNSZ1B_07Oct16_Sp.pdf
- ECA product photos: linked from the listing; useful for visual inspection only, not mechanical dimensions.
