# Toughening Hardware — Architecture Decision Register

Status: **controlled baseline for the hierarchical hardware completion branch; selected architecture is recorded, implementation and verification are tracked separately.**
Branch: `hardware/complete-hierarchical-design`
Last consolidated: 2026-12-12

This register preserves user-approved design decisions and explicitly marks superseded approaches. It is intended to prevent accidental regressions while the KiCad project is rebuilt. A selected decision is not automatically proof of electrical safety, exact footprint correctness or fabrication readiness.

## 1. Binding functional architecture

- Controller: ESP32 DevKit V1, 30-pin variant; exact board vendor/revision and physical pinout still require verification.
- Stations: 16.
- Pressure: two sensors per station (upper and lower), 32 analog channels total.
- Shared temperature: two DS18B20 probes, upper and lower.
- Station-active status: 16 PNP PLC signals, nominal +24 V active; previously reported field voltage may reach 28–30 V.
- Data transport: retain the existing ESP32 Wi-Fi / PC-side application architecture; hardware rebuild does not imply a redesign of the PC application.
- MUX count: three 16:1 devices/modules — upper pressure, lower pressure and PLC station status. The phrase “two pressure MUXes” refers only to the analog pressure paths, not the total count.
- MUX target: CD74HC4067-class modules at +5V_SYS. Verify actual IC marking, VCC range, enable handling, decoupling and guaranteed input thresholds before release.

## 2. Connector decisions — final selected families and quantities

| Connector family | Quantity | Assigned purpose |
|---|---:|---|
| Right-angle PCB-mount RJ11 6P4C female jack | 20 | 16 pressure station ports + 2 temperature ports + 2 spare I²C ports |
| Plastic RJ45 connector | 2 | 16 PLC active signals, eight per connector |
| KF300-2Pin screw terminal | TBD | Separate common PLC_RETURN_0V field return |
| Two-way power screw terminal | 1 | Nominal 24 V DC board input |

Product references selected by the user:
- RJ11 6P4C right-angle PCB jack: https://jahan-electronic.ir/product/سوکت-تلفنی-روبوردی-6p4c-رایت
- Plastic RJ45 connector: https://eshop.eca.ir/کانکتور-فیش-شبکه-و-تلفن/994-کانکتور-شبکه-rj45-پلاستیکی.html
- KF300-2Pin terminal: https://eshop.eca.ir/ترمینال-پیچی-و-کشویی/380-ترمینال-پیچی-مدل-kf300-2pin-رنگ-آبی.html

These are selected product classes/references, not yet verified manufacturer part numbers or PCB footprints. The exact mating-face orientation, contact numbering, solder-tail pattern, mechanical dimensions, electrical ratings and cable map must be confirmed from the actual delivered parts and continuity testing. Never infer contact numbers from generic RJ11/RJ45 conventions.

### 2.1 Pressure station RJ11 — J_ST01…J_ST16

Each 6P4C jack uses exactly four logical conductors:
1. PRESSURE_UPPER_STxx — upper nozzle pressure analog signal.
2. PRESSURE_LOWER_STxx — lower nozzle pressure analog signal.
3. +5V_SYS — supply for the two pressure sensors at that station.
4. GND_SENSOR — pressure sensor return.

The two pressure analog signals, +5V_SYS and GND_SENSOR are the only station pressure harness roles. PLC active and PLC return are not carried on these jacks. Verify the combined sensor current against jack and cable contact ratings.

### 2.2 Temperature RJ11 — J_TEMP_UPPER / J_TEMP_LOWER

Two 6P4C jacks, one for each DS18B20 probe. Logical allocation:
- +3V3_LOGIC;
- GND_LOGIC;
- DS18B20_DATA;
- one NC/reserved contact.

The probes are powered three-wire devices. The OneWire pull-up is to +3V3_LOGIC only, never 5 V. Both probes share the logical bus/GPIO25, with fixed ROM identity mapping for upper and lower; do not rely on discovery order. Confirm probe pinout and wire colors electrically.

### 2.3 Spare I²C RJ11 — J_I2C_A / J_I2C_B

Two further 6P4C jacks reserved for future I²C expansion:
- +3V3_LOGIC;
- GND_LOGIC;
- I2C_SDA;
- I2C_SCL.

These jacks **replace** the previously planned separate I²C terminal connectors. No duplicate I²C terminal blocks should remain in BOM or schematic. Pull-up aggregation and cable capacitance must be calculated before connecting devices; keep the bus at 3.3 V unless level shifting is deliberately designed.

### 2.4 PLC RJ45 — J_PLC_A / J_PLC_B

- J_PLC_A: PLC_ST01_ACTIVE through PLC_ST08_ACTIVE.
- J_PLC_B: PLC_ST09_ACTIVE through PLC_ST16_ACTIVE.
- One PLC active signal per assigned contact; physical contact numbering remains TBD until the exact part/cable convention is inspected.
- Both ports must be conspicuously marked **PLC 24 V — NOT ETHERNET** on PCB silkscreen and in user documentation.
- These are industrial PLC I/O connectors, not Ethernet. Never connect to a switch, PC or network device.
- PLC_RETURN_0V is not carried through either RJ45 port; it uses separate KF300 terminal(s).

### 2.5 PLC return — KF300-2Pin

The common PLC field return is named PLC_RETURN_0V and is routed through separate KF300-2Pin screw terminal(s). The required terminal quantity is not fixed until cabinet/field wiring is finalized. Do not guess the quantity or terminal pin assignment.

## 3. Ground domains and isolation

Three distinct net names are mandatory:
- GND_LOGIC: ESP32 and PC817 output-side reference.
- GND_SENSOR: pressure sensor return / analog reference.
- PLC_RETURN_0V: isolated PLC field-side return.

The two LM2596 modules are non-isolated; their 0 V references share the logic reference. GND_SENSOR is connected to GND_LOGIC/ESP32 ADC reference through exactly one explicit 0 Ω link, R_GND_SENSOR_BOND, on POWER_MUX_ADDRESS. Do not add a second sensor/logic bond. PLC_RETURN_0V must remain isolated through the PC817 input barriers and must not be bonded to GND_LOGIC or GND_SENSOR, including through connector contacts or cable shields. Chassis/shield treatment is a separate engineering decision and remains open.

## 4. PLC station-active input circuit — frozen topology

For each of 16 stations, preserve the user-tested series path:
- PLC_STxx_ACTIVE (+24 V active) → 4.7 kΩ series resistor → red indicator LED → PC817C pin 1 (anode).
- PC817C pin 2 (cathode) → PLC_RETURN_0V.
- PC817C pin 4 (collector) → MUX_S_CHxx.
- PC817C pin 3 (emitter) → GND_LOGIC.

Status MUX common output — revised 2026-12-12:
- U_MUX_STATUS COM is the MUX-side net STATUS_MUX_COM, pulled up to +3V3_LOGIC by R_STATUS_MUX_PU = 4.7 kΩ.
- STATUS_MUX_COM → SN74HCT14 gate 1 input; HCT14 runs from +5V_SYS with local 100 nF bypass.
- HCT14 output → R_STATUS_BASE 2.2 kΩ → MMBT3904LT1G base (pin 1); R_STATUS_BE 100 kΩ from base to emitter.
- MMBT3904LT1G emitter pin 2 → GND_LOGIC; collector pin 3 → PC817C #21 LED cathode.
- +5V_SYS → R_STATUS_LED 560 Ω → PC817C #21 LED anode.
- PC817C #21 transistor emitter pin 3 → GND_LOGIC; collector pin 4 → STATION_STATUS_GPIO.
- STATION_STATUS_GPIO → R_STATUS_GPIO_PU 4.7 kΩ → +3V3_LOGIC; ESP32 GPIO27 remains INPUT.
- Active PLC station → U3 COM LOW → HCT14 HIGH → NPN ON → PC817 LED ON → GPIO27 LOW. Inactive → GPIO27 HIGH.
- No direct U3 COM-to-GPIO27 copper connection and no +5 V pull-up on GPIO27.

Series resistor value remains 4.7 kΩ. Package/rating is not frozen: prefer a part rated at least 0.5 W at the actual operating temperature. A 0.25 W 1206 is acceptable only if its exact datasheet, board thermal conditions and measured temperature prove adequate derated margin. For an illustrative 30 V input, 2.6 V combined red-LED + PC817-LED drop and −5% resistor (4.465 kΩ), current is about 6.14 mA and resistor dissipation about 0.168 W per channel (about 2.69 W for 16 channels). This is not a guaranteed worst case until actual LED drops and maximum PLC voltage are measured; also check resistor working-voltage rating. Verify PC817 CTR/current, red LED rating and thermal margin before release.

The 16 PLC channels are distinct from the four MUX address optocoupler stages.

## 5. MUX address interface — previously approved topology

Four PC817 channels drive S0…S3 as emitter followers:
- PC817 pin 4 collector → +5V_SYS.
- PC817 pin 3 emitter → corresponding MUX address input.
- 10 kΩ pull-down from each emitter/address node to GND_LOGIC.
- LED side: +3V3_LOGIC through 300 Ω to PC817 pin 1; pin 2 cathode to ESP32 GPIO.
- GPIO LOW illuminates the LED and produces address HIGH; GPIO HIGH turns it off and the 10 kΩ pull-down produces LOW.
- Preserve the firmware inversion setting associated with this active-low LED drive.

This is separate from the 16 conventional open-collector PLC status channels. Do not silently replace this agreed topology. Bench acceptance must verify address HIGH at every mux input exceeds the exact selected IC's guaranteed VIH at the measured maximum +5V_SYS, with margin. A nominal 3.5 V target alone is insufficient if the HC device supply rises above 5.0 V.

## 6. Pressure sensor and analog acquisition decisions

- Pressure sensor supply: +5V_SYS.
- Nominal output: 0.5–4.5 V for 0–4 bar.
- Machine operating range discussed: approximately 0.7–2 bar; target display resolution 0.1 bar.
- Two analog mux banks: upper and lower, each 16:1.
- ESP32 ADC destinations: GPIO34 (upper) and GPIO35 (lower), subject to exact DevKit verification.
- 5 V sensor output must never reach ESP32 ADC directly. Use a calculated divider and valid protection/clamp topology.
- Preferred low-component-count capture candidate: two fixed common-output dividers, one after each pressure MUX. Candidate values are 12.0 kΩ upper and 10.0 kΩ lower, 1% each (nominal ratio 0.4545; 4.5 V maps to 2.045 V and 5.25 V maps to 2.386 V). This is an engineering candidate, not a released BOM selection; verify actual maximum sensor/MUX output, ADC limits, source impedance, clamp leakage, MUX settling and fault behavior.
- **Confirmed firmware mismatch:** `firmware/src/sensor_acquisition.cpp::reconstructMuxVoltage()` currently multiplies ADC voltage by 5.0/3.3 ≈ 1.515. The 12 kΩ / 10 kΩ divider candidate has an ideal inverse ratio of 2.2. For example, a 4.5 V sensor output becomes approximately 2.045 V at the ADC, but current firmware reconstructs approximately 3.10 V (about −31% error). Do not treat the current firmware as calibrated for this divider. Before release, either change and re-qualify the analog divider or update firmware using the measured divider ratio plus ESP32 ADC calibration, with unit tests and multi-point bench validation. No firmware change is authorized by this hardware decision register.
- The two 10 kΩ trimmers are not the default production divider; fixed precision resistors are preferred.
- BAT54S must be wired according to its actual pinout/topology; do not assume it is interchangeable with BAT54C/BAT54A.
- Firmware's mux settling delay and sample count are assumptions until tested with actual source impedance, cable, mux, divider and ADC attenuation.

## 7. Temperature and firmware interface

- Two shared DS18B20 probes: upper and lower.
- One shared OneWire DATA bus on proposed GPIO25, pulled up to +3V3_LOGIC.
- Use powered three-wire mode, not parasite power.
- Assign upper/lower by fixed ROM IDs after reading actual probes; current zero ROM placeholders must be commissioned.
- Existing firmware/PC application architecture remains in place; hardware pin map must stay synchronized with `firmware/src/sensor_acquisition.h`.

## 8. Power architecture — selected direction, calculations pending

- Board input: nominal 24 V DC.
- Two LM2596 buck modules: one adjusted to +5V_SYS and one to +3V3_LOGIC.
- +5V_SYS supplies the pressure sensors and the three MUX modules (subject to final load/noise verification).
- +3V3_LOGIC supplies ESP32 logic and DS18B20 pull-up.
- External 3.3 V regulation is required; do not rely on the DevKit onboard regulator for total system load.
- Define exact DevKit 3V3 injection and USB programming/service procedure to avoid regulator contention/back-feed.
- LM2596 modules are non-isolated; shared 0 V reference strategy must be explicit.
- Fuse values, current budget, thermal capacity, reverse-polarity protection, transient protection and power sequencing remain open. Do not guess fuse ratings.

## 9. Superseded decisions — do not revive without explicit approval

| Superseded approach | Current binding decision |
|---|---|
| RJ11 6P6C / six-conductor station harness | RJ11 6P4C, four used conductors for pressure only |
| PLC active/status mixed into station pressure RJ11 | PLC active signals on two separate RJ45 connectors |
| PLC return carried with pressure/sensor ground | Separate KF300 terminal(s), isolated PLC_RETURN_0V |
| Separate I²C terminal connectors | Two spare RJ11 6P4C ports replace them |
| Only two MUX devices total | Three MUX devices total: two pressure + one status |
| PLC logic active-high at ESP32 | PC817 output is active-low; LOW means station active |
| Internal GPIO27 pull-up as sole bias | One external 4.7 kΩ pull-up at SIG-S; GPIO27 INPUT |
| Treat 1206 / 0.25 W resistor as automatically approved | Provisional minimum; verify exact part's derating and working voltage |
| Assign RJ connector pins from generic convention | Wait for exact physical part and continuity mapping |

## 10. Implementation evidence and remaining gates

Implemented:
- Two native PLC KiCad pages exist for ST01–ST08 and ST09–ST16.
- The latest observed KiCad CI on commit `b5b337b60405c86975a83cc88b6a52a64f1d4045` passed canonical channel mapping, connector contract, PLC resistor/optocoupler pin-to-net diagnostics, and netlist/ERC/PDF/SVG export workflow.

Still open:
- Integrate PLC pages and all other functional sheets into a hierarchical root.
- Capture POWER, ESP32, MUX, PRESSURE_INPUTS, TEMPERATURE and CONNECTORS pages.
- Ensure the pressure RJ11 contract remains four conductors only; PLC active and PLC return remain on separate RJ45/KF300 interfaces.
- Verify exact connector contact numbers, footprints, mechanical dimensions, cable ratings and cable map from delivered parts.
- Verify exact MUX IC markings, supply thresholds, address-stage margins and enable/decoupling.
- Calculate pressure divider/protection and synchronize firmware scale.
- Verify power budget, regulator thermals, fuse values and USB/back-feed behavior.
- Verify PC817/LED exact package, resistor derating, creepage/clearance and isolation construction.
- Run integrated ERC and netlist contract checks; inspect all PDFs/SVGs.
- Complete PCB DRC and documented bench tests before fabrication review.

No Gerber/drill or PCB fabrication release is approved until all release gates in `hardware/design/OPEN_ITEMS.md` are closed with evidence.

## 11. Document authority

- This file: binding decision register, including superseded choices.
- `hardware/design/HARDWARE_BASELINE.md`: high-level system baseline.
- `hardware/design/CONNECTORS_SHEET_SPEC.md`: connector-by-connector logical and physical verification requirements.
- `hardware/design/PLC_INPUTS_SHEET_SPEC.md`: frozen PLC electrical topology and native capture status.
- `hardware/design/OPEN_ITEMS.md`: unresolved engineering work, bench validation and release gate.
- `hardware/kicad/REBUILD_BASELINE.md`: KiCad sheet hierarchy and rebuild workflow.
- `hardware/design/HIERARCHY_INTERFACE_MATRIX.md`: sheet ownership, cross-sheet net contract and root integration acceptance.
- `hardware/bom/BOM.md`: stock and component planning list.

When a decision changes, update this register and all affected detailed specs/BOM/schematic in the same work sequence. Preserve superseded decisions in the table rather than silently deleting design history.


## 8. Hierarchical capture and validation status (2026-12-12)

The current root project includes POWER_MUX_ADDRESS, MUX, PRESSURE_INPUTS, TEMPERATURE, logical ESP32 I/O, both PLC input banks and four logical connector pages. The integrated KiCad root now also includes the STATUS_OUTPUT sheet. The current root-netlist contract validates all 48 MUX inputs, the 16-station channel map, pressure dividers, DS18B20 pull-up, ESP32 GPIO allocation, single 0 Ω ground-reference link, all abstract connector contacts and the HCT14D/NPN/PC817 #21 status path. This is schematic-level validation only; physical pin numbering, footprints, ratings, bench measurements and PCB DRC remain mandatory before release.


## Status MUX output stage — user-confirmed requirement (2026-12-12)

The status MUX common output must not connect directly to ESP32 GPIO27. The user explicitly requires an additional optocoupler between U3 COM and a digital ESP32 input. Preserve the 16 existing PLC-input PC817s and add one output PC817, for 21 PC817 devices total in the current design.

The current candidate signal chain is:

`16 × PLC PC817 → U_MUX_STATUS / U3 COM → SN74HCT14D Schmitt inverter → MMBT3904LT1G NPN low-side LED driver → PC817 #21 LED → PC817 #21 transistor → ESP32 GPIO27`.

Required polarity: selected PLC station active → U3 COM LOW → HCT14 output HIGH → NPN ON → output PC817 LED ON → GPIO27 LOW. Inactive → GPIO27 HIGH.

Candidate values: 4.7 kΩ MUX-COM pull-up to +3V3_LOGIC; SN74HCT14D powered from +5V_SYS with 100 nF bypass; 2.2 kΩ NPN base resistor; 100 kΩ base-emitter default-OFF resistor; 560 Ω output PC817 LED resistor; output PC817 transistor collector to GPIO27, emitter to GND_LOGIC; separate 4.7 kΩ GPIO27 pull-up to +3V3_LOGIC. Values and exact parts remain provisional pending datasheet, schematic and bench checks. The previous PNP high-side driver idea is withdrawn because U3 COM HIGH is only the 3.3 V pull-up level and cannot reliably turn off a PNP with a +5 V emitter.

The onsemi MMBT3904LT1G SOT-23 pin map is 1=BASE, 2=EMITTER, 3=COLLECTOR (datasheet: https://www.onsemi.com/download/data-sheet/pdf/mmbt3904lt1-d.pdf). The output optocoupler provides optical signal transfer but not a galvanic barrier in the present shared-GND_LOGIC architecture. True galvanic isolation would require a separate isolated supply/return on the ESP32 side and no conductive bridge.

The hierarchy now includes the `STATUS_OUTPUT` sheet. The root netlist contract checks the complete HCT14/NPN/PC817 #21 chain, distinct `STATUS_MUX_COM` and `STATION_STATUS_GPIO` nets, the two independent pull-ups, and unused HCT14 gates. This is still a draft capture: exact procurement grade, PCB footprint, visual review, bench behavior and electrical margin remain open. Detailed design: `STATUS_OUTPUT_INTERFACE.md`.


## Regulator input compatibility addendum (2026-12-12)

A later MP1584EN proposal was evaluated against the identified Siemens SITOP PSE202U 6EP1961-3BA21 supply. Its derived normal output envelope is approximately 23.5–28.3 V at J1. MPS specifies MP1584 recommended operating VIN as 4.5–28 V and absolute maximum as 30 V; therefore MP1584EN is **not approved for direct J1 connection** (the planning maximum exceeds recommended operation, and absolute maximum is not a transient design limit). MPS also marks MP1584 as not recommended for new designs. Keep the two ECA LM2596 modules as the current documented baseline candidate pending inspection and qualification; their seller-advertised 5–35 V input range is not proof of transient immunity or continuous thermal capability. See `hardware/design/REGULATOR_INPUT_COMPATIBILITY_AUDIT.md`. Do not silently replace the baseline with MP1584 or release the power stage until J1 transients and actual module components are verified.

## 12. User-selected ESP32 auxiliary GPIO and I²C header — 2026-12-15

The user has selected the following ESP32 DevKit V1 pins and reports that the PCB design has been updated accordingly. These assignments are now the hardware pin-allocation baseline; they do not imply that firmware support or electrical validation is complete.

| Interface | Signal | GPIO | Direction |
|---|---|---:|---|
| Digital input 1 | DI1 | 32 | Input |
| Digital input 2 | DI2 | 33 | Input |
| Digital input 3 | DI3 | 36 | Input-only; external bias required as needed |
| Digital output 1 | DO1 | 13 | Output |
| Digital output 2 | DO2 | 14 | Output |
| Digital output 3 | DO3 | 26 | Output |
| I²C data | SDA | 21 | Bidirectional/open-drain |
| I²C clock | SCL | 22 | Bidirectional/open-drain |

The selected four-pin I²C header order is **+3V3_LOGIC, GND_LOGIC, SCL (GPIO22), SDA (GPIO21)**. This pin order is part of the user-selected PCB interface and must remain consistent across the schematic, silkscreen, connector/harness documentation and firmware configuration.

Constraints and follow-up:
- GPIO36 is input-only and has no internal pull-up/pull-down; provide external bias or a push-pull upstream signal with defined inactive state.
- DI pins are 3.3 V logic only. Any 24 V PLC/industrial signal needs a separately rated input-conditioning/isolation circuit.
- DO pins are logic outputs, not load drivers. Use rated transistor/MOSFET/relay-driver circuitry and define safe reset states; do not drive coils or field loads directly from ESP32 pins.
- I²C pull-ups must terminate at +3V3_LOGIC, never +5V_SYS. Validate aggregate pull-up resistance, bus capacitance and cable length for the intended peripherals.
- Existing firmware LED choices include GPIO13, GPIO14 and GPIO26. These pins must be removed from the LED allow-list or protected by an exclusive pin-ownership mechanism before DO1–DO3 are enabled in firmware.
- Firmware DI/DO/I²C support, schematic-to-PCB netlist correspondence, GPIO boot behavior and physical bench validation remain separate implementation/release gates.
