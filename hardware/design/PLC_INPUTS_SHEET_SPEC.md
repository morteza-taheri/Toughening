# PLC_INPUTS Sheet Capture Specification

Status: **16-channel native capture exists on two KiCad pages; automated netlist/contract validation passed on commit b5b337b6; physical bench validation and final package checks remain open.**

This is the authoritative electrical contract for the 16 isolated station-active inputs. Native pages:
- `hardware/kicad/PLC-Inputs.kicad_sch`: ST01–ST08.
- `hardware/kicad/PLC-Inputs-09-16.kicad_sch`: ST09–ST16.

The pages are standalone capture sheets pending integration into the final hierarchical root. The latest observed KiCad CI on commit `b5b337b60405c86975a83cc88b6a52a64f1d4045` passed the channel-map check, connector-contract check, resistor/optocoupler connectivity diagnostics, and schematic netlist/ERC/PDF/SVG export workflow. Do not interpret that automated pass as field bench validation or fabrication approval.

## Per-channel circuit (repeat for stations 01–16)

### PLC / isolated field side

```
PLC_STxx_ACTIVE (+24 V when active)
    |
R_STxx 4.7 kΩ, 1206, >=0.25 W (provisional minimum)
    |
D_STxx red indicator LED, 0805
    |
U_STxx PC817C pin 1 (anode)
U_STxx PC817C pin 2 (cathode)
    |
PLC_RETURN_0V
```

- The resistor, indicator LED, and PC817 input LED are in series, matching the user's tested arrangement.
- Keep PLC_RETURN_0V on the isolated field side; do not connect it to GND_LOGIC or GND_SENSOR.
- R_STxx remains 4.7 kΩ. Package target is 1206; 0.25 W is a provisional minimum only.
- Conservative resistor dissipation upper bounds ignoring LED drops: 0.123 W at 24 V, 0.167 W at 28 V, and 0.191 W at 30 V. Verify selected part's working-voltage rating, ambient/PCB power derating, surge rating and temperature rise. Recalculate if field voltage can exceed 30 V.

### Logic / MUX side

```
U_STxx PC817 pin 4 (collector) ---> MUX_S_CHxx
U_STxx PC817 pin 3 (emitter)   ---> GND_LOGIC

U_MUX_STATUS COM ---> STATUS_MUX_COM ---> SN74HCT14 ---> MMBT3904LT1G ---> PC817C #21
PC817C #21 collector ---> STATION_STATUS_GPIO ---> ESP32 GPIO27 (INPUT)
```

- The 16 PLC channels terminate at MUX_S_CH01…MUX_S_CH16; there is no direct connection from the status MUX COM to GPIO27.
- R_STATUS_MUX_PU = 4.7 kΩ pulls STATUS_MUX_COM to +3V3_LOGIC.
- R_STATUS_GPIO_PU = 4.7 kΩ independently pulls STATION_STATUS_GPIO to +3V3_LOGIC.
- The output chain is captured on the STATUS_OUTPUT sheet and checked by the integrated root-netlist validator.
- Active PLC output pulls the selected MUX channel LOW; the status output stage preserves `LOW = station active` at GPIO27.
- The output PC817 shares GND_LOGIC on both sides and is optical signal transfer, not galvanic isolation.

## PLC connector interface

| Connector | Allocation |
|---|---|
| J_PLC_A | PLC_ST01_ACTIVE … PLC_ST08_ACTIVE |
| J_PLC_B | PLC_ST09_ACTIVE … PLC_ST16_ACTIVE |
| KF300-2Pin terminal(s) | Shared isolated PLC_RETURN_0V; quantity TBD |

PLC active signals do not use station pressure RJ11 harnesses. Do not assign RJ45 physical contact numbers until the exact connector drawing and cable convention are verified. Mark both RJ45 ports **PLC 24 V — NOT ETHERNET**. They carry industrial PLC signals, not Ethernet.

## Net naming

| Signal | Meaning |
|---|---|
| PLC_ST01_ACTIVE … PLC_ST16_ACTIVE | Individual PNP PLC active outputs |
| PLC_RETURN_0V | Isolated PLC-side common return |
| +3V3_LOGIC | ESP32 logic supply |
| GND_LOGIC | PC817 output-side / ESP32 ground |
| MUX_S_CH01 … MUX_S_CH16 | Individual PC817 collector outputs to MUX-S channels |
| STATUS_MUX_COM | U3 COM net feeding the STATUS_OUTPUT interface |

## Capture and verification state

- [x] Two native KiCad sheets created for ST01–ST08 and ST09–ST16.
- [x] Unique R/D/U references and station-specific nets captured.
- [x] Automated netlist checker validates all 16 input loops and PLC_RETURN_0V membership/isolation; the separate status-output pull-ups and optical chain are checked by the root hierarchical netlist validator.
- [x] Latest observed KiCad workflow passed the connector contract, netlist diagnostics, and schematic export/ERC workflow.
- [ ] Verify PC817 pin numbering against the exact purchased SMD package and assign matching footprint.
- [ ] Verify LED polarity/forward current and exact LED package.
- [ ] Verify resistor working-voltage rating and derating at maximum field voltage and enclosure ambient.
- [ ] Integrate both PLC pages into the final hierarchical root and actual RJ45/KF300 connector sheet.
- [ ] Bench-test all 16 channels: PLC inactive = HIGH; active = LOW.
- [ ] Test cable length, MUX leakage, pull-up level, settling and field-to-logic isolation.

No fabrication release is permitted until the open checks and global release gates are closed.
