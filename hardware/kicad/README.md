# KiCad Workspace

This directory contains the native KiCad workspace for the Toughening controller. Active engineering work is on `hardware/complete-hierarchical-design`, created from the merged `main` baseline. The design is **not released for PCB fabrication**.

## Project files

- `Toughening-Controller.kicad_pro` / `Toughening-Controller.kicad_sch` — new independent hierarchical project and root. The root currently contains POWER_MUX_ADDRESS, three MUX banks, two PLC input pages, PRESSURE_INPUTS, TEMPERATURE, a logical-only ESP32 interface and four logical connector pages.
- `Toughening-Hardware.kicad_pro` / `Toughening-Hardware.kicad_sch` — inherited legacy project and A3 draft for 24 V input, converter interfaces, fusing and four PC817 MUX-address channels. Preserved unchanged as a reference; it is not the new hierarchy.
- `PLC-Inputs.kicad_sch` — native KiCad capture for station-active channels ST01–ST08.
- `PLC-Inputs-09-16.kicad_sch` — native KiCad capture for station-active channels ST09–ST16.
- `Toughening.kicad_sym` and `sym-lib-table` — project-local symbol library and registration.

## Validated baseline

PR #10 (hardware rebuild) has been merged into `main`. On merge commit `bd7b95bbc1626f48ecdda3507fe1572579fa1a60`, the PC software tests, KiCad export/ERC workflow and ESP32 firmware workflow all completed successfully. The firmware workflow built the production firmware, production SPIFFS image and development firmware and uploaded the production artifact.

The KiCad reports on the merged baseline show zero ERC errors on the three current schematic files. The new `Toughening-Controller` root instantiates POWER_MUX_ADDRESS (page 4) and both PLC pages (ST01–ST08 page 2; ST09–ST16 page 3). The POWER_MUX_ADDRESS page is a re-parented copy of the legacy power/address schematic; the legacy file itself remains unchanged. The new root, POWER_MUX_ADDRESS, MUX, PRESSURE_INPUTS, TEMPERATURE and PLC child sheets are being validated through KiCad CLI export/ERC. The three MUX banks use shared address lines and station 01–16 mapping; PRESSURE_INPUTS contains two candidate 12k/10k dividers; TEMPERATURE contains one 4.7kΩ OneWire pull-up. Connector pages use abstract A–H contact IDs only and have no physical footprints; delivered-part pin numbering remains unverified. The ESP32 page intentionally has no physical DevKit footprint or header pin numbers. Root ERC and hierarchical netlist checks are run on the integrated project; warnings, if any, are reviewed against the still-open physical harness/connector release gates. Automated export and these limited checks do not establish complete-system ERC closure, PCB DRC, electrical margin, footprint correctness, bench validation or fabrication readiness.

## Connector architecture — selected, physical mapping pending

- 20 right-angle RJ11 6P4C jacks: 16 pressure stations, 2 DS18B20 probes and 2 spare I²C ports.
- Each station pressure RJ11 uses four logical conductors only: upper pressure analog, lower pressure analog, +5V_SYS and GND_SENSOR.
- Each temperature RJ11 uses +3V3_LOGIC, GND_LOGIC, DS18B20_DATA and one NC/reserved contact. OneWire pull-up is 3.3 V only.
- Each spare I²C RJ11 uses +3V3_LOGIC, GND_LOGIC, I2C_SDA and I2C_SCL.
- Two RJ45 connectors carry PLC_ST01_ACTIVE…PLC_ST08_ACTIVE and PLC_ST09_ACTIVE…PLC_ST16_ACTIVE. They carry industrial PLC signals, **not Ethernet**; label both **PLC 24 V — NOT ETHERNET**.
- PLC_RETURN_0V is a separate isolated field-side common return on KF300-2Pin terminal(s). Keep it isolated from GND_LOGIC and GND_SENSOR.

The selected connector product links and detailed logical interfaces are recorded in `../design/CONNECTORS_SHEET_SPEC.md`. Exact physical contact numbering, mating-face orientation, footprint, solder-tail geometry, current/voltage ratings and cable-color mapping remain unverified. Do not infer pin numbering from generic RJ11/RJ45 conventions.

## Remaining schematic capture

The new project is a partial hierarchical schematic, not a complete design. Functional pages to capture and integrate:
- POWER — 24 V input, protection/fusing, two non-isolated converter modules, rails, explicit ground-reference bond and test points.
- ESP32 — controller, programming/USB interface, GPIO mapping and test points.
- MUX — three 16:1 devices, address interface, enable handling and decoupling.
- PRESSURE_INPUTS — the two 12k/10k ADC divider paths are now captured. The 32 sensor nets feed the MUX bank; protection, optional filtering and physical test pads remain open.
- PLC_INPUTS_A / PLC_INPUTS_B — already integrated as child sheets; validate the root export and cross-sheet connectivity.
- TEMPERATURE — shared DS18B20_DATA bus and one 4.7kΩ pull-up are now captured. Probe RJ11 jacks, ROM-ID mapping and harness validation remain open.
- CONNECTORS — all 20 RJ11 jacks, two RJ45 ports and KF300 return terminal(s), after physical pinout verification.

Do not suppress dangling labels as a substitute for real hierarchical connectivity.

## Electrical and release constraints

- The three CD74HC4067 modules are planned for +5V_SYS; verify exact IC markings and guaranteed VIH before accepting PC817 address-drive HIGH levels.
- Pressure ADC divider values must be calculated for the full sensor and rail range, and the firmware scaling must match the measured transfer ratio.
- Keep GND_SENSOR referenced to ESP32 ADC ground at one intentional, documented point.
- Keep PLC_RETURN_0V isolated through the PC817 barrier.
- Confirm 4.7 kΩ PLC input resistor working-voltage rating and power derating at maximum ambient and 28–30 V field input.
- Define LM2596 current/thermal margins, fuse ratings, reverse-polarity and transient protection, and USB/3.3 V back-feed prevention.
- Run complete integrated ERC, netlist contract checks, PDF/SVG visual review and PCB DRC before any fabrication output is treated as a release candidate.
- Complete the documented bench sequence in `../design/OPEN_ITEMS.md`.

No Gerber or drill output is approved for manufacture until the release gate is closed with evidence.

## Controlled decisions

Before changing connector assignments, power/ground domains, MUX topology or PLC polarity, consult `../design/ARCHITECTURE_DECISIONS.md`. This is the binding decision register; update it and all affected specifications/BOM whenever an approved decision changes.
