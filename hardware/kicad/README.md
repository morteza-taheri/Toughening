# KiCad Workspace

This directory contains the native KiCad workspace for the Toughening controller. Active engineering work is on `hardware/complete-hierarchical-design`, created from the merged `main` baseline. The design is **not released for PCB fabrication**.

## Project files

- `Toughening-Controller.kicad_pro` / `Toughening-Controller.kicad_sch` — new independent hierarchical project and root. The root contains POWER_MUX_ADDRESS, three MUX banks, two PLC input pages, PRESSURE_INPUTS, TEMPERATURE, the logical ESP32 interface, four logical connector pages and STATUS_OUTPUT.
- `Toughening-Hardware.kicad_pro` / `Toughening-Hardware.kicad_sch` — inherited legacy project and A3 draft for 24 V input, converter interfaces, fusing and four PC817 MUX-address channels. Preserved unchanged as a reference; it is not the new hierarchy.
- `PLC-Inputs.kicad_sch` — native KiCad capture for station-active channels ST01–ST08.
- `PLC-Inputs-09-16.kicad_sch` — native KiCad capture for station-active channels ST09–ST16.
- `Toughening.kicad_sym` and `sym-lib-table` — project-local symbol library and registration.

## Validated baseline

PR #10 (hardware rebuild) has been merged into `main`. On merge commit `bd7b95bbc1626f48ecdda3507fe1572579fa1a60`, the PC software tests, KiCad export/ERC workflow and ESP32 firmware workflow all completed successfully. The firmware workflow built the production firmware, production SPIFFS image and development firmware and uploaded the production artifact.

The integrated KiCad CI run (run #358, commit `4cfb238ccef58565d9f74b9b0ec85c943b13a470`) exported the 12-page `Toughening-Controller` hierarchy, and the root ERC report recorded **0 errors and 0 warnings**. The hierarchical netlist validator checks the 48 MUX inputs, shared address/enable lines, two pressure divider paths, OneWire pull-up, ESP32 logical GPIO map, the single `R_GND_SENSOR_BOND` link and every logical connector contact. The POWER_MUX_ADDRESS page is a re-parented copy of the legacy power/address schematic; the legacy file itself remains preserved as a reference.

The MUX page contains three shared-address 16:1 devices; PRESSURE_INPUTS contains two candidate 12k/10k dividers; TEMPERATURE contains one 4.7kΩ OneWire pull-up; ESP32 is a logical-only signal block; and four connector pages map all pressure, PLC, temperature, I²C and field-return interfaces. Connector contacts A–H are abstract schematic IDs, not physical pin numbers. No connector or ESP32 physical footprint has been assigned. ERC/netlist success proves schematic connectivity only; it does not establish PCB DRC, electrical margin, correct physical pin mapping, component ratings, bench validation or fabrication readiness.

## Connector architecture — selected, physical mapping pending

- 20 right-angle RJ11 6P4C jacks: 16 pressure stations, 2 DS18B20 probes and 2 spare I²C ports.
- Each station pressure RJ11 uses four logical conductors only: upper pressure analog, lower pressure analog, +5V_SYS and GND_SENSOR.
- Each temperature RJ11 uses +3V3_LOGIC, GND_LOGIC, DS18B20_DATA and one NC/reserved contact. OneWire pull-up is 3.3 V only.
- Each spare I²C RJ11 uses +3V3_LOGIC, GND_LOGIC, I2C_SDA and I2C_SCL.
- Two RJ45 connectors carry PLC_ST01_ACTIVE…PLC_ST08_ACTIVE and PLC_ST09_ACTIVE…PLC_ST16_ACTIVE. They carry industrial PLC signals, **not Ethernet**; label both **PLC 24 V — NOT ETHERNET**.
- PLC_RETURN_0V is a separate isolated field-side common return on KF300-2Pin terminal(s). Keep it isolated from GND_LOGIC and GND_SENSOR.

The selected connector product links and detailed logical interfaces are recorded in `../design/CONNECTORS_SHEET_SPEC.md`. Exact physical contact numbering, mating-face orientation, footprint, solder-tail geometry, current/voltage ratings and cable-color mapping remain unverified. Do not infer pin numbering from generic RJ11/RJ45 conventions.

## Remaining engineering and release work

The logical hierarchical schematic, including the optocoupled station-status output, is captured and passes the root netlist contract on the validated CI baseline. The remaining work is physical/electrical validation before PCB release:

- Confirm exact CD74HC4067/HC-vs-HCT module markings, VCC range and decoupling; test address levels at both rail extremes. For HC, VIH(min)=0.7×VCC: with 0.4 V margin the target is ≥3.55 V at 4.5 V and ≥4.075 V at 5.25 V. Measure all 16 patterns at every MUX.
- Confirm pressure sensor full-scale/fault output and MUX limits; bench-measure the 12k/10k divider ratio, ESP32 ADC transfer, settling, crosstalk and Wi-Fi scan stability.
- Select a verified protection/clamp topology and confirm whether any optional ADC filter capacitor is required; BAT54S/BAT54C pinouts must not be interchanged.
- Confirm LM2596 continuous current/thermal margin, fuse values, reverse-polarity/transient protection and external 3.3 V / USB back-feed procedure.
- Verify the single 0 Ω `R_GND_SENSOR_BOND` is the only GND_SENSOR-to-GND_LOGIC bond; keep PLC_RETURN_0V isolated.
- Inspect the delivered RJ11/RJ45/KF300 parts and probe harnesses; map physical pin numbers, mating-face orientation, solder-tail geometry and footprints. Abstract A–H identifiers are not physical numbering.
- Confirm the exact ESP32 DevKit V1 board revision, 30-pin header mapping, footprint and USB power path.
- Add local decoupling and test pads based on the selected physical MUX/module and layout.
- Run PCB DRC, full bench tests and review Gerbers/drill files before any fabrication release.

Do not suppress ERC warnings or infer connector pin numbering as a substitute for real physical verification.

## Next physical validation documents
- `hardware/design/POWER_BUDGET_AND_REGULATOR_QUALIFICATION.md` — formula-based rail load budget, exact-module qualification, thermal/ripple/USB back-feed tests and fuse-release gates.
- `hardware/design/24V_INPUT_PROTECTION_REQUIREMENTS.md` — raw 24 V input, post-fuse naming, reverse-polarity options, TVS selection constraints and fuse coordination.



- `hardware/design/PHYSICAL_FOOTPRINT_MEASUREMENT_CHECKLIST.md` — exact dimensions, pin mapping and orientation to capture from the delivered RJ11/RJ45/KF300/ESP32 parts before assigning footprints.
- `hardware/design/BRINGUP_AND_BENCH_TEST_PLAN.md` — staged power, MUX address, pressure ADC, PLC optocoupler, OneWire and system acceptance tests.

## Electrical and release constraints

- The three CD74HC4067 modules are planned for +5V_SYS; verify exact IC markings and guaranteed VIH before accepting PC817 address-drive HIGH levels.
- Pressure ADC divider values must be calculated for the full sensor and rail range, and the firmware scaling must match the measured transfer ratio.
- Keep GND_SENSOR referenced to ESP32 ADC ground at one intentional, documented point.
- Keep PLC_RETURN_0V isolated through the PC817 barrier.
- Confirm 4.7 kΩ PLC input resistor working-voltage rating and power derating at maximum ambient and 28–30 V field input; illustrative 30 V/−5% case is ~0.168 W per resistor, not 0.094 W.
- Define LM2596 current/thermal margins, fuse ratings, reverse-polarity and transient protection, and USB/3.3 V back-feed prevention.
- Run complete integrated ERC, netlist contract checks, PDF/SVG visual review and PCB DRC before any fabrication output is treated as a release candidate.
- Complete the documented bench sequence in `../design/OPEN_ITEMS.md`.

No Gerber or drill output is approved for manufacture until the release gate is closed with evidence.

## Controlled decisions

Before changing connector assignments, power/ground domains, MUX topology or PLC polarity, consult `../design/ARCHITECTURE_DECISIONS.md`. This is the binding decision register; update it and all affected specifications/BOM whenever an approved decision changes.


## Status-output stage — captured draft, fabrication gate remains open

The `STATUS_OUTPUT.kicad_sch` page is now integrated into the root hierarchy. The captured design implements the confirmed requirement:

`U3 COM → SN74HCT14 → NPN driver → PC817 #21 LED → PC817 #21 transistor → GPIO27`.

The MUX-side `STATUS_MUX_COM` and ESP32-side `STATION_STATUS_GPIO` must be separate nets with separate 4.7 kΩ pull-ups. See `../design/STATUS_OUTPUT_INTERFACE.md`. Root-netlist validation checks the distinct status nets and the complete HCT14/NPN/PC817 #21 pin path. CI success does not replace package/footprint verification, visual review, bench validation or PCB DRC. This interface is not released for fabrication.


## Latest hierarchical CI verification — 2026-12-12

The latest completed KiCad workflow is run `48988328216`, validating commit `3f7ee4316f1dbc8510758102e10692439b53d900` on `hardware/complete-hierarchical-design`. All 12 workflow steps completed successfully, including the KiCad 9 TestPoint comparison, canonical station-map validation, connector contract validation, pressure-divider/sensor interface checks, resistor/opto net diagnostics, schematic exports and report upload. Both root projects (`Toughening-Controller` and `Toughening-Hardware`) passed the configured ERC/netlist validation. The `kicad-reports` artifact (54 report/export files, approximately 3.54 MB) is available until 2026-12-26. The subsequent commit `6edb9ef8a494182c66a28f19539e214ab6b72c36` only updates documentation.

This is not PCB completion: the branch now contains a placement-only `.kicad_pcb` file, but physical connector/module footprints, pin numbering, board outline, routing, component ratings, electrical margins and bench tests remain open; no Gerbers or fabrication package are approved.


## PCB layout phase — started 2026-12-12

The next physical-design contract is documented in `../design/PCB_LAYOUT_ARCHITECTURE_AND_FOOTPRINT_GATE.md`. It defines the placement zones, ground-domain strategy, candidate stack-up, net classes, connector-edge strategy, footprint evidence register and placement/routing sequence.

**Important repository status:** `Toughening-Controller.kicad_pcb` is now committed as a placement-only prototype containing 75 candidate footprints. It has no Edge.Cuts outline, mounting holes, connector/module footprints for the 33 held parts, copper zones, routed tracks, Gerber or drill package. The current CI checks schematic ERC and validates the partial board's net/pad mappings; it does not yet run full PCB DRC. Do not interpret this prototype as a fabrication-ready board.

The complete connector/module placement and final board outline are gated on measuring the exact delivered RJ11/RJ45/KF300 connectors, ESP32 DevKit, MUX modules, LM2596 modules and fuse holders. The PC817C positions use a provisional Sharp SMT-gullwing land pattern; exact stock fit remains to be confirmed. The KF300 pitch discrepancy must be resolved on the physical part. Do not create generic footprints from product titles or assume RJ contact numbering.

PCB layout is now an active engineering phase; fabrication remains HOLD until physical footprints, electrical power/protection calculations, isolation/clearance, board DRC, prototype bench tests and manufacturing outputs have all been reviewed.


## Provisional PCB placement artifact

The KiCad CI workflow now builds a native placement-only PCB from the authoritative `Toughening-Controller` hierarchical netlist using `.github/scripts/generate_provisional_pcb_placement.py`. The generator loads standard KiCad footprints plus the project-specific `Toughening.pretty` library, binds netlist pins to physical footprint pads, places candidate passive/indicator/status/PC817 components in functional groups, and writes a placement report. CI also asks KiCad CLI to export an SVG of the placement board, proving that the generated board file can be parsed and rendered by KiCad.

Download the latest `kicad-reports` artifact from the branch's [KiCad Actions runs](https://github.com/morteza-taheri/Toughening/actions/workflows/kicad.yml). The generated board is named `provisional-placement/Toughening-Controller-PLACEMENT-ONLY.kicad_pcb` in the CI artifact; the placement report and SVG are in the same directory. A copy of the validated board is also committed as `hardware/kicad/Toughening-Controller.kicad_pcb` on the hardware branch.

**This is not the final controller PCB.** It intentionally has no Edge.Cuts outline, board dimensions, mounting holes, connector/module footprints, copper zones, routed tracks or fabrication outputs. Any component with unresolved physical identity/land pattern is explicitly held out. Do not manufacture this placement artifact. The next release gate is exact connector and module qualification followed by board outline, placement refinement, copper/routing, PCB DRC and 1:1 physical fit review.


### Project-specific footprint library

The project footprint library is registered in `fp-lib-table` and stored at `hardware/kicad/footprints/Toughening.pretty`. It currently contains the provisional Sharp PC817 SMT gullwing reference land pattern `PC817_Sharp_SMT_Gullwing_8.2x2.54`, based on the SHARP PC817XxNSZ1B datasheet's recommended 8.2 mm × 2.54 mm pad arrangement. The exact ECA stock MPN and sample geometry remain a manufacturing hold; the custom footprint is a placement candidate only.


Latest successful full placement generation and repository board commit (workflow run `49010840638`, board commit `ea539476`) reports 108 netlist components, 75 placed footprints and 33 explicit physical holds. It found zero missing library footprints, zero netlist pin-to-pad mismatches, zero custom PC817 geometry errors, zero cross-footprint pad overlaps and 1.050 mm minimum pad-to-pad gap in the placed subset. The 21 PC817 placements use the project-specific Sharp SMT-gullwing candidate; exact stock-part verification is still a release gate.


The workflow commits the validated placement-only board to `hardware/kicad/Toughening-Controller.kicad_pcb` on the active hardware branch after successful KiCad checks. The file is intentionally a partial placement prototype; do not treat it as a routed or fabrication-ready PCB.
