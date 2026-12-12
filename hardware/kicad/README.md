# KiCad Workspace

This directory contains the native KiCad workspace for the Toughening controller. The branch `hardware/kicad-rebuild` is an engineering rebuild in progress. It is **not released for PCB fabrication**. Keep all work on this branch; do not merge PR #10 or alter `main` as part of this task.

## Project files

- `Toughening-Hardware.kicad_pro` — project settings.
- `Toughening-Hardware.kicad_sch` — inherited legacy A3 draft for 24 V input, two LM2596 module interfaces, branch fuses and four PC817 MUX-address channels. It is not yet the hierarchical root for the complete new design.
- `PLC-Inputs.kicad_sch` — native KiCad capture for station-active channels ST01–ST08.
- `PLC-Inputs-09-16.kicad_sch` — native KiCad capture for station-active channels ST09–ST16.
- `Toughening.kicad_sym` and `sym-lib-table` — project-local symbol library and registration.

## Current validated capture

The two PLC pages contain the 16 repeated field-input circuits. The GitHub Actions workflow exports netlists, ERC reports, PDFs and SVGs for all schematic files and runs a netlist contract validator across both PLC pages.

The latest observed KiCad workflow on this branch (commit `d9210fee86b46b956f1b5b2ca835f57282851283`, run `48940519620`) completed successfully. Its job steps confirm:
- canonical 16-station channel-map validation;
- separated RJ11 pressure / RJ45 PLC / KF300 return contract validation;
- resistor/optocoupler connectivity diagnostics;
- KiCad netlist, ERC, PDF and SVG export for all three current schematic files;
- upload of the generated reports.

The archived reports show **0 ERC errors** on all three files. The two standalone PLC sheets each retain expected dangling-global-label warnings (18 on ST01–ST08 and 16 on ST09–ST16), because their PLC and MUX destination labels are not yet integrated into the full hierarchy. The legacy root draft reports 0 ERC warnings, but it is not the new complete design. The connectivity report independently confirms all four approved PC817 MUX-address emitter-follower stages and their 10 kΩ pull-down nets.

This is successful automated capture/export and limited connectivity validation, not a complete-system ERC closure. It does **not** establish fabrication readiness, exact connector pin numbering, validated footprints, electrical margin, PCB DRC, or physical bench validation. Consult `README-ERC.md` and `../design/OPEN_ITEMS.md` for remaining limits.

## Connector architecture — selected, physical mapping pending

- 20 right-angle RJ11 6P4C jacks: 16 pressure stations, 2 DS18B20 probes and 2 spare I²C ports.
- Each station pressure RJ11 uses four logical conductors only: upper pressure analog, lower pressure analog, +5V_SYS and GND_SENSOR.
- Each temperature RJ11 uses +3V3_LOGIC, GND_LOGIC, DS18B20_DATA and one NC/reserved contact. OneWire pull-up is 3.3 V only.
- Each spare I²C RJ11 uses +3V3_LOGIC, GND_LOGIC, I2C_SDA and I2C_SCL. These two jacks replace separate I²C terminal connectors; do not retain duplicate terminal blocks.
- Two RJ45 connectors carry PLC_ST01_ACTIVE…PLC_ST08_ACTIVE and PLC_ST09_ACTIVE…PLC_ST16_ACTIVE. They carry industrial PLC signals, **not Ethernet**; label both **PLC 24 V — NOT ETHERNET**.
- PLC_RETURN_0V is a separate isolated field-side common return on KF300-2Pin terminal(s). Keep it isolated from GND_LOGIC and GND_SENSOR.

The selected connector product links and detailed logical interfaces are recorded in `../design/CONNECTORS_SHEET_SPEC.md`. Exact physical contact numbering, mating-face orientation, footprint, solder-tail geometry, current/voltage ratings and cable-color mapping remain unverified. Do not infer pin numbering from generic RJ11/RJ45 conventions or release footprints until the delivered parts are inspected and continuity-tested.

## Remaining schematic capture

The current files are not yet a complete hierarchical design. The following functional sheets still need to be captured and integrated with a new root:
- POWER — input protection, LM2596 modules, fuse branches, power injection and ground reference strategy;
- ESP32 — controller, programming/USB interface, GPIO mapping and test points;
- MUX — three 16:1 banks (upper pressure, lower pressure and station status), address interface and settling;
- PRESSURE_INPUTS — 32 protected analog inputs and fixed divider networks;
- TEMPERATURE — two DS18B20 probes, shared OneWire bus and ROM mapping;
- CONNECTORS — all 20 RJ11 jacks, two RJ45 ports and KF300 return terminal(s), once exact pin numbering and footprints are verified.

The PLC input circuits are captured as two standalone sheets at present; they still need integration into the hierarchical root with actual connector symbols and destination sheets. Their standalone ERC may report expected dangling global interfaces until integrated. Do not suppress these warnings as a substitute for correct inter-sheet connectivity.

## Electrical and release constraints

- The three CD74HC4067 modules are planned for +5V_SYS; verify exact IC markings and guaranteed VIH before accepting PC817 address-drive HIGH levels.
- The 32 pressure channels need fixed divider values selected from worst-case sensor output and rail tolerance. Match firmware scaling to measured divider ratio; the current nominal 5.0/3.3 factor is not proof of a safe divider.
- Keep the pressure-sensor return GND_SENSOR referenced to ESP32 ADC ground at one intentional, documented point.
- Keep PLC_RETURN_0V isolated through the PC817 barrier; do not bond it to GND_LOGIC or GND_SENSOR.
- Confirm 4.7 kΩ PLC input resistor working-voltage rating and power derating at maximum ambient and 28–30 V field input.
- Define LM2596 current/thermal margins, fuse ratings, reverse-polarity and transient protection, and USB/3.3 V back-feed prevention.
- Run complete integrated ERC, netlist contract checks, PDF/SVG visual review and PCB DRC before any fabrication output is treated as a release candidate.
- Complete the documented bench sequence in `../design/OPEN_ITEMS.md`.

No Gerber or drill output is approved for manufacture until the release gate is closed with evidence.


## Controlled decisions

Before changing connector assignments, power/ground domains, MUX topology or PLC polarity, consult `../design/ARCHITECTURE_DECISIONS.md`. This is the binding decision register; update it and all affected specifications/BOM whenever an approved decision changes.
