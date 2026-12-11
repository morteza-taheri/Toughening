# PLC input capture implementation — next KiCad page

Status: capture-ready electrical contract; reusable native KiCad LED symbol is now available; 16-channel sheet placement and ERC remain pending.

This file turns the frozen PLC input design into a deterministic, reviewable capture schedule. It is deliberately not a substitute for a native schematic or ERC report.

## Repeated channel block

For each station ST01…ST16, place:
- R_STxx: 4.7 kΩ, 1206, minimum nominal rating 0.25 W; validate working-voltage rating and derating against the purchased part.
- D_STxx: red indicator LED, 0805. Anode faces the PLC-active side; LED is in series with R_STxx and the PC817C input LED.
- U_STxx: PC817C, SMD package/footprint pending exact purchased-part confirmation.
- PLC-side series path: PLC_STxx_ACTIVE → R_STxx → D_STxx → U_STxx pin 1; U_STxx pin 2 → PLC_RETURN_0V.
- Logic-side path: U_STxx pin 4 → MUX_S_CHxx; U_STxx pin 3 → GND_LOGIC.

The field-side return PLC_RETURN_0V is isolated. It must not be connected to GND_LOGIC or GND_SENSOR.

## Common logic node (one instance only)

- MUX-S common terminal Z is SIG-S.
- SIG-S → ESP32 GPIO27, configured INPUT.
- R_PULL_STATUS = 4.7 kΩ, 0805, from SIG-S to +3V3_LOGIC.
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

The following bounds deliberately ignore the forward-voltage drops of both the indicator LED and the PC817 input LED, so they overestimate resistor current and dissipation:

| PLC input | Upper-bound current (V / 4.7 kΩ) | Upper-bound resistor power (V² / 4.7 kΩ) |
|---:|---:|---:|
| 24 V | 5.11 mA | 0.123 W |
| 28 V | 5.96 mA | 0.167 W |
| 30 V | 6.38 mA | 0.191 W |

At 30 V, the 0.25 W nominal resistor rating has only 0.059 W margin before ambient-temperature derating and PCB thermal effects. Therefore 1206 / 0.25 W is a provisional minimum, not an unconditional approval: select a specific resistor whose rated power at the actual ambient temperature and PCB conditions exceeds the calculated dissipation, and whose continuous working-voltage rating is adequate. Also verify PC817C input current and CTR at the actual worst-case temperature and selected LED forward voltage. Do not increase the PLC voltage limit beyond 30 V without recalculation.

## KiCad symbol preparation

The shared symbol library now includes `Toughening:LED_INDICATOR`, with anode pin 1, cathode pin 2, and a provisional 0805 LED footprint. The footprint must be checked against the selected LED manufacturer's package drawing before PCB use. The symbol is a capture aid only; it does not imply that the 16-channel native schematic page has been completed.

## KiCad capture checks

1. Every channel must have unique R/D/U references and exactly the nets shown above.
2. Verify PC817 pin numbering against the exact selected package drawing before footprint assignment.
3. The series LED is a visual indicator, not an isolated return path; keep the entire LED/resistor/input-LED chain on the PLC field side.
4. Never join PLC_RETURN_0V to either logic or sensor ground.
5. Place a visible isolation boundary between field-side and logic-side copper.
6. Run netlist export and ERC on the newly captured page; archive both outputs.
7. Bench test all 16 channels: inactive PLC → SIG-S HIGH; active PLC → SIG-S LOW.

## Release blockers

- Exact PC817C SMD manufacturer/package and matching footprint.
- Exact red LED part and forward-current verification.
- Resistor working-voltage/derating confirmation at the actual maximum PLC voltage.
- Native KiCad capture, netlist inspection, ERC, and bench validation.

No PCB fabrication release is implied by this schedule.
