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
5. Provide 16 six-contact station connectors.
6. Accept nominal 24 V DC at a two-way screw terminal.
7. Generate separate 5 V and 3.3 V rails using two LM2596 buck modules.
8. Provide serviceable protection and clear test points.

## 2. Station connector — 6P6C

Each station uses one six-contact connector (J_ST01…J_ST16). The six electrical roles are fixed, but **physical contact numbering is intentionally unresolved** until the exact jack part, mating-face/PCB-side drawings and harness continuity are verified.

| Electrical role | Net for station xx | Direction at motherboard | Notes |
|---|---|---|---|
| Upper nozzle pressure | PRESSURE_UPPER_STxx | Input | 0.5–4.5 V nominal sensor output |
| Lower nozzle pressure | PRESSURE_LOWER_STxx | Input | 0.5–4.5 V nominal sensor output |
| Sensor supply | +5V_SYS | Output | Supplies both pressure sensors |
| Sensor return | GND_SENSOR | Return | Pressure sensor 0 V; intentional single-point bond to ESP32 ADC reference must be shown in the analog/power design |
| PLC station active | PLC_STxx_ACTIVE | Input | PNP sourcing output: approximately +24 V active and approximately 0 V inactive; feeds only the isolated PC817 field-side circuit |
| PLC field return | PLC_RETURN_0V | Return | Dedicated PLC-loop return; isolated from GND_SENSOR and GND_LOGIC |

Do not treat any proposed contact-number table as a released pinout. Do not infer pin 1 from a front-view photograph. Before harness production, record the exact connector manufacturer/part number, mating-face and solder-side views, pin-1 marker, viewing convention, cable color map and end-to-end continuity results in CONNECTORS_SHEET_SPEC.md.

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
- Each probe connector is 3-pin: supply, DATA, GND; the exact connector pinout must be labeled on the PCB and harness.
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
