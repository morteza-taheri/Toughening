# KiCad ERC status — PLC inputs

## Current verified baseline

The headless KiCad 9 CI run on branch `hardware/kicad-rebuild` (2026-12-11, workflow run 48866273703, commit `62eb06e5e776f6fdb932ff84ba10be7c1ff37119`) completed successfully.

- `Toughening-Hardware.kicad_sch`: 0 ERC errors, 0 warnings.
- `PLC-Inputs.kicad_sch`: 0 ERC errors, 34 warnings.
- All 34 PLC warnings are `global_label_dangling`. The 17 `lib_symbol_mismatch` warnings have been eliminated by synchronizing the embedded `Toughening:R` symbol with the library definition.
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

### Resistor library-copy mismatches — resolved

The embedded `Toughening:R` definition in `PLC-Inputs.kicad_sch` was synchronized with the authoritative `Toughening.kicad_sym` definition. In workflow run 142, KiCad no longer reports `lib_symbol_mismatch` warnings. The channel resistor values and 1206 footprint assignments were retained.

## Electrical contract

Each channel retains the approved topology:

`PLC_STxx_ACTIVE -> R_STxx (4.7 kΩ, 1206) -> red LED -> PC817C pin 1`

`PC817C pin 2 -> PLC_RETURN_0V`

`PC817C pin 4 -> MUX_S_CHxx`

`PC817C pin 3 -> GND_LOGIC`

The shared status pull-up remains one 4.7 kΩ resistor from `+3V3_LOGIC` to `SIG-S`; `SIG-S` is the MUX common to ESP32 GPIO27. The field return remains isolated.

## Release gate

A successful workflow means the schematic loaded, netlist/PDF/SVG export completed, the contract validator passed, and ERC found no errors. It does **not** mean the PLC page is production-ready: global interfaces still need integration, the PLC page still needs a readability/layout redesign and integration with actual destinations; connector pin numbering/footprints remain TBD, and physical/electrical validation is still required.
\n\n## Latest visual review\n\nThe run 142 A3 PDF was inspected. The page is still too crowded: signal labels around the LED and PC817 symbols overlap at normal viewing scale. Do not use this PDF as a manufacturing release. The next schematic revision should provide more space per channel (preferably a two-page 8-channel layout or a larger sheet) and be rechecked visually after export.\n