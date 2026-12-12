# PCB Physical Measurement Capture — Remaining 33 Holds

Date: 2026-12-12  
Purpose: close the remaining physical-footprint blockers so the provisional placement can become a complete PCB. Measurements must be tied to the exact purchased part, not a visually similar connector/module.

## Measurement method

- Use a digital caliper; target repeatability ±0.10 mm for body and pin centres, ±0.05 mm for pitch when possible.
- Take top, bottom and side photographs with a ruler/caliper in frame.
- Mark pin 1, mating-face direction, board-facing direction and the datum used for all X/Y measurements.
- Record the manufacturer and full MPN from the package or PCB silkscreen. If no MPN exists, record the seller item code and mark the identity as generic/unverified.
- Measure hole centres from one fixed datum; do not measure centre-to-centre by eye from perspective photographs.

## A. RJ11 6P4C right-angle PCB jacks — 20 positions

Applies to ST01–ST16, TEMP_UPPER/LOWER and I2C_A/B if the same physical jack is used.

- Body width, depth and height.
- Confirm the 6-position / 4-populated-contact arrangement and count every actual PCB solder tail, including any separate mechanical locating pins.
- Every solder-tail centre X/Y, tail width/thickness and hole diameter.
- Locating peg count, centre X/Y and peg diameter; identify plated versus non-plated holes.
- Pin-1 orientation viewed from the mating face and viewed from the PCB underside.
- Mating-face direction and minimum plug insertion clearance beyond the board edge.
- Confirm whether all 20 jacks are the exact same manufacturer/model.

**Hold:** no footprint until the tail and peg coordinates are known. A generic RJ11 library footprint is not an acceptable substitute.

## B. RJ45 plastic jacks — 2 positions

ECA item 2171013002 seller page provides a body envelope of 15 × 12.8 × 17.7 mm and 2.54 mm pin pitch, but not a complete dimensioned tail/peg drawing.

Still capture:
- Which listed body dimension is width, depth and height relative to the PCB and mating face.
- All eight solder-tail centre coordinates and tail diameter.
- Locating peg coordinates/diameters and whether the pegs are plated.
- Pin-1/contact numbering and mating-face orientation.
- Actual part marking/manufacturer MPN.

## C. KF300 2-pin PLC return terminal — 1 position

- Verify 4.4 mm versus 5.0 mm pitch on the delivered part.
- Manufacturer/model marking, screw size, body width/depth/height.
- Pin centre coordinates, pin width/thickness and drill diameter.
- Board-facing orientation and wire-entry direction.

A KEFA KF300-5.0 family datasheet exists, but it does not identify the delivered ECA item by itself.

## D. 24 V input terminal — 1 position

- Exact terminal block manufacturer/MPN and pitch.
- Pin centres, hole diameter, body outline and wire-entry direction.
- Rated current and wire range from the exact datasheet.
- Confirm polarity marking and whether the terminal is horizontal or vertical entry.

## E. ESP32 DevKit V1 30-pin board — 1 position

- Exact board revision/manufacturer; top and bottom photographs.
- PCB width, length and thickness.
- Two 15-pin header row centre spacing; 2.54 mm pitch confirmation; first/last pin centre coordinates.
- USB connector outline, height and edge offset.
- Antenna end and required keep-out region.
- Mounting-hole centres/diameters, if present.
- Confirm which 5 V / 3V3 / GND pins are actually available and how the DevKit is powered. Do not assume the onboard regulator or USB path is safe for the external 3V3 rail.

## F. Three CD74HC4067 MUX modules — 3 positions

For each module, record:
- Module PCB width/length/thickness and component height.
- Every header pin centre, row spacing, pitch and pin labels.
- Mounting-hole centres/diameters.
- Connector orientation and any underside components.
- Whether local 100 nF bypass and bulk capacitors are fitted on the module.

Confirm whether all three modules are identical revisions.

## G. Two LM2596 converter modules — 2 positions

For each module, record:
- Manufacturer/seller part code and actual PCB revision.
- Board width/length/thickness and maximum component height.
- IN+/IN−/OUT+/OUT− terminal or header centre coordinates and pitch.
- Mounting holes, adjustment potentiometer and inductor keep-out.
- Exact IC marking, inductor marking and capacitor voltage ratings.
- Confirm which module is assigned to 5 V and which to 3.3 V; verify input/output polarity and measured no-load/full-load output before connection to the ESP32.

## H. Three fuse holders — 3 positions

- Exact holder manufacturer/MPN and supported fuse size.
- Footprint drawing, pin count, pin centres, pin diameter and drill size.
- Fuse insertion/removal clearance and maximum height.
- Fuse voltage/current rating and interrupt rating for the 24 V DC supply.

## Release rule

When these measurements are available, generate/verify each custom footprint, compare it against a 1:1 printed drawing and the physical part, then import all 108 components into the PCB. Only after the complete connector/module placement is stable should board outline, mounting holes, copper zones, creepage/clearance, routing and DRC be frozen.
