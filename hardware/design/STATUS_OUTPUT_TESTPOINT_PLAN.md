# STATUS_OUTPUT Test-Point Plan

Date: 2026-12-12  
Branch: `hardware/complete-hierarchical-design`  
Status: proposed schematic/PCB implementation — not yet placed

## Purpose

Provide accessible measurement points for commissioning and fault isolation of the station-status signal chain. Test points must be placed on the PCB near the circuit they serve, with enough probe clearance and no interference with the ESP32 module, connectors, enclosure or mounting hardware.

## Proposed nets

| Designator proposal | Net | Measurement purpose | Priority |
|---|---|---|---|
| TP_STATUS_IN | STATUS_MUX_COM | Observe U3 COM and confirm active-low MUX signal | High |
| TP_STATUS_BUF | STATUS_BUF_OUT | Confirm SN74HCT14 inversion and logic-high/low levels | High |
| TP_STATUS_BASE | STATUS_NPN_BASE | Measure NPN base drive and confirm saturation drive | Medium |
| TP_STATUS_OPTO_K | STATUS_OPTO_K | Observe optocoupler LED cathode / NPN collector switching node | High |
| TP_STATUS_GPIO | STATION_STATUS_GPIO | Verify optocoupler output and ESP32 GPIO27 level | High |
| TP_GND_STATUS | GND_LOGIC | Local reference for oscilloscope/DMM probing | High |

The two supply rails (+5V_SYS and +3V3_LOGIC) should also be accessible during board bring-up. Prefer existing nearby power test points or add TP_5V and TP_3V3 only if the overall board test-point plan does not already provide them.

## Symbol verification

The official KiCad 9 `Connector:TestPoint` symbol was extracted from the installed `kicad-symbols` package by CI run [48973740496](https://github.com/morteza-taheri/Toughening/actions/runs/48973740496), commit `a7a1b11d863c31423ef6ca4465a00ceed7b014ca`. The generated artifact was inspected and contains:
- One passive pin, numbered 1, located at the symbol origin.
- `in_bom yes` and `on_board yes`.
- The official symbol graphics and metadata.

This verifies the source symbol definition and extraction step. It has not yet been integrated into the project symbol library or instantiated on a schematic. Before integration, validate it with KiCad CLI/library loading and confirm its symbol-library identifier and footprint association.

## Footprint candidate

KiCad's official `TestPoint` footprint library includes:
- `TestPoint_Pad_D1.5mm`: SMD circular pad, 1.5 mm diameter.
- `TestPoint_Pad_D2.0mm`: SMD circular pad, 2.0 mm diameter.
- `TestPoint_Loop_D2.60mm_Drill0.9mm_Beaded`: through-hole loop test point.

For this controller, the 1.5 mm SMD pad is a compact initial candidate, but it is not approved until the PCB layout confirms probe access and copper/mask clearances. Use a loop-style THT part if repeated clip attachment or hands-free measurement is required and board space permits. Do not use a tiny 1.0 mm pad as the default where probe access is difficult.

## Electrical/layout rules

1. Each test point connects directly to its named net; it must not add a series element or alter the signal path.
2. Do not connect GND_LOGIC to a separate earth/chassis net merely to create a probe reference.
3. Place TP_GND_STATUS adjacent to the status-signal test-point group, but keep enough spacing to avoid accidental probe shorts.
4. Keep TP_STATUS_GPIO and all 3.3 V logic points away from +5V_SYS and PLC-side +24 V nets.
5. Clearly mark the points on silkscreen with short identifiers; avoid long labels that overlap solder-mask openings.
6. Verify pad-to-pad clearances, solder-mask openings, probe clearance and enclosure access in the actual PCB layout.
7. Add test points to the BOM/assembly data only after footprint choice and PCB placement are finalized.

## Current hold points

- No test-point symbols or footprints have been placed yet.
- The official symbol has been extracted and inspected in CI, but is not yet integrated into the project library or schematic.
- The exact PC817C SMD package/land pattern remains unverified; do not infer it from the generic seller listing.
- The STATUS_OUTPUT sheet is currently a schematic interface draft. Its A4 export has zero ERC errors/warnings, but visual label placement still needs refinement before it is treated as a released design.
- The proposed test points do not validate the optical-coupler CTR, logic thresholds, power-supply corners or galvanic isolation. The PC817 input/output sides currently share GND_LOGIC; this circuit is an optical transfer stage, not galvanic isolation.

## Latest hierarchical validation evidence

Validated against commit `a7a1b11d863c31423ef6ca4465a00ceed7b014ca` (2026-12-12), GitHub Actions run [48973740496](https://github.com/morteza-taheri/Toughening/actions/runs/48973740496):

- The full `Toughening-Controller` hierarchical ERC reports **0 errors and 0 warnings**.
- The `Toughening-Hardware` root ERC reports **0 errors and 0 warnings**.
- The CI testpoint extraction step succeeded using the installed official KiCad 9 symbol package.
- The exported root netlist confirms `R_STATUS_MUX_PU.1` is on `+3V3_LOGIC` and `.2` is on `STATUS_MUX_COM`.
- `STATUS_MUX_COM` contains the status MUX COM pin, HCT14 input and pull-up resistor pin 2.
- `STATION_STATUS_GPIO` remains a separate net containing GPIO27, the PC817 collector and its own pull-up resistor.
- The repository's `validate_hierarchical_mux_pressure.py` and `validate_24v_power_path.py` validators passed.
- Some standalone child-sheet ERC reports contain dangling-global-label warnings because their peer labels exist in the parent/other child sheets. These are not root-project ERC warnings; the authoritative hierarchical root report is clean.

This confirms schematic/netlist connectivity only. It does not approve PCB placement, test-point footprints, PC817 package selection, electrical margins or physical commissioning.
