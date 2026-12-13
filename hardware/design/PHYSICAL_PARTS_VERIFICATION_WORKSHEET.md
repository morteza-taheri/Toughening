# Physical Parts Verification Worksheet — Toughening Controller PCB

Date: 2026-12-13  
Branch: `hardware/complete-hierarchical-design`  
Status: **open — measurement record template; no unverified footprint is approved by this document.**

## Purpose and release rule

The current placement-only PCB deliberately leaves 30 physical interfaces unplaced. This worksheet defines the evidence needed to replace those holds with real footprints. Complete it from the exact parts that will be soldered to the board, not from a visually similar catalogue image or a generic connector drawing.

For every part, retain:
- manufacturer and exact part number (or supplier SKU plus delivered revision when no manufacturer number exists);
- clear top, bottom and side photographs with a scale;
- dimensioned manufacturer drawing or measured dimensions;
- pin-1/contact-1 orientation and a continuity-derived pin map;
- pad/hole coordinates measured from a stated datum;
- body, locating peg, keep-out and mating-envelope dimensions;
- voltage/current/temperature ratings and source document;
- KiCad footprint name, library source, revision and reviewer;
- 1:1 printed footprint overlay or physical fit-check result.

**Never derive a physical pin number from the logical A–H labels in the schematic.** The A–H identifiers are logical placeholders only. Never release a footprint based only on a seller's headline pitch or product photograph.

## Held-interface inventory

| Group | References / quantity | Required evidence before footprint assignment |
|---|---:|---|
| Pressure RJ11 6P4C | J_ST01…J_ST16 / 16 | Exact right-angle jack body, six-contact solder-tail map, locating pegs, mating-face orientation, 1:1 fit |
| Temperature RJ11 6P4C | J_TEMP_UPPER, J_TEMP_LOWER / 2 | Same exact jack variant as station jacks, verified pin map and orientation |
| Spare I²C RJ11 6P4C | J_I2C_A, J_I2C_B / 2 | Same exact jack variant; confirm contacts remain 3.3 V-only |
| PLC RJ45 8P8C | J_PLC_A, J_PLC_B / 2 | Exact plastic PCB jack, eight tails, locating pegs, pin-1 orientation, solder-tail coordinates |
| PLC return terminal | J_PLC_RETURN / 1 logical | Delivered KF300-2Pin dimensions, actual pitch (supplier evidence has conflicting 5.0/4.4 mm claims), body/keep-out and pin map |
| 24 V input terminal | J1 / 1 | Exact terminal model, pitch, wire range, polarity marking, current/DC rating and footprint |
| Pressure MUX modules | U_MUX_UPPER, U_MUX_LOWER / 2 | Exact module PCB outline, mounting holes, header coordinates, pin labels, IC marking and underside keep-out |
| Status MUX module | U_MUX_STATUS / 1 | Same verification as pressure MUX; confirm pin order and IC variant independently |
| LM2596 modules | U1, U2 / 2 | Exact module revision, board outline, terminal/header coordinates, component height and thermal keep-out |
| ESP32 DevKit V1 | U_ESP32 / 1 | Exact 30-pin board vendor/revision, header pitch/row spacing, pin-1 orientation, USB connector and antenna keep-out |

The counts above total 30 held references. The 20 RJ11 sockets may share one footprint only after proving they are the same exact delivered part and orientation.

## Measurement method

1. Identify the delivered part using packaging, markings and purchase record. Photograph all sides before removing labels.
2. Establish a datum and coordinate convention. For connectors, use the mating-face view and explicitly state whether the view is from the cable side or PCB side. For modules, use the board outline corner and label side.
3. Measure body width/length/height, pin pitch, row spacing, pin diameter/width, locating pegs, mounting holes and maximum mating envelope with calipers. Record instrument resolution.
4. Determine every contact electrically with a continuity meter. Record contact number, physical viewing direction, solder-tail coordinate and intended schematic net. Do not infer pin numbering from a generic RJ11/RJ45 convention.
5. Create the KiCad footprint with copper, mask, paste (if applicable), fabrication outline, courtyard and assembly graphics. Add pin-1 and polarity markings.
6. Run KiCad footprint checks and board DRC. Confirm courtyard and connector mating clearances, not just copper-pad overlap.
7. Print the footprint at 1:1 with no page scaling. Place the physical component on the print and photograph the fit. For modules, verify header alignment and USB/connector access.
8. Record a second-person review of pin mapping and polarity before assigning the footprint in the schematic symbol.

## Required pin-map record

Use this table for each unique connector/module variant. Add rows for every physical contact; do not collapse unused contacts.

| Physical contact | View / orientation | Solder-tail coordinate (mm) | Continuity destination | Intended net / role | Verified by |
|---|---|---:|---|---|---|
| 1 | TBD | TBD | TBD | TBD | TBD |
| 2 | TBD | TBD | TBD | TBD | TBD |
| 3 | TBD | TBD | TBD | TBD | TBD |
| 4 | TBD | TBD | TBD | TBD | TBD |
| 5 | TBD | TBD | TBD | TBD | TBD |
| 6 | TBD | TBD | TBD | TBD | TBD |
| 7+ | Add rows as needed | TBD | TBD | TBD | TBD |

## Mechanical acceptance criteria

- All plated holes/slots match the actual lead dimensions and the fabricator's finished-hole tolerance.
- No connector body, locating peg, USB socket, antenna keep-out, screw head or cable boot collides with adjacent parts or the enclosure.
- Courtyard clearance includes the actual mating and service envelope, not only the component body.
- Board-edge distance and tool access permit insertion/removal of every connector and fuse.
- All polarized interfaces have unmistakable pin-1 / polarity silk on the assembled board.
- The two RJ45 ports carry isolated 24 V PLC signals only and must be marked **PLC 24 V — NOT ETHERNET**.
- RJ11 pressure ports must not be confused with telephone-line interfaces; document their sensor-only assignment.
- The ESP32 antenna is kept clear of copper, metal and wiring according to the exact module guidance.
- The fuse holders remain accessible for safe replacement and are not obstructed by the enclosure.

## Electrical evidence that must accompany mechanical approval

- RJ11 contact current capacity must cover both pressure sensors at a station and worst-case cable/contact heating.
- RJ45 contact voltage/current and insulation ratings must suit the actual PLC wiring and installation environment.
- KF300 terminal pitch and current rating must be confirmed from the delivered part; seller claims alone are insufficient.
- MUX module IC marking must confirm HC versus HCT logic thresholds; verify VCC, enable pin, decoupling and address pin order.
- LM2596 module weakest-component ratings must be identified; seller-advertised module input range is not transient qualification.
- ESP32 DevKit exact header map and USB/3V3 back-feed path must be reviewed before assigning a module footprint.

## Release status

A completed worksheet is necessary but not sufficient. The design still requires electrical calculations, 24 V protection and fuse coordination, analog front-end/firmware scale reconciliation, routed PCB, complete DRC, Gerber/drill inspection and a successful bench prototype. No fabrication output is approved by this worksheet.
