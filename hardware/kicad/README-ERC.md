# KiCad ERC status — PLC inputs

## Current verified baseline

The headless KiCad 9 CI run on branch `hardware/kicad-rebuild` (2026-12-11, workflow run 48861594417, commit `0050f5b2391a393f9776069e1bbe0d075a91a9e3`) completed successfully.

- `Toughening-Hardware.kicad_sch`: 0 ERC errors, 0 warnings.
- `PLC-Inputs.kicad_sch`: 0 ERC errors, 51 warnings.
- The 51 PLC warnings are 34 `global_label_dangling` and 17 `lib_symbol_mismatch`.
- The CI netlist/contract checks passed for all 16 PLC input channels and the isolated PLC return.

## Why the PLC page still has warnings

### 34 dangling global labels

The PLC input page is currently exported and ERC-checked as a standalone root schematic, separate from `Toughening-Hardware.kicad_sch`. Its intended inter-sheet interfaces therefore have no matching labels elsewhere yet:

- 16 `PLC_STxx_ACTIVE` interfaces;
- 16 `MUX_S_CHxx` interfaces;
- `PLC_RETURN_0V`;
- `GND_LOGIC`;
- `SIG-S`;
- `+3V3_LOGIC`.

These warnings must not be silenced by exclusions. When the PLC page is integrated as a sheet into the complete project, each interface must be connected to its actual destination and ERC rerun. In particular, `PLC_RETURN_0V` must remain isolated from `GND_LOGIC` and `GND_SENSOR`.

### 17 resistor library-copy mismatches

The 16 channel resistors and `R_PULL_STATUS` use the project-local `Toughening:R` symbol. KiCad reports that the embedded schematic copy differs from the current library definition. This is a symbol-library synchronization issue, not proof of an electrical fault. Do not suppress it or replace the symbol blindly: refresh the embedded copies from the authoritative library (or migrate deliberately to the standard `Device:R` symbol), then rerun ERC and inspect the generated PDF/netlist.

## Electrical contract

Each channel retains the approved topology:

`PLC_STxx_ACTIVE -> R_STxx (4.7 kΩ, 1206) -> red LED -> PC817C pin 1`

`PC817C pin 2 -> PLC_RETURN_0V`

`PC817C pin 4 -> MUX_S_CHxx`

`PC817C pin 3 -> GND_LOGIC`

The shared status pull-up remains one 4.7 kΩ resistor from `+3V3_LOGIC` to `SIG-S`; `SIG-S` is the MUX common to ESP32 GPIO27. The field return remains isolated.

## Release gate

A successful workflow means the schematic loaded, netlist/PDF/SVG export completed, the contract validator passed, and ERC found no errors. It does **not** mean the PLC page is production-ready: global interfaces still need integration, resistor symbol copies need synchronization, connector pin numbering/footprints remain TBD, and physical/electrical validation is still required.
