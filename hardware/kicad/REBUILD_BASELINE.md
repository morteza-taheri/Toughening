# KiCad Rebuild — Capture Baseline

Status: **rebuild branch initialized; capture in progress; not for fabrication**.

This document is the controlled baseline for replacing the fragile single-sheet draft with a hierarchical KiCad design. The previous schematic is retained in Git history and remains available on `hardware/kicad-design` / PR #9. Do not delete or overwrite that branch.

## Sheet hierarchy

The rebuilt root schematic will contain these child sheets:

1. `POWER` — 24 V input, protection/fusing, two non-isolated converter modules, +5 V and +3.3 V rails, explicit logic/sensor return strategy.
2. `ESP32` — ESP32 DevKit V1 30-pin module and verified pin mapping.
3. `MUX` — two 16:1 analog muxes for upper/lower pressure banks, shared S0..S3 address, enable handling and decoupling.
4. `PRESSURE_INPUTS` — 32 sensor connectors/signals, divider and clamp per channel, mux inputs, ADC outputs.
5. `PLC_INPUTS` — sixteen isolated station-active inputs plus the single MUX-S common pull-up and GPIO27.
6. `TEMPERATURE` — two shared DS18B20 probes on the OneWire interface.
7. `CONNECTORS` — motherboard 6P6C station connectors and field/power/service interfaces.

## Frozen design facts

- 16 stations; each station has upper and lower pressure channels (32 total).
- Station harness has five used conductors: upper pressure analog, lower pressure analog, +5 V sensor supply, 0 V common, and PLC station-active input. The physical connector is a 6-position socket; unused position remains explicitly reserved until pinout/orientation is confirmed.
- Pressure sensor: 5 V supply, nominal 0.5–4.5 V output for 0–4 bar. The ESP32 ADC must never be exposed to 5 V; divider/clamp implementation and tolerances remain an engineering calculation/review item.
- Two shared DS18B20 temperature sensors, upper and lower.
- ESP32 DevKit V1 30-pin; internal ADC inputs GPIO34/GPIO35 receive the two mux outputs. Address GPIOs GPIO16..GPIO19; station status GPIO27; OneWire GPIO25 (verify against the actual DevKit variant before release).
- Two 16-channel analog muxes; exact IC/module marking and supply/logic thresholds must be verified. Current design target is CD74HC4067-class modules at +5 V, not a fabrication approval.
- PLC field side remains isolated: PLC +24 V -> 4.7 kΩ series resistor (1206, >=0.25 W) -> red indicator LED -> PC817C pin 1; PC817C pin 2 -> PLC_RETURN_0V. Logic side: pin 4 collector -> corresponding MUX-S channel; pin 3 emitter -> GND_LOGIC. One external 4.7 kΩ pull-up from +3V3_LOGIC to SIG-S at MUX-S common / GPIO27. GPIO27 is INPUT; active station reads LOW. No per-channel pull-down and no 5 V pull-up.
- Four MUX address optocoupler stages remain a separate circuit from the 16 PLC status channels. Their emitter-follower HIGH level must be measured >=3.5 V at every address pin under worst-case conditions before use.
- LM2596 modules are non-isolated. Their 0 V references share the logic reference. PLC_RETURN_0V must not be bonded to GND_LOGIC.
- External 3.3 V regulator is required; do not depend on the DevKit onboard 3.3 V regulator for the system load.

## Explicitly unresolved — keep as TBD

- Exact ESP32 DevKit V1 board/vendor revision and connector footprint.
- Exact analog mux IC/module marking, enable-pin treatment and decoupling.
- Pressure divider resistor values/tolerance/power and BAT54S pinout/clamp topology.
- Sensor analog return bonding point and cable shield/chassis strategy.
- 6P6C jack pin numbering/orientation and unused sixth position.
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

## Legacy schematic

The former `Toughening-Hardware.kicad_sch` is a known-incomplete single-sheet draft. It is preserved on the source branch and in Git history. The rebuild branch will replace it only after the new root and its hierarchy are internally consistent and can be opened/exported by KiCad CLI.
