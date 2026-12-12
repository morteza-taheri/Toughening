# Hierarchical Schematic — Sheet and Net Interface Matrix

Status: **hierarchical root includes POWER_MUX_ADDRESS, PLC_INPUTS_A/B, MUX, PRESSURE_INPUTS, TEMPERATURE, logical ESP32, four logical connector pages and STATUS_OUTPUT; physical footprints/contact mapping and bench qualification remain open**.
Active branch: `hardware/complete-hierarchical-design`.

This document defines ownership and cross-sheet interfaces before the root is drawn. It is intended to prevent duplicated connectors, hidden ground bonds, missing nets and dangling labels. The physical connector contact numbers remain TBD until the delivered parts are continuity-tested.

## 1. Planned hierarchy

| Sheet | Owns | Does not own |
|---|---|---|
| ROOT | Project title, hierarchy, top-level sheet instances and global notes | Functional circuitry |
| POWER_MUX_ADDRESS | Re-parented legacy 24 V input, buck modules, fusing and four PC817 MUX-address stages; audit and complete the power-domain design | Full ESP32 module and external field connectors |
| ESP32 | Logical-only GPIO interface block with GPIO16–19, GPIO25, GPIO27, GPIO34/35 and 3V3/GND; physical 30-pin header mapping/footprint still TBD | MUX circuits and external sensor connectors |
| MUX | Three 16:1 CD74HC4067 devices, shared S0–S3, /E low, channel mapping and COM outputs; local decoupling/physical package validation open | 32 pressure connector symbols and 16 PLC optocoupler input loops |
| PRESSURE_INPUTS | Two 12k/10k common-output divider paths, ADC net labels and candidate ratio; clamps/filter/test pads remain open | Physical RJ11 connector symbols; these are owned by CONNECTORS |
| PLC_INPUTS_A | Existing PC817 input channels ST01–ST08 | RJ45 physical connector and power input |
| PLC_INPUTS_B | Existing PC817 input channels ST09–ST16 | RJ45 physical connector and power input |
| STATUS_OUTPUT | SN74HCT14D, MMBT3904LT1G and output PC817C #21; separate MUX-side/GPIO-side 4.7kΩ pull-ups | PLC field inputs or physical connectors |
| TEMPERATURE | Shared DS18B20_DATA bus, one 4.7kΩ pull-up to +3V3_LOGIC and GPIO25 interface; probe ROM-ID/harness checks open | Physical RJ11 probe connectors |
| CONNECTORS | All 20 RJ11 6P4C jacks, two RJ45 8P8C ports and KF300 PLC-return terminal(s); physical pin numbering once verified | Signal conditioning or optocoupler circuitry |

Do not duplicate connector symbols between CONNECTORS and functional sheets. The two existing PLC pages are attached to the new root with stable sheet UUIDs and re-parented symbol instance paths. POWER_MUX_ADDRESS, MUX, PRESSURE_INPUTS, TEMPERATURE, ESP32, STATUS_OUTPUT and four logical connector pages are integrated. KiCad CI run #358: root export, hierarchical netlist mapping and ERC pass with 0 errors and 0 warnings; physical connector mapping and full electrical review remain open.

## 2. Cross-sheet signal ownership

### POWER

| Interface | Net names | Rule |
|---|---|---|
| Input | +24V_IN, GND_LOGIC | Nominal 24 V DC input; connector and polarity protection are TBD |
| Protected input | +24V_PROTECTED | Feeds separately fused converter branches |
| 5 V rail | +5V_SYS | Shared by pressure sensors and all three MUX devices |
| 3.3 V rail | +3V3_LOGIC | ESP32 logic, OneWire pull-up and logic-side optocoupler LEDs |
| Logic return | GND_LOGIC | ESP32 and non-isolated converter return |
| Sensor return | GND_SENSOR | Connects to GND_LOGIC only through the single 0 Ω link R_GND_SENSOR_BOND on POWER_MUX_ADDRESS |
| PLC return | PLC_RETURN_0V | Must remain isolated from both logic and sensor ground |

### ESP32

The ESP32 child sheet currently uses a logical-only symbol. Pin numbers 1–10 are abstract schematic identifiers, not physical DevKit header pins.

| GPIO | Sheet interface net | Destination |
|---:|---|---|
| 16 | ESP32_GPIO16 | PC817 address LED drive for MUX_ADDR_S0 |
| 17 | ESP32_GPIO17 | PC817 address LED drive for MUX_ADDR_S1 |
| 18 | ESP32_GPIO18 | PC817 address LED drive for MUX_ADDR_S2 |
| 19 | ESP32_GPIO19 | PC817 address LED drive for MUX_ADDR_S3 |
| 25 | DS18B20_DATA | Shared upper/lower OneWire bus |
| 27 | STATION_STATUS_GPIO | Output-PC817 transistor collector; active LOW |
| 34 | PRESSURE_UPPER_ADC | Conditioned upper pressure MUX output |
| 35 | PRESSURE_LOWER_ADC | Conditioned lower pressure MUX output |

GPIO34/35 must never be connected directly to a 5 V MUX output. GPIO27 is a digital input, not an ADC input.

### MUX

| MUX group | Inputs | Common output |
|---|---|---|
| U_MUX_UPPER | PRESSURE_UPPER_ST01…ST16, channels 0…15 | MUX_UPPER_OUT |
| U_MUX_LOWER | PRESSURE_LOWER_ST01…ST16, channels 0…15 | MUX_LOWER_OUT |
| U_MUX_STATUS | MUX_S_CH01…MUX_S_CH16, channels 0…15 | STATUS_MUX_COM |

Shared controls: MUX_ADDR_S0…MUX_ADDR_S3. All three MUXes use the same station address. The four PC817 address stages retain the approved emitter-follower topology; do not replace it with the PLC-status open-collector topology.

### PRESSURE_INPUTS

- Connector-side logical nets: PRESSURE_UPPER_ST01…ST16 and PRESSURE_LOWER_ST01…ST16.
- These 32 signals feed the matching upper/lower MUX input channels.
- The two MUX common outputs pass through separate candidate 12.0 kΩ / 10.0 kΩ, 1% divider networks before GPIO34/35.
- +5V_SYS and GND_SENSOR supply the station pressure sensors.
- The candidate divider ratio is 0.4545 nominal; it is not released until actual MUX/sensor/ADC and protection measurements pass.
- PLC_STxx_ACTIVE and PLC_RETURN_0V do not belong on the pressure connector interface.

### PLC_INPUTS_A / PLC_INPUTS_B

- PLC_ST01_ACTIVE…PLC_ST08_ACTIVE and PLC_ST09_ACTIVE…PLC_ST16_ACTIVE enter from the two RJ45 connectors through CONNECTORS.
- PLC_RETURN_0V enters from the separate KF300 terminal and feeds only PC817 input cathodes.
- MUX_S_CH01…MUX_S_CH16 leave the PC817 collectors and connect to U_MUX_STATUS channels.
- PC817 emitters connect to GND_LOGIC.
- U3 COM is named `STATUS_MUX_COM` and has one 4.7 kΩ pull-up to +3V3_LOGIC on the MUX side.
- `STATUS_MUX_COM` feeds the proposed SN74HCT14 + NPN driver + 21st PC817 LED chain.
- The output PC817 transistor collector is a separate net `STATION_STATUS_GPIO`, with its own 4.7 kΩ pull-up to +3V3_LOGIC, and connects to ESP32 GPIO27.
- There must be no direct net continuity between `STATUS_MUX_COM` and `STATION_STATUS_GPIO`. See `STATUS_OUTPUT_INTERFACE.md`.
- No PLC field-return net may cross to GND_LOGIC or GND_SENSOR.

### TEMPERATURE

- One shared net DS18B20_DATA connects GPIO25 to both physical probe connectors.
- One pull-up resistor at the controller/bus root connects DS18B20_DATA to +3V3_LOGIC.
- Both probes use +3V3_LOGIC and GND_LOGIC; fourth RJ11 contacts remain NC/reserved.
- Upper/lower assignment is by fixed DS18B20 ROM IDs in firmware, not enumeration order.

### CONNECTORS

- J_ST01…J_ST16: each pressure RJ11 uses only PRESSURE_UPPER_STxx, PRESSURE_LOWER_STxx, +5V_SYS and GND_SENSOR.
- J_TEMP_UPPER / J_TEMP_LOWER: +3V3_LOGIC, GND_LOGIC, DS18B20_DATA, NC.
- J_I2C_A / J_I2C_B: +3V3_LOGIC, GND_LOGIC, I2C_SDA, I2C_SCL.
- J_PLC_A: PLC_ST01_ACTIVE…PLC_ST08_ACTIVE.
- J_PLC_B: PLC_ST09_ACTIVE…PLC_ST16_ACTIVE.
- KF300 terminal(s): PLC_RETURN_0V only.
- Both RJ45 ports must be marked **PLC 24 V — NOT ETHERNET**.
- Do not assign physical contact numbers or footprints until the exact part and mating-face orientation are confirmed.

## 3. Ground and isolation invariants

1. PLC_RETURN_0V is a separate isolated field-side domain and may connect only to the PC817 input loops and its field connector.
2. GND_SENSOR is the pressure-sensor return and must have exactly one intentional reference bond to GND_LOGIC/ESP32 ADC ground.
3. GND_LOGIC is the ESP32, MUX logic-side and non-isolated converter reference.
4. The non-isolated LM2596 modules do not provide galvanic isolation between their returns.
5. Do not use cable shields, connector shells or mounting hardware as an undocumented signal-ground bond.
6. The KiCad netlist validator must assert that PLC_RETURN_0V has no path to GND_SENSOR or GND_LOGIC.

## 4. Root integration acceptance

- [x] Create a new ROOT schematic; retain the inherited A3 draft unchanged as legacy.
- [x] Add initial child sheet instances for PLC_INPUTS_A and PLC_INPUTS_B with stable UUIDs and unique page numbers.
- [x] Integrate the two existing PLC pages as child sheets without copying their circuits.
- [x] Add POWER_MUX_ADDRESS child page by re-parenting a copy of the legacy power/address draft; legacy original remains unchanged.
- [ ] Audit POWER_MUX_ADDRESS electrical connectivity and complete ESP32, TEMPERATURE and CONNECTORS pages.
- [x] Capture both pressure MUX common-output divider paths; protection/filter parts remain TBD.
- [x] Capture three shared-address 16:1 MUX banks and the complete channel 0–15 to station 01–16 map.
- [ ] Add actual hierarchical pins/global labels so every cross-sheet interface has one intended source and destination.
- [ ] Add physical connector symbols only after pin numbering and footprint are verified.
- [ ] Export the complete root netlist and assert all 32 pressure channels, 16 PLC channels, two temperature probes and power/ground domains.
- [ ] Run full-project ERC; resolve dangling labels through real connections, not blanket exclusions.
- [ ] Export multi-page PDF/SVG and visually inspect page order, title blocks and readability.

No fabrication or PCB release is approved by this matrix.


## Status output interface — captured draft, release checks open

The `STATUS_OUTPUT` child sheet is integrated in the `Toughening-Controller` root. The path is `STATUS_MUX_COM` → SN74HCT14 → MMBT3904LT1G → PC817C #21 → `STATION_STATUS_GPIO`. Root netlist assertions check the distinct nets, component pins, separate 4.7 kΩ pull-ups, and unused HCT14 inputs tied LOW / unused outputs left unconnected. The output PC817 shares GND_LOGIC on both sides, so it is optical signal transfer, not galvanic isolation. Exact part/footprint verification and bench testing remain mandatory.
