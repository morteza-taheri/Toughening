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
- Three additional digital inputs, three digital outputs, and a four-pin I²C expansion header.

## Documents
- [Hardware baseline](design/HARDWARE_BASELINE.md)
- [Final ESP32 pin assignment](design/ESP32_PIN_ASSIGNMENT.md) — user-selected and implemented PCB pin map, including DI/DO and I²C.
- [Electrical architecture](design/ELECTRICAL_ARCHITECTURE.md)
- [Hierarchical sheet and net interface matrix](design/HIERARCHY_INTERFACE_MATRIX.md)
- [Open engineering decisions and verification](design/OPEN_ITEMS.md)
- [Initial bill of materials](bom/BOM.md)
- [KiCad workspace notes](kicad/README.md)

## Important status
Active KiCad continuation work is on `hardware/complete-hierarchical-design`, based on the merged `main` baseline. The latest verified schematic CI is workflow run `48988328216` at commit `3f7ee4316f1dbc8510758102e10692439b53d900` (2026-12-12): the custom TestPoint symbol check, canonical station/connector/analog-net validators, full schematic exports and root ERC completed successfully. The reports are retained in the `kicad-reports` workflow artifact. The ESP32 pin assignment is now selected by the user and implemented in the user's PCB design; see the pin-assignment document. This does not by itself constitute a released fabrication package or independent electrical validation. MUX logic-level margins, exact PC817 identity/footprint and CTR, resistor power ratings, analog protection topology, power distribution and physical wiring/bench verification remain subject to their documented engineering checks. PCB DRC status must be taken from the current KiCad workspace and CI evidence; this pin-map record does not claim a DRC or fabrication release.

No firmware upload, ESP32 flashing, or physical machine wiring is authorized by this documentation update.
