# PCB Layout Architecture and Footprint Qualification Gate

Date: 2026-12-12  
Branch: `hardware/complete-hierarchical-design`  
Status: **PCB layout in progress; a native placement-only board is now committed, but no fabrication-ready board exists.**  
Scope: transition from the validated logical KiCad hierarchy to a physically placeable and routable motherboard.

## 1. Current repository state — verified

The active KiCad workspace contains the hierarchical schematic and a generated `Toughening-Controller.kicad_pcb` placement prototype with 75 footprints. It still has **no qualified connector/module footprints for the remaining 33 components, no Edge.Cuts board outline, no mounting holes, no routed copper and no Gerber/drill output**. Both `.kicad_pro` files currently contain only an empty JSON object. The placement-only board is committed in `hardware/kicad/Toughening-Controller.kicad_pcb` (commit `ea539476`) and is explicitly not for fabrication. The active hierarchy has passed schematic export/ERC and netlist contract checks; these do not validate physical layout.

The root schematic's logical ESP32 block, RJ11/RJ45/KF300 connector symbols and the three MUX modules are not yet mapped to verified physical footprints. The current schematic capture intentionally leaves those footprint fields blank. The physical connector checklist records several unresolved product drawing conflicts, including the KF300 terminal listing's 5.0 mm headline pitch versus 4.4 mm seller response.

This document therefore starts the PCB engineering phase without fabricating footprints or assigning arbitrary dimensions.

## 2. Board architecture and functional partitioning

The preferred first implementation remains one controller motherboard only if the exact connector dimensions and mechanical envelope permit it. Keep these functional regions physically distinct:

1. **Power-entry / protection zone** — J1, main fuse F1, reverse-polarity / surge protection (topology TBD), branch fuses F2/F3 and converter input terminals. Place at the 24 V entry edge. Keep the high-current protection loop compact and away from analog signals.
2. **Converter zone** — two LM2596 modules U1/U2 and their output distribution. Place at a board edge or in a region with verified airflow and thermal clearance. Provide mechanical support and keep hot components away from ESP32 antenna and sensor connectors. Exact keep-outs follow the actual module outline and thermal test.
3. **5 V sensor distribution zone** — branch distribution from +5V_SYS to the 16 pressure connectors and three MUX modules. Use a star/trunk distribution strategy sized from measured branch current, connector ratings, copper thickness, temperature rise and allowable drop.
4. **MUX / analog acquisition zone** — two pressure MUX devices and their output dividers/conditioning, grouped close to GPIO34/35 acquisition interface. Keep analog paths short, direct and away from converter switching nodes, input protection loops, ESP32 antenna, RJ45 PLC field wiring and status LED switching.
5. **PLC isolation zone** — 16 input optocouplers and their current-limit resistors, two RJ45 field connectors and the isolated PLC_RETURN_0V terminal. Put the isolation boundary visibly between field-side LED circuits and logic-side transistor circuits. Maintain the required creepage/clearance from the exact optocoupler package and installation category; do not infer a spacing number without the applicable safety requirement and package drawing.
6. **MUX address isolation zone** — four PC817 address channels, preserving the approved collector-to-+5V_SYS / emitter-to-MUX-address topology. Place close to the MUX address pins, but do not mix with the 16 PLC status input optocouplers.
7. **Station-status output zone** — SN74HCT14, base resistor, MMBT3904, PC817 #21 and its two distinct pull-up domains. Place near the status MUX COM and GPIO interface. Add probe access for STATUS_MUX_COM, STATUS_BUF_OUT, Q base, opto LED cathode, collector / STATION_STATUS_GPIO and nearby GND_LOGIC.
8. **ESP32 / communications zone** — exact DevKit module footprint only after board revision and USB power path are confirmed. Place antenna at a board edge with the manufacturer's keep-out free of copper, components, connectors, cables and enclosure metal as specified by the exact module/DevKit documentation. Keep USB access unobstructed.
9. **Temperature / I²C auxiliary zone** — two DS18B20 RJ11 jacks and two spare I²C RJ11 jacks, grouped and labelled. Route OneWire and I²C away from switching and PLC transients; provide optional series damping / ESD footprints only after interface analysis.

## 3. Connector edge strategy — provisional

The 16 pressure RJ11 ports are the dominant mechanical constraint. Until the actual jack drawing and mating orientation are measured, use only a conceptual edge allocation:

- Arrange the 16 pressure jacks in two clearly numbered banks of eight, preferably on one or two accessible board edges.
- Keep each station's upper/lower analog pair adjacent to its matching MUX channel path where practical; maintain channel numbering left-to-right and ST01–ST16 order in silkscreen.
- Put two PLC RJ45 connectors on a separate, clearly marked edge or grouped zone. Print **PLC 24 V — NOT ETHERNET** adjacent to each jack.
- Keep the KF300 PLC_RETURN_0V terminal close to the PLC RJ45 field-side zone, without creating a copper or mounting-hardware bridge to logic/sensor ground.
- Group temperature and I²C RJ11 jacks separately from pressure jacks and use unmistakable labels.
- Keep the 24 V input terminal and fuse access separate from low-voltage sensor connectors.

Do not freeze board dimensions, connector spacing, mounting holes or edge cut-outs until actual parts, enclosure, cable bend radius, latch access, insertion/removal clearance and mounting hardware are available. A 20-jack edge arrangement may force a larger board or a split connector/backplane arrangement; decide from measured dimensions rather than a guessed outline.

## 4. Ground and copper strategy

The logical netlist defines three domains:

- `GND_LOGIC`: ESP32, logic-side MUX and non-isolated converter return.
- `GND_SENSOR`: pressure-sensor return, intentionally bonded to GND_LOGIC through exactly one `R_GND_SENSOR_BOND` link.
- `PLC_RETURN_0V`: isolated field-side return for the 16 PC817 input LEDs; no bond to either other domain.

Layout rules:

1. Use a continuous, low-impedance GND_LOGIC reference plane for the ESP32 and logic circuits, subject to power-return placement.
2. Keep the GND_SENSOR connector return copper as a distinct region/island and join it to GND_LOGIC only at the intentional bond footprint. Do not allow copper pours, mounting holes, connector shells, shields, test equipment or stitching vias to create a second bond.
3. Route the two analog MUX COM outputs as short, quiet nets to their divider/conditioning and ESP32 ADC interface. Avoid routing under the ESP32 antenna or adjacent to buck switch nodes.
4. Route pressure sensor supply and return as paired distribution paths where possible. Do not route high-current converter or ESP32 Wi-Fi return currents through the sensor-reference neck/bond.
5. Keep PLC_RETURN_0V copper confined to the field side of the optocouplers and its terminal. Maintain physical clearance around the optocoupler barrier and avoid copper fills under the barrier where required by the applicable insulation design.
6. Do not use the board's mounting holes or RJ connector shields as an undocumented return path.

The final copper partition and plane assignment must be checked against the real schematic netlist and all board pours; a visual gap is not proof of isolation.

## 5. Layer stack-up — candidate only

A **4-layer FR-4 stack-up** is the preferred layout candidate because the board combines low-level analog acquisition, fast ESP32 digital/Wi-Fi activity, 24 V power entry, buck switching and optocoupled field wiring.

Candidate stack:
- L1: components and critical short signals; analog paths and local routing.
- L2: continuous GND_LOGIC reference where permitted; sensor-ground copper remains a controlled separate island with only the designated bond.
- L3: power distribution / low-speed signals, with deliberate separation of +24V, +5V_SYS, +3V3_LOGIC and GND_SENSOR domains.
- L4: secondary signals and connector fanout.

This is not a released stack-up. Obtain fabricator minimum trace/space, finished copper weight, dielectric thickness, impedance requirements (if any), board thickness, via capability and isolation/creepage requirements before finalizing. If a two-layer board is later considered, repeat the return-current, analog-noise, connector-fanout and isolation review; do not simply collapse the planes.

## 6. Net-class strategy — values intentionally not frozen

Create explicit KiCad net classes before routing:

| Net class | Members / purpose | Routing policy |
|---|---|---|
| PWR_24V | +24V_IN and protected/branch 24 V nets | Width and clearance from measured branch current, fuse, connector, copper weight and fault analysis |
| PWR_5V | +5V_SYS and station distribution | Width from complete measured 5 V load, 16 branch drops and connector/contact rating |
| PWR_3V3 | +3V3_LOGIC | Width from ESP32 peak plus all logic loads and measured drop |
| GND_LOGIC | Logic reference plane and returns | Plane/return strategy; avoid shared impedance with analog sensor return |
| GND_SENSOR | Sensor return island and ADC reference | Controlled copper region; one intentional bond only |
| PLC_FIELD | PLC 24 V active inputs and PLC_RETURN_0V | Isolated field region; spacing from exact safety requirements and optocoupler package |
| PRESSURE_ANALOG | 32 sensor outputs and two MUX COM outputs | Short, guarded/quiet routing; keep away from switching and field transients |
| DIGITAL_CTRL | MUX address, OneWire, status, I²C | Low-speed routing; avoid analog and switching hot loops |
| TEST / DEBUG | Probe pads and programming access | Accessible pads with safe reference labels |

No numerical trace width is approved in this document. The 480 mA sensor-only maximum is not the total +5 V load. Do not size a power plane from that partial number. Calculate copper temperature rise and voltage drop using the actual stack-up and measured current, including branch distribution and fault current.

## 7. Footprint qualification register

| Component group | Logical quantity | Footprint state | Evidence required before assignment |
|---|---:|---|---|
| RJ11 6P4C right-angle jacks | 20 | BLOCKED | Actual delivered part; six-position contact-to-tail continuity map; four loaded contacts; tail coordinates, locating pegs, mating-face orientation and housing dimensions |
| RJ45 8P8C PCB jacks | 2 | BLOCKED | Delivered part pin pitch, row geometry, peg pattern, pin numbering, housing datum and solder-tail dimensions |
| KF300-2Pin terminal | 1 logical instance; physical quantity TBD | BLOCKED | Resolve 5.0 mm vs 4.4 mm pitch conflict by caliper measurement; body and pin geometry; wire-entry direction |
| ESP32 DevKit V1 30-pin | 1 | BLOCKED | Exact vendor/revision, board outline, header pitch/spacing, pin map, USB location, antenna keep-out and 3V3 back-feed analysis |
| Three CD74HC4067 modules | 3 | BLOCKED | Exact module outline, pin header pitch/order, IC marking, enable pin, decoupling and mounting/height constraints |
| Two LM2596 modules | 2 | BLOCKED | Exact module revision, outline, mounting holes, terminal locations, component height, thermal keep-out and verified ratings |
| PC817C SMD | 21 functional plus 3 reserved per BOM allocation | BLOCKED | Exact manufacturer/MPN/package drawing and recommended land pattern; confirm isolation spacing |
| SN74HCT14D | 1 | Candidate assigned | Verify manufacturer/package and exact SOIC-14 footprint |
| MMBT3904LT1G | 1 | Candidate assigned | Verify onsemi SOT-23 pin numbering and footprint |
| Resistors / capacitors | By schematic | Mixed | Values, package, power/voltage/derating, stock and exact BOM reconciliation |
| Fuses / holders | 3 holders | BLOCKED | Exact holder drawing, fuse dimensions, DC voltage/interrupt rating, fuse curve and current coordination |
| Input terminal | 1 | BLOCKED | Exact Phoenix-style part number, pitch, pin orientation, current/wire rating and mechanical dimensions |

Do not create a footprint library entry named after a generic product class unless the footprint is tied to a measured sample or dimensioned manufacturer drawing. Keep unverified symbols unassigned.

## 8. Placement and routing sequence

1. Freeze mechanical envelope only after measuring the RJ11, RJ45, KF300, fuse holder, power terminal, ESP32 DevKit and converter/MUX modules.
2. Place edge connectors and mounting holes first, with cable insertion/latch and tool access.
3. Place power entry, main fuse, reverse-polarity/surge stage and branch fuses; keep protection current loops compact.
4. Place converter modules with their thermal and mechanical clearances; separate switching nodes from analog acquisition.
5. Place the PLC field connector/terminal bank and all input optocouplers to establish the isolation barrier.
6. Place the pressure RJ11 banks and route paired station signal/supply/return fanout to the three MUX regions.
7. Place MUX devices, local decoupling and pressure divider/conditioning near the ESP32 ADC interface.
8. Place ESP32 at the edge with antenna keep-out and USB access.
9. Place status-output logic and dedicated test points.
10. Place temperature/I²C auxiliary ports and route OneWire/I²C.
11. Route power first with measured current/voltage-drop targets, then ground/return strategy, analog, isolated field and digital signals.
12. Add copper zones with explicit net assignment and verify no unintended copper connection crosses GND_SENSOR/GND_LOGIC or PLC isolation.
13. Run DRC, inspect unconnected items, verify connector pin mapping and export 3D/plot views.
14. Compare the PCB netlist against the hierarchical schematic; review every footprint, pin 1 and connector mating orientation.
15. Build a prototype and complete bench tests before Gerber release.

## 9. Required PCB automation gates

Add CI checks for:
- `.kicad_pcb` exists and opens with the repository's pinned KiCad major version.
- Every schematic component intended for board assembly has a footprint, or is explicitly marked not-on-board / DNP with justification.
- No duplicate references, invalid footprints or missing library dependencies.
- PCB netlist matches the current root schematic.
- Board DRC has zero unreviewed errors; intentional exceptions are individually documented, never globally suppressed.
- Board outline is closed, non-self-intersecting and has no accidental internal cuts.
- All connector pin-1 orientations and logical-to-physical pin maps match the controlled footprint measurement record.
- Copper pours preserve the three ground-domain invariants and single GND_SENSOR bond.
- Gerber, drill and assembly outputs are reproducible and generated only after a reviewed release tag/approval.

## 10. Immediate engineering blockers

The next actionable tasks, in priority order:

1. Measure delivered RJ11 6P4C jack and create the first verified footprint + 3D model if available.
2. Measure delivered RJ45 8P8C jack and create its verified footprint.
3. Measure KF300 pitch and resolve the contradictory listing before footprint creation.
4. Identify exact ESP32 DevKit revision and produce a measured 30-pin module footprint.
5. Identify actual MUX and LM2596 module board outlines, header order and mounting clearances.
6. Resolve PC817C exact SMD package and footprint; this is both a layout and isolation-spacing blocker.
7. Confirm enclosure outline, mounting holes, cable routing and board access.
8. Complete power branch current, protection and thermal evidence before net-class width and fuse decisions.
9. Complete the remaining physical footprints, refine the committed placement-only PCB, establish the board outline and run full PCB DRC.
10. Route in controlled functional zones and validate the finished board.

## 11. Release decision

**PCB design phase: IN PROGRESS. Fabrication: HOLD.**

No board outline, connector footprint, power trace width, fuse value, surge device, isolation spacing or Gerber output is released by this planning document. The next physical PCB artifact must be built from verified footprints and the exact hierarchical netlist, not from guessed dimensions or arbitrary placeholder geometry.


## 12. Latest automated footprint readiness result — 2026-12-12

The new CI footprint-readiness validator ran against the authoritative hierarchical root netlist at commit `759c249b62541945d2e56e75c28ca98b03577534` (GitHub Actions run `49008491928`).

- Root-netlist components: **108**
- Components with an assigned candidate/verified KiCad footprint: **53**
- Components intentionally unassigned with explicit physical blockers: **55**
- Unexpected unassigned components: **0**
- Root hierarchical ERC: **0 errors, 0 warnings**
- Station map, PLC connector contract, pressure front-end and power-path validators: passed.

The 53 assigned footprints are primarily the 16 station LEDs, 16 1206 PLC current-limit resistors, 8 MUX-address resistors, 4 pressure-divider resistors, DS18B20 pull-up, status-stage passives, status transistor and SN74HCT14. These remain candidate mappings until exact parts and assembly drawings are confirmed.

The 55 blocked components are not a CI failure: they are the explicit physical blockers listed in the footprint-readiness artifact. No actual PCB file exists yet, so no board DRC or copper-connectivity result is available. The CI report is a schematic-to-footprint readiness audit only.

**Next physical-design gate:** close the connector and module footprint measurements, then import the complete hierarchical netlist into a new PCB document, place the edge connectors and modules, and only then freeze board outline, mounting holes and routing constraints.


## 13. First executable PCB placement prototype — 2026-12-12

A KiCad Python generator was added at `.github/scripts/generate_provisional_pcb_placement.py`. It consumes the exported hierarchical root netlist, loads the actual KiCad library footprints for every component that has a footprint field, assigns nets to pads by schematic reference/pin number, and creates a native `.kicad_pcb` review artifact.

The first placement grouping is intentionally limited to the 53 currently assigned components:
- 16 station indicator LEDs and 16 PLC input series resistors in two station banks;
- 8 MUX-address resistors;
- 4 pressure-divider resistors;
- DS18B20 pull-up;
- status-output passives, NPN and HCT14.

The 55 physically blocked components remain absent from this prototype and are explicitly listed in the generated report. In particular, no RJ11/RJ45/KF300 connector, ESP32 DevKit, MUX module, LM2596 module or PC817 package is represented by an invented footprint.

The generated board intentionally has **no Edge.Cuts outline**, no copper routing, no filled zones and no mounting holes. It is a placement/net-assignment proof artifact only. Its coordinate canvas is not a proposed board dimension. It must not be fabricated or treated as a complete controller PCB.

The generator fails CI if an assigned footprint library item is missing or if any schematic netlist pin cannot be matched to a pad number in the selected footprint. This catches a useful class of schematic-to-footprint errors before physical routing begins.


## 14. PC817 SMT gullwing candidate added to placement prototype — 2026-12-12

The project now includes a custom KiCad footprint based on the official SHARP PC817XxNSZ1B SMT gullwing reference land pattern. The manufacturer-recommended geometry is 8.2 mm between pad columns, 2.54 mm between pad rows, and 2.2 × 1.7 mm rectangular pads. The footprint is deliberately not the narrow SOP-4 land pattern.

The candidate is assigned to the 21 optocoupler instances (16 PLC stations, 4 MUX-address stages, 1 status output). The ECA listing identifies Sharp and links a PDF filename matching the SHARP series, but the complete ECA stock MPN and the actual sample's lead/body geometry remain to be confirmed. Therefore, these 21 footprints are valid placement candidates, not fabrication-approved package mappings.

Latest successful CI verification (run `49010296074`, commit `4faa45913a3780847d6894f50db05ccb335775fa`):
- 108 root-netlist components;
- 75 placed footprints;
- 33 components held for unresolved physical interfaces;
- zero missing library footprints;
- zero netlist pin-to-pad mismatches;
- zero cross-footprint pad overlaps;
- 1.050 mm minimum pad-to-pad gap among placed components.

The 33 remaining holds are the 24 connectors, three MUX modules, two LM2596 modules, three fuse holders and ESP32 DevKit. The placement board still has no Edge.Cuts outline, mounting holes, copper zones, routed tracks or manufacturing output. Full PCB design and DRC remain open.


## 15. Placement-board parity and diagnostic DRC gate — 2026-12-12

CI now runs `.github/scripts/validate_placement_board_parity.py` against the generated hierarchical root XML netlist and the placement-only PCB. It checks:
- every schematic component with an assigned footprint is represented exactly once on the board;
- every board footprint reference and library footprint identifier matches the root netlist;
- every connected pin belonging to a placed component resolves to a same-numbered PCB pad carrying the expected net;
- every schematic net is present in the PCB net table;
- the placement-only artifact has no tracks/vias or copper zones.

The workflow also exports a KiCad PCB DRC report as a diagnostic artifact. This DRC is intentionally informational at this stage: the review board has no Edge.Cuts outline, no copper routing and 33 unresolved physical component footprints, so its findings cannot be interpreted as fabrication DRC approval. CI blocks on schematic-to-board parity failures, not on expected pre-layout DRC findings.

Successful verification: workflow run [49013460476](https://github.com/morteza-taheri/Toughening/actions/runs/49013460476), commit `6f73f925edaa4eacca67208db84e032ede8db8bd`.

**Release boundary unchanged:** no board outline, copper, mounting holes, isolation distances, routing, Gerbers or fabrication approval are established by this gate. The next release gate must run full PCB DRC only after exact physical footprints, Edge.Cuts and routing are completed.
