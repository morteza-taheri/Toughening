# PLC input capture implementation — completion and verification record

Status: **Native two-page PLC capture is implemented; automated CI checks passed on commit b5b337b6. This schedule is now the traceable capture/verification record, not a statement that the sheet is still pending.**

Native sheets:
- `hardware/kicad/PLC-Inputs.kicad_sch`: ST01–ST08.
- `hardware/kicad/PLC-Inputs-09-16.kicad_sch`: ST09–ST16.

The KiCad workflow on `b5b337b60405c86975a83cc88b6a52a64f1d4045` completed successfully. Its steps included the canonical station map, separated RJ11/RJ45/KF300 connector contract, resistor/optocoupler connectivity diagnostics, netlist export, ERC/export workflow, PDF and SVG generation. The dedicated netlist validator checks all sixteen resistor/LED/PC817 paths, the single shared status pull-up, and that PLC_RETURN_0V contains only the sixteen PC817 input cathodes. This does not replace physical bench validation, package verification, PCB DRC or final root-sheet integration.

## Fixed repeated-channel circuit

For each station ST01…ST16:
- R_STxx: 4.7 kΩ, 1206, minimum nominal rating 0.25 W (provisional; verify derating and working voltage).
- D_STxx: red indicator LED, 0805, in series with the PC817 input LED.
- U_STxx: PC817C.
- PLC-side: PLC_STxx_ACTIVE → R_STxx → D_STxx → U_STxx pin 1; U_STxx pin 2 → PLC_RETURN_0V.
- Logic-side: U_STxx pin 4 → MUX_S_CHxx; U_STxx pin 3 → GND_LOGIC.

PLC_RETURN_0V is isolated and must not connect to GND_LOGIC or GND_SENSOR.

## One shared logic node

- MUX-S common terminal Z = SIG-S.
- SIG-S → ESP32 GPIO27, configured INPUT.
- Exactly one R_PULL_STATUS = 4.7 kΩ, 0805, from SIG-S to +3V3_LOGIC.
- No per-channel pull-down and no 5 V pull-up.
- Firmware interpretation: LOW means station active.

## Reference and net schedule

| Station | Resistor | LED | Optocoupler | PLC input net | MUX channel net |
|---|---|---|---|---|---|
| ST01 | R_ST01 | D_ST01 | U_ST01 | PLC_ST01_ACTIVE | MUX_S_CH01 |
| ST02 | R_ST02 | D_ST02 | U_ST02 | PLC_ST02_ACTIVE | MUX_S_CH02 |
| ST03 | R_ST03 | D_ST03 | U_ST03 | PLC_ST03_ACTIVE | MUX_S_CH03 |
| ST04 | R_ST04 | D_ST04 | U_ST04 | PLC_ST04_ACTIVE | MUX_S_CH04 |
| ST05 | R_ST05 | D_ST05 | U_ST05 | PLC_ST05_ACTIVE | MUX_S_CH05 |
| ST06 | R_ST06 | D_ST06 | U_ST06 | PLC_ST06_ACTIVE | MUX_S_CH06 |
| ST07 | R_ST07 | D_ST07 | U_ST07 | PLC_ST07_ACTIVE | MUX_S_CH07 |
| ST08 | R_ST08 | D_ST08 | U_ST08 | PLC_ST08_ACTIVE | MUX_S_CH08 |
| ST09 | R_ST09 | D_ST09 | U_ST09 | PLC_ST09_ACTIVE | MUX_S_CH09 |
| ST10 | R_ST10 | D_ST10 | U_ST10 | PLC_ST10_ACTIVE | MUX_S_CH10 |
| ST11 | R_ST11 | D_ST11 | U_ST11 | PLC_ST11_ACTIVE | MUX_S_CH11 |
| ST12 | R_ST12 | D_ST12 | U_ST12 | PLC_ST12_ACTIVE | MUX_S_CH12 |
| ST13 | R_ST13 | D_ST13 | U_ST13 | PLC_ST13_ACTIVE | MUX_S_CH13 |
| ST14 | R_ST14 | D_ST14 | U_ST14 | PLC_ST14_ACTIVE | MUX_S_CH14 |
| ST15 | R_ST15 | D_ST15 | U_ST15 | PLC_ST15_ACTIVE | MUX_S_CH15 |
| ST16 | R_ST16 | D_ST16 | U_ST16 | PLC_ST16_ACTIVE | MUX_S_CH16 |
| Common | R_PULL_STATUS | — | — | +3V3_LOGIC | SIG-S → GPIO27 |

## Conservative PLC input electrical envelope

The bounds deliberately ignore the forward-voltage drops of the indicator LED and PC817 input LED:

| PLC input | Upper-bound current (V / 4.7 kΩ) | Upper-bound resistor power (V² / 4.7 kΩ) |
|---:|---:|---:|
| 24 V | 5.11 mA | 0.123 W |
| 28 V | 5.96 mA | 0.167 W |
| 30 V | 6.38 mA | 0.191 W |

At 30 V, 1206 / 0.25 W is not unconditional approval: confirm the exact part's derated power and continuous working-voltage limits at the actual ambient and PCB conditions. Verify PC817C input current and CTR at worst-case temperature. Recalculate above 30 V.

## Remaining verification gates

1. Match PC817C pinout and footprint to the exact purchased package.
2. Verify LED part, polarity, Vf and operating current.
3. Verify resistor working-voltage limit, derating and temperature rise.
4. Integrate both sheets into the final hierarchical root and connector sheet.
5. Run and archive integrated ERC/netlist/PDF/SVG after root integration.
6. Bench-test all 16 channels and isolation with the actual MUX, harness and PLC states.

No PCB fabrication release is implied by this schedule.


## Mandatory electrical qualification terms and acceptance

The exact selected resistor must pass its continuous **working-voltage rating** and **ambient-temperature derating** checks. The 1206 / 0.25 W entry is a provisional minimum only. Confirm PC817C **CTR** at the actual input current and worst-case temperature. The conservative upper-bound at 30 V is **0.191 W** in a nominal **0.25 W** resistor before derating; this is not an approval by itself. These checks are release blockers.
