# KiCad Rebuild — Capture Baseline

Status: **hierarchical completion branch initialized from merged main; capture in progress; not for fabrication**.

This document is the controlled baseline for replacing the fragile single-sheet draft with a hierarchical KiCad design. The previous schematic is retained in Git history and remains available on `hardware/kicad-design` / PR #9. Do not delete or overwrite that branch.

## Sheet hierarchy

The completed root schematic is planned to contain these child sheets:

1. `POWER` — 24 V input, protection/fusing, two non-isolated converter modules, a shared +5 V system rail and external +3.3 V rail, explicit logic/sensor return strategy. Capture details: `hardware/design/POWER_SHEET_SPEC.md`.
2. `ESP32` — ESP32 DevKit V1 30-pin module and verified pin mapping. Capture details: `hardware/design/ESP32_SHEET_SPEC.md`.
3. `MUX` — three 16:1 muxes: two analog devices for upper/lower pressure banks and one digital device for station-active status; shared S0..S3 address, defined enable handling and decoupling.
4. `PRESSURE_INPUTS` — 32 sensor connectors/signals, two pressure MUX banks, ADC outputs and the selected conditioning/protection topology (still TBD; common-output versus per-channel networks must be decided by calculation and bench evidence).
5. `PLC_INPUTS` — sixteen isolated station-active inputs feeding the status MUX; the U3 COM output must pass through the dedicated HCT14/NPN/PC817 #21 interface before GPIO27. **Captured as two standalone native sheets** (`PLC-Inputs.kicad_sch` for ST01–ST08 and `PLC-Inputs-09-16.kicad_sch` for ST09–ST16); not yet integrated into the hierarchical root.
6. `TEMPERATURE` — two shared DS18B20 probes on the OneWire interface. Capture details: `hardware/design/TEMPERATURE_SHEET_SPEC.md`.
7. `CONNECTORS` — 20 RJ11 6P4C jacks (16 pressure, 2 temperature, 2 I²C), two RJ45 PLC-signal jacks, and separate KF300 PLC-return terminal(s).

## Frozen design facts

- 16 stations; each station has upper and lower pressure channels (32 total).
- Each station pressure harness uses a four-contact RJ11 6P4C connection: upper pressure analog, lower pressure analog, +5 V sensor supply, and GND_SENSOR. PLC station-active signals are routed separately through two RJ45 connectors (eight inputs each); the common isolated PLC return is routed through KF300 screw terminal(s). The pressure RJ11 cable has four used conductors only; PLC active signals and their common return are routed separately through RJ45 and KF300 interfaces.
- Pressure sensor: 5 V supply, nominal 0.5–4.5 V output for 0–4 bar. The ESP32 ADC must never be exposed to 5 V; divider/clamp implementation and tolerances remain an engineering calculation/review item.
- Two shared DS18B20 temperature sensors, upper and lower.
- ESP32 DevKit V1 30-pin; internal ADC inputs GPIO34/GPIO35 receive the two mux outputs. Address GPIOs GPIO16..GPIO19; station status GPIO27; OneWire GPIO25 (verify against the actual DevKit variant before release).
- Three 16-channel mux devices/modules are required by the current firmware scan: two analog muxes for upper/lower pressure and one digital mux for station-active status. Exact IC/module marking and supply/logic thresholds must be verified. Current design target is CD74HC4067-class modules at +5 V, not a fabrication approval.
- PLC field side remains isolated: PLC +24 V -> 4.7 kΩ series resistor (1206, >=0.25 W) -> red indicator LED -> PC817C pin 1; PC817C pin 2 -> PLC_RETURN_0V. Logic side: pin 4 collector -> corresponding MUX-S channel; pin 3 emitter -> GND_LOGIC. The MUX-S common pull-up is 4.7 kΩ to +3V3_LOGIC; U3 COM must then pass through SN74HCT14 + NPN driver + output PC817 #21 before GPIO27. GPIO27 has its own 4.7 kΩ pull-up on the ESP32 side. Active station reads LOW. No direct U3 COM-to-GPIO27 connection.
- Four MUX address optocoupler stages remain separate from the 16 PLC status channels. **User-approved topology is fixed:** PC817 pin 4 collector to +5V_SYS; pin 3 emitter to MUX S0…S3; 10 kΩ pull-down from each emitter/address node to GND_LOGIC. LED side: +3V3_LOGIC through 300 Ω to pin 1 anode; pin 2 cathode to ESP32 GPIO. GPIO LOW illuminates the LED and produces address HIGH; GPIO HIGH turns it off and the 10 kΩ pull-down produces LOW. Expected LED current is ~7 mA nominal (previous minimum calculation ~5.3 mA); target address HIGH ≥3.5 V. Do not reopen or replace this agreed topology without the user's direction. Bench validation must confirm ≥3.5 V and the exact selected MUX IC's guaranteed VIH at maximum +5V_SYS, with margin.
- LM2596 modules are non-isolated. Their 0 V references share the logic reference. `+5V_SYS` is the common 5 V rail for both pressure sensors and all three mux modules unless a later load/noise study justifies separation. `GND_SENSOR` bonds to `GND_LOGIC` at one explicit ADC-reference point. `PLC_RETURN_0V` must not be bonded to either.
- External 3.3 V regulator is required; do not depend on the DevKit onboard 3.3 V regulator for the system load.

## Firmware-to-hardware consistency finding

The acquisition implementation reads GPIO34, GPIO35 and GPIO27 for upper pressure, lower pressure and station status respectively. This implies three separate mux common outputs. The preferred pressure ADC conditioning candidate is a 0.4545 divider ratio (12.0 kΩ / 10.0 kΩ) on each MUX common output. It is not yet released; the firmware's current 5.0/3.3 reconstruction factor is incompatible with this candidate and must be reconciled only after the hardware ratio is verified. See `hardware/design/MUX_SHEET_SPEC.md`, `hardware/design/PRESSURE_INPUTS_SHEET_SPEC.md`, and `hardware/design/ESP32_SHEET_SPEC.md`.

The two DS18B20 ROM arrays in firmware are still zero placeholders. The OneWire bus and upper/lower identity must be commissioned using the actual probes; see `hardware/design/TEMPERATURE_SHEET_SPEC.md`.

## Explicitly unresolved — keep as TBD

- Exact ESP32 DevKit V1 board/vendor revision and connector footprint.
- Exact analog mux IC/module marking, enable-pin treatment and decoupling.
- Pressure divider candidate: two common-output networks, each 12.0 kΩ / 10.0 kΩ, 1% (ratio 0.4545), pending electrical review and bench validation; protection values and BAT54S pinout/clamp topology remain TBD.
- Sensor analog return bonding point and cable shield/chassis strategy.
- RJ11 6P4C, RJ45 and KF300 pin numbering/orientation and cable-view convention (electrical roles are confirmed; physical pin numbers still require exact connector drawings and harness continuity checks).
- Fuse ratings, converter current/thermal margins, transient protection.
- Exact PC817C SMD package/footprint and isolation/creepage requirements.
- All connector footprints and mechanical dimensions.

Do not infer values for these from a generic module photograph or assign arbitrary footprints. Use `TBD` until part identity or calculation evidence is available.

## Capture and verification gates

1. Build the root and child sheets using KiCad-native hierarchy and library symbols.
2. Export netlist and assert critical pin-to-net paths with automated checks.
3. Run full ERC; document every intentional exception, with no blanket suppression.
4. Export PDF/SVG and visually inspect page hierarchy and labels.
5. Add PCB only after schematic topology, connector pinout, exact footprints and electrical calculations are reviewed.
6. No Gerber/fabrication release until the bench-validation and release checklist in `hardware/design/OPEN_ITEMS.md` is closed.

## Current PLC capture evidence

The two PLC pages are native KiCad sheets. The latest observed KiCad CI on commit `b5b337b60405c86975a83cc88b6a52a64f1d4045` passed canonical station mapping, the separated RJ11/RJ45/KF300 connector contract, resistor/optocoupler pin-to-net diagnostics, and the workflow that exports netlists, ERC reports, PDF and SVG for each schematic. This is not evidence of physical bench validation, completed root integration, complete-system ERC closure, PCB DRC or fabrication readiness. Detailed status is in `hardware/design/OPEN_ITEMS.md` and `hardware/design/PLC_INPUTS_SHEET_SPEC.md`.

## Hierarchical interface matrix

`hardware/design/HIERARCHY_INTERFACE_MATRIX.md` defines sheet ownership, cross-sheet nets, GPIO destinations, connector separation and integration acceptance criteria. Use it as the root-sheet implementation contract.

## Architecture decision register

`hardware/design/ARCHITECTURE_DECISIONS.md` is the authoritative decision log for selected connector families and quantities, pressure/temperature/I²C harness separation, PLC isolation and signal polarity, power/ground domains, MUX architecture, superseded choices and unresolved physical verification. Update it whenever a decision changes.

## Legacy schematic

The former `Toughening-Hardware.kicad_sch` is a known-incomplete single-sheet draft. It is preserved on the source branch and in Git history. The legacy draft remains preserved. The rebuild branch will supersede it only after the new root and hierarchy are internally consistent, integrated ERC/netlist checks pass, and the exported design is reviewed.

## Confirmed separated station / PLC interfaces

The selected station pressure connector is RJ11 6P4C, not 6P6C. Its four contacts carry only:

1. `PRESSURE_UPPER` — upper nozzle pressure analog output.
2. `PRESSURE_LOWER` — lower nozzle pressure analog output.
3. `+5V_SYS` — pressure-sensor supply.
4. `GND_SENSOR` — pressure-sensor return.

The 16 PLC station-active signals are separate from the pressure harness: ST01–ST08 use the first RJ45 connector and ST09–ST16 use the second RJ45 connector. The shared isolated field return `PLC_RETURN_0V` is brought to KF300-2Pin screw terminal(s), with exact terminal quantity pending the field-wiring plan.

`PLC_RETURN_0V` remains isolated from `GND_SENSOR` and `GND_LOGIC`; it connects only to the field side of the PC817 input circuits. Do not join these nets on the motherboard, through cable shields, or through connector contacts.

Two additional RJ11 6P4C jacks serve the upper/lower DS18B20 probes (3V3, GND, OneWire, NC), and two further RJ11 6P4C jacks replace the previously planned I²C terminal connectors (3V3, GND, SDA, SCL). The total RJ11 6P4C count is 20; no separate I²C terminal connectors remain in the selected inventory.

Physical contact numbering, connector orientation, mating-face/PCB-side view and cable continuity must be documented from the actual delivered parts before assigning pin numbers or footprints in the schematic.


## Status output optocoupler — captured draft, release gate open

The hierarchy now contains `STATUS_OUTPUT.kicad_sch`: U3 COM → SN74HCT14 → MMBT3904LT1G → PC817C #21 → GPIO27. The root netlist contract checks the distinct nets `STATUS_MUX_COM` and `STATION_STATUS_GPIO`, every required component pin, two separate 4.7 kΩ pull-ups and the unused HCT14 gate handling. The PLC sheet's obsolete shared pull-up was removed. This capture is not a fabrication release; verify exact delivered parts, footprints, layout, power/thermal margins and bench behavior first.
