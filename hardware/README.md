# Toughening Hardware Design

Status: **engineering design in progress — not released for fabrication**

This directory contains the electrical design baseline and KiCad project work for the 16-station Toughening monitoring hardware.

## Design scope
- 16 stations; 2 pressure sensors per station (32 analog pressure channels).
- 16 isolated PLC station-active inputs.
- 2 shared DS18B20 temperature sensors (upper and lower).
- ESP32 DevKit V1, 30-pin.
- 24 V DC motherboard input; independent 5 V and 3.3 V buck supplies.
- Three CD74HC4067-family 16:1 multiplexers: upper pressure, lower pressure, and station status.

## Documents
- [Hardware baseline](design/HARDWARE_BASELINE.md)
- [Electrical architecture](design/ELECTRICAL_ARCHITECTURE.md)
- [Hierarchical sheet and net interface matrix](design/HIERARCHY_INTERFACE_MATRIX.md)
- [Open engineering decisions and verification](design/OPEN_ITEMS.md)
- [Initial bill of materials](bom/BOM.md)
- [KiCad workspace notes](kicad/README.md)

## Important status
Active KiCad continuation work is on `hardware/complete-hierarchical-design`, based on the merged `main` baseline. The latest verified schematic CI is workflow run `48988328216` at commit `3f7ee4316f1dbc8510758102e10692439b53d900` (2026-12-12): the custom TestPoint symbol check, canonical station/connector/analog-net validators, full schematic exports and root ERC completed successfully. The reports are retained in the `kicad-reports` workflow artifact. A later documentation-only commit records this result; it does not alter the validated schematics. The documents record selected parts and firmware assumptions, but they are **not** a released PCB or fabrication package. MUX logic-level margins, exact PC817 identity/footprint and CTR, resistor power ratings, analog protection topology, power distribution and physical pin mapping must be resolved before PCB fabrication or field wiring. No `.kicad_pcb` board file exists yet, so PCB DRC has not been run.

No firmware upload, ESP32 flashing, or physical machine wiring is authorized by this hardware-design work.
