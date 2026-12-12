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
- The exact PC817C SMD package/land pattern remains unverified; do not infer it from the generic seller listing.
- The STATUS_OUTPUT sheet is currently a schematic interface draft. Its A4 export has zero ERC errors/warnings, but visual label placement still needs refinement before it is treated as a released design.
- The proposed test points do not validate the optical-coupler CTR, logic thresholds, power-supply corners or galvanic isolation. The PC817 input/output sides currently share GND_LOGIC; this circuit is an optical transfer stage, not galvanic isolation.

## References

- KiCad official TestPoint footprint library: https://kicad.github.io/footprints/TestPoint.html
- KiCad official symbol libraries: https://kicad.github.io/symbols/Connector.html
