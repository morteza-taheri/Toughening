# Hardware Design Baseline

| Field | Value |
|---|---|
| Project | Toughening Machine monitoring |
| Revision | HDB-0.1 |
| Status | Draft baseline for schematic design |
| Scope | ESP32 acquisition motherboard for 16 stations |
| Supply input | Nominal 24 V DC |
| Main controller | ESP32 DevKit V1, 30-pin |
| Stations | 16 |
| Pressure channels | 32 (upper + lower per station) |
| Shared temperatures | 2 × DS18B20 |
| Station-active inputs | 16, PLC PNP sourcing output |
| MUX count | 3 × 16-channel CD74HC4067 modules (selected/available) |

## 1. Functional requirements
1. Measure upper and lower nozzle pressure at all 16 stations.
2. Read one shared upper temperature and one shared lower temperature using DS18B20.
3. Read the active state of each station from the PLC.
4. Send acquired data through the ESP32 firmware/network interface already present in the repository.
5. Provide 20 RJ11 6P4C connectors for pressure, temperature and I²C; use separate RJ45/KF300 interfaces for PLC.
6. Accept nominal 24 V DC at a two-way screw terminal.
7. Generate separate 5 V and 3.3 V rails using two LM2596 buck modules.
8. Provide serviceable protection and clear test points.

## 2. Connector architecture — selected parts

The user-selected connector inventory is (the two RJ11 I²C ports replace the previously planned separate I²C terminal connectors):

| Connector | Quantity | Purpose |
|---|---:|---|
| Right-angle PCB-mount RJ11 6P4C female jack | 20 | 16 pressure stations, 2 DS18B20 probes, 2 spare I²C ports |
| Plastic RJ45 connector | 2 | Sixteen PLC active signals, eight per connector |
| KF300-2Pin screw terminal | TBD | Shared isolated PLC field return; quantity follows field-wiring plan |

### Station pressure jacks — J_ST01…J_ST16

Each RJ11 6P4C connector carries exactly four pressure-sensor conductors:

| Role | Net | Direction |
|---|---|---|
| Upper pressure analog | PRESSURE_UPPER_STxx | Input |
| Lower pressure analog | PRESSURE_LOWER_STxx | Input |
| Pressure sensor supply | +5V_SYS | Output |
| Pressure sensor return | GND_SENSOR | Return |

PLC signals and PLC return are not carried by these RJ11 connectors.

### Shared temperature jacks — J_TEMP_UPPER / J_TEMP_LOWER

Two RJ11 6P4C jacks, one for each DS18B20 probe. Use +3V3_LOGIC, GND_LOGIC, DS18B20_DATA, and one NC/reserved contact. OneWire pull-up is to 3.3 V only, never 5 V.

### Additional four-pin I²C header — J_I2C_HDR

The PCB design also includes a separate four-pin I²C pin header connected to the same 3.3 V I²C bus:

| Header pin | Net / connection |
|---|---|
| +3.3 V | +3V3_LOGIC |
| GND | GND_LOGIC |
| SCL | I2C_SCL — ESP32 GPIO22 |
| SDA | I2C_SDA — ESP32 GPIO21 |

This header is an additional access point alongside the two RJ11 I²C expansion jacks. Keep both I²C signal lines at 3.3 V logic; do not allow connected modules to pull them up to 5 V. Review total pull-up resistance and bus capacitance across all connected ports.

### Spare I²C jacks — J_I2C_A / J_I2C_B

Two RJ11 6P4C jacks reserved for +3V3_LOGIC, GND_LOGIC, I2C_SDA and I2C_SCL. Pull-up aggregation and cable capacitance must be reviewed before use.

### PLC signal jacks — J_PLC_A / J_PLC_B

Two RJ45 connectors carry PLC_ST01_ACTIVE…PLC_ST08_ACTIVE and PLC_ST09_ACTIVE…PLC_ST16_ACTIVE respectively. The connectors carry industrial PLC signals (nominal +24 V active, potentially 28–30 V), not Ethernet. Mark both ports **PLC 24 V — NOT ETHERNET**. Verify the exact connector voltage/current ratings, insulation and cable suitability before use.

### PLC common return — KF300-2Pin

The common isolated PLC return PLC_RETURN_0V uses a separate KF300-2Pin screw-terminal arrangement. Exact terminal quantity remains TBD until the field wiring plan is finalized. Keep PLC_RETURN_0V isolated from GND_SENSOR and GND_LOGIC; it must connect only to the PC817 input side.

Physical contact numbering, jack orientation, mating-face/PCB-side views, cable color map, exact footprints and harness continuity remain unresolved until the actual parts are inspected and tested. Do not assign physical pin numbers from generic RJ11/RJ45 conventions.

## 3. Pressure sensor interface
- Sensor supply: +5 V.
- Analog output: nominal 0.5–4.5 V for 0–4 bar.
- Required displayed resolution: 0.1 bar.
- 32 sensor outputs are routed to two 16:1 analog muxes, one mux per nozzle side.
- Each mux output is conditioned for the ESP32 ADC input. The current firmware reconstructs sensor-side voltage using a nominal 5.0/3.3 scale factor; the actual resistor ratio must be measured and represented accurately in firmware/calibration.
- Analog input protection must be designed for normal sensor range, cable transients, miswiring, and power sequencing. BAT54S is the stocked diode variant; its actual internal diode topology must be respected and is not automatically interchangeable with BAT54C/BAT54A.

## 4. PLC station-active interface
PLC signal behavior confirmed by the user:
- Station active: sourcing output presents approximately +24 V.
- Station inactive: output is approximately 0 V.

The field input is therefore treated as PNP / active-high on the 24 V side. Each station signal receives its own PC817 isolation channel. The isolated logic-side output is intended to be active-low, matching the firmware's station-active convention (digitalRead of the status input equals LOW).

The 16 isolated outputs are selected by the third 16:1 mux. The optocoupler barrier must remain intact: do not join PLC_RETURN_0V to ESP32_GND.

The exact series resistor, indicator LED connection, PC817 CTR margin, output pull-up, and mux common-output circuit must be calculated and documented in the schematic before release.

## 5. Shared temperature interface
- Two DS18B20 devices share one three-wire OneWire bus.
- Firmware currently proposes GPIO25 for DATA and a 4.7 kΩ pull-up to 3.3 V.
- Each probe uses one RJ11 6P4C jack with +3V3_LOGIC, GND_LOGIC, DS18B20_DATA and one NC/reserved contact; the OneWire pull-up is 3.3 V only. Exact physical contact numbers remain TBD.
- Each sensor must have a fixed ROM assignment (upper/lower); discovery order must not determine roles.
- Use normal powered mode, not parasite power.

## 6. Power architecture
- 24 V input through the main fuse.
- One LM2596 module adjusted to +5 V.
- One LM2596 module adjusted to +3.3 V.
- The 5 V rail supplies pressure sensors and, only if the final mux/interface design requires it, the mux analog section.
- The 3.3 V rail supplies ESP32 logic and DS18B20 bus pull-up, subject to final current budget.
- The external 3.3 V rail must not back-feed the DevKit regulator or USB VBUS. Define the power-injection point and USB service procedure in the schematic.
- Fuse ratings, rail current budgets, reverse-polarity protection, input transient protection, and thermal performance remain open until load/current data are recorded.

## 7. User-provided available parts
The user's supplied inventory list is treated as available stock. The BOM document records quantities and flags design checks; flags do not mean the parts are unavailable.


## 8. Controlled architecture decisions and document authority

The binding user-approved choices, superseded alternatives, and open verification gates are recorded in `hardware/design/ARCHITECTURE_DECISIONS.md`. In case of conflicting older notes, follow that decision register and the detailed sheet specifications it references. Do not silently revive superseded 6P6C station wiring or separate I²C terminal blocks.

Current selected connector arrangement:
- 20 right-angle RJ11 6P4C jacks: 16 pressure, 2 DS18B20, 2 I²C expansion.
- Two RJ45 ports for 16 PLC active signals (eight per port), explicitly marked **PLC 24 V — NOT ETHERNET**.
- Separate KF300-2Pin terminal(s) for isolated PLC_RETURN_0V; quantity remains TBD.
- Physical contact numbering, connector orientation and footprints remain TBD pending inspection/continuity testing of actual parts.

Implementation evidence and remaining release gates are maintained in `hardware/design/OPEN_ITEMS.md`. The PLC capture is implemented on two native sheets and automated checks passed on the recorded CI commit, but full hierarchical integration and physical validation remain open.
