# KiCad ERC status — PLC inputs

## Current verified baseline

The headless KiCad 9 CI run on the merged baseline (workflow run `48940519620`, commit `0debb2fa98aeaa9a0bd47f326ebf466e41db63d8`) completed successfully. It exported the legacy root and both standalone PLC pages.

- `Toughening-Hardware.kicad_sch`: 0 ERC errors, 0 warnings.
- `PLC-Inputs.kicad_sch`: 0 ERC errors, 34 warnings.
- All 34 PLC warnings are `global_label_dangling`. The 17 `lib_symbol_mismatch` warnings have been eliminated by synchronizing the embedded `Toughening:R` symbol with the library definition.
- The CI netlist/contract checks passed for all 16 PLC input channels and the isolated PLC return. This remains standalone-page validation; full hierarchical ERC is still pending.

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

The MUX-side status pull-up is one 4.7 kΩ resistor from `+3V3_LOGIC` to U3 COM. U3 COM must feed the HCT14/NPN/output-PC817 stage; the output PC817 transistor collector alone connects to GPIO27, with a separate 4.7 kΩ pull-up on the ESP32 side. The field return remains isolated.

## Release gate

A successful workflow means the schematic loaded, netlist/PDF/SVG export completed, the contract validator passed, and ERC found no errors. It does **not** mean the PLC page is production-ready: global interfaces still need integration, the PLC page still needs a readability/layout redesign and integration with actual destinations; connector pin numbering/footprints remain TBD, and physical/electrical validation is still required.
\n\n## Latest visual review\n\nThe run 142 A3 PDF was inspected. The page is still too crowded: signal labels around the LED and PC817 symbols overlap at normal viewing scale. Do not use this PDF as a manufacturing release. The next schematic revision should provide more space per channel (preferably a two-page 8-channel layout or a larger sheet) and be rechecked visually after export.\n

## Hierarchical integration status

Active continuation branch: `hardware/complete-hierarchical-design`, based on merged main. The PLC pages remain independent schematics until the root sheet and child sheet interfaces are created. The dangling global-label warnings are expected only in this standalone state; they must be resolved by actual parent/child connectivity when integration is implemented.


## Status output optocoupler — schematic blocker

The current schematic still connects U3 COM directly to GPIO27 and therefore does not yet implement the user's confirmed output-optocoupler requirement. Root ERC success is only a syntax/electrical-rule check of the old connectivity; it is not acceptance of the new topology. Before the next release candidate, capture the SN74HCT14 + NPN driver + PC817 #21 chain, separate `STATUS_MUX_COM` and `STATION_STATUS_GPIO`, and add a CI netlist assertion that the two nets are not the same. See `../design/STATUS_OUTPUT_INTERFACE.md`.
