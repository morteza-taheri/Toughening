# PCB Physical Measurement Capture — Remaining Physical Holds

Date: 2026-12-12  
Purpose: close the remaining physical-footprint blockers so the provisional placement can become a complete PCB. Measurements must be tied to the exact purchased part, not a visually similar connector/module.

## Measurement method

- Use a digital caliper; target repeatability ±0.10 mm for body and pin centres, ±0.05 mm for pitch when possible.
- Take top, bottom and side photographs with a ruler/caliper in frame.
- Mark pin 1, mating-face direction, board-facing direction and the datum used for all X/Y measurements.
- Record the manufacturer and full MPN from the package or PCB silkscreen. If no MPN exists, record the seller item code and mark the identity as generic/unverified.
- Measure hole centres from one fixed datum; do not measure centre-to-centre by eye from perspective photographs.

## A. Former RJ11 family — removed from current physical selection

The user has explicitly confirmed that the RJ11 6P4C component is removed. Do not create an RJ11 footprint, use a generic RJ11 library footprint, or include any RJ11 item in the physical BOM. The existing schematic pages still contain 20 legacy references (`J_ST01…J_ST16`, `J_TEMP_UPPER/LOWER`, `J_I2C_A/B`); these are not evidence that the physical part remains selected. They must be removed or replaced at the schematic/interface level before the hierarchical connector contract can be considered current. The replacement connector/interface type and revised harness pinout have not yet been specified, so do not guess them.



Applies to ST01–ST16, TEMP_UPPER/LOWER and I2C_A/B if the same physical jack is used.

**New seller evidence supplied by the user:** ECA product 2171013037, “سوکت تلفن رایت مادگی 4P4C”, page:
https://eshop.eca.ir/کانکتور-فیش-شبکه-و-تلفن/22501-سوکت-تلفن-رایت-مادگی-4p4c.html

- ECA states overall connector dimensions: **14.5 × 13 × 16.5 mm**.
- This is explicitly a **4P4C** connector, not the project's previously specified **6P4C** connector. Do not silently substitute it. Confirm the selected connector format before footprint assignment.
- The seller page/image does not provide a complete dimensioned PCB tail/peg drawing.

Still required for the exact selected variant:
- Confirm 4P4C versus 6P4C and count every actual PCB solder tail, including separate mechanical locating pins.
- Body width/depth/height orientation relative to mating face and PCB.
- Every solder-tail centre X/Y, tail width/thickness and hole diameter.
- Locating peg count, centre X/Y and peg diameter; identify plated versus non-plated holes.
- Pin-1 orientation viewed from the mating face and PCB underside.
- Mating-face direction and minimum plug insertion clearance beyond the board edge.
- Confirm whether all 20 jacks are the exact same manufacturer/model.

**Hold:** body envelope is now documented, but no PCB footprint until the 4P4C/6P4C design choice and tail/peg coordinates are resolved. A generic RJ11 library footprint is not an acceptable substitute.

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

**New seller evidence supplied by the user:** ECA product 3011007139, page:
https://eshop.eca.ir/سایر-ماژول-های-کاربردی/17679-ماژول-مالتی-پلکسر-16-کاناله-با-تراشه-cd74hc4067.html

- The supplied ECA product image explicitly dimensions the module PCB outline as **40 × 12.5 mm**.
- The page identifies the module as CD74HC4067 / HP4067 and advertises a 2–6 V supply range.
- The image gives the overall board dimensions, but does not dimension the mounting-hole centres/diameters or provide a complete coordinate drawing for every header pad. The product photograph must not be used as a scale-accurate drill drawing.

Still capture/verify:
- PCB thickness and maximum component height, including underside parts.
- Every header pin centre, row spacing, pitch and pin labels.
- Mounting-hole centres/diameters and edge offsets.
- Connector orientation and any underside components.
- Whether local 100 nF bypass and bulk capacitors are fitted on the module.
- Confirm all three purchased modules are the same PCB revision and compare their actual pin layouts.

## G. Two LM2596 converter modules — 2 positions

For each module, record:
- Manufacturer/seller part code and actual PCB revision.
- Board width/length/thickness and maximum component height.
- IN+/IN−/OUT+/OUT− terminal or header centre coordinates and pitch.
- Mounting holes, adjustment potentiometer and inductor keep-out.
- Exact IC marking, inductor marking and capacitor voltage ratings.
- Confirm which module is assigned to 5 V and which to 3.3 V; verify input/output polarity and measured no-load/full-load output before connection to the ESP32.

## H. Three fuse holders — 3 positions

**New seller evidence supplied by the user:** ECA product 2190001265, MF563, page:
https://eshop.eca.ir/جا-فیوزی-/21492-جافیوز-بدون-درب-5x20-مشکی-مدل-mf563.html

- Holder type: PCB-soldered, black, open/no-cover, for 5 × 20 mm glass or ceramic fuses.
- ECA drawing dimensions (read directly from the user-supplied product image):
  - Lead centre spacing: **22 mm**.
  - Lead rectangular cross-section: **1.25 mm wide × 0.4 mm thick**. The drawing labels 1.25 across the narrow front view and 0.4 in the side view.
  - Main body plan dimensions: **25 mm × 9.9 mm**.
  - Body height: **11.8 mm**.
  - The side-view dimension **15.4 mm** is the overall vertical envelope from the body top datum to the lead end; retain it as an envelope dimension, not the PCB body height.
  - Top view also shows a **Ø3 mm** central feature; treat this as the indicated body feature, not a PCB mounting hole.
- Seller item code: **2190001265**; model marking: **MF563**.
- ECA advertises 10 A and 110/220 V AC; these seller ratings are not, by themselves, proof of a suitable **24 V DC** fuse interruption rating or safe DC use.

Footprint engineering interpretation:
- A 22 mm two-pad through-hole footprint can now be created as a **provisional slotted-pad candidate** for rectangular 1.25 × 0.4 mm leads.
- Do not silently convert the lead dimensions into a final drill size: add insertion clearance and manufacturing tolerance, then verify the slot against the actual holder lead and PCB fabricator's plated-slot capability. A nominal slot around 1.5 × 0.6 mm is only a starting CAD candidate, not a manufacturer-approved drill.
- Preserve the 25 × 9.9 mm body courtyard/outline and 15.4 mm total height envelope in the 3D/mechanical clearance review.
- Keep fuse insertion/removal access and 5 × 20 mm fuse length clear.

Remaining verification before footprint release:
- Confirm all three purchased holders match the MF563 drawing/revision and verify the rectangular lead orientation.
- Confirm the PCB manufacturer's minimum plated-slot width, length, corner radius and tolerances.
- Verify body-to-lead offsets from the drawing/physical part before final courtyard placement.
- Select a fuse with appropriate DC voltage and breaking/interrupt rating for the 24 V supply fault current; the holder's advertised AC rating is not a substitute.

**Status:** geometry is sufficiently specified to create and place a provisional custom footprint. Only slot manufacturing tolerance, exact purchased-part revision and electrical fuse coordination remain open; these do not justify holding unrelated PCB design work.

## Release rule

When the remaining mechanical data are available, generate/verify each custom footprint, compare it against a 1:1 printed drawing and the physical part, then import all components into the PCB. Only after the complete connector/module placement is stable should board outline, mounting holes, copper zones, creepage/clearance, routing and DRC be frozen.
