> **ProtoFlow review notice (2026-12-16):** This specification describes the earlier hierarchical connector design and is not proof of the current ProtoFlow PCB footprint. The current ProtoFlow board uses 4P4C footprints for ST1…ST16 and the two DS18B20 ports, while the user-selected station interface is 6P4C. That mismatch is a fabrication blocker; use `hardware/design/PROTOFLOW_ELECTRICAL_REVIEW_2026-12-16.md` as the current review record. Do not release the current 4P4C footprint as a 6P4C-compatible design.

# CONNECTORS Sheet Capture Specification

Status: **four logical connector child pages are captured and included in the root netlist; exact manufacturer drawings, physical contact numbering, footprints, orientation and field validation remain open**.

## Selected connector inventory

| Connector | Quantity | Purpose |
|---|---:|---|
| Right-angle PCB-mount RJ11 6P4C female jack | 20 | 16 station pressure-sensor harnesses; 2 shared temperature probes; 2 spare I²C bus ports |
| Plastic RJ45 plug/connector | 2 | 16 isolated PLC station-active inputs, eight per connector |
| KF300-2Pin screw terminal, blue | TBD | PLC common field return / other explicitly documented two-wire screw-terminal interfaces |

The user-selected product references are:
- RJ11 6P4C right-angle PCB jack: https://jahan-electronic.ir/product/سوکت-تلفنی-روبوردی-6p4c-رایت
- Plastic RJ45 connector: https://eshop.eca.ir/کانکتور-فیش-شبکه-و-تلفن/994-کانکتور-شبکه-rj45-پلاستیکی.html
- KF300-2Pin terminal: https://eshop.eca.ir/ترمینال-پیچی-و-کشویی/380-ترمینال-پیچی-مدل-kf300-2pin-رنگ-آبی.html

Treat these as selected product classes, not verified manufacturer part numbers or complete footprint drawings. The ECA product pages currently advertise the plastic RJ45 as 8P8C, 0.1-inch pin pitch, maximum 125 V AC/DC and 1.5 A per contact, operating temperature −40 to +85 °C; these are vendor-listed values, not a substitute for a manufacturer datasheet or confirmation that the delivered part matches the listing. The KF300-2Pin page advertises 5.0 mm pitch, 300 V AC, 16 A, AWG 14–22, −30 to +120 °C and PBT UL94V-0; the seller separately notes that the 16 A rating has not been practically tested. Confirm dimensions, contact numbering, solder-tail pattern, ratings and availability from the delivered parts before PCB footprint release.

## 1. Sixteen station pressure connectors — RJ11 6P4C

Use J_ST01…J_ST16, one right-angle PCB-mount 6P4C jack per station. Four electrical contacts are used:

| Electrical role | Net | Direction |
|---|---|---|
| Upper pressure output | PRESSURE_UPPER_STxx | Input |
| Lower pressure output | PRESSURE_LOWER_STxx | Input |
| Sensor supply | +5V_SYS | Output |
| Sensor return | GND_SENSOR | Return |

These four contacts serve the two pressure sensors at each station. The separate PLC active signal and PLC field return are **not** carried in this RJ11 cable; they use the two RJ45 connectors and KF300 common-return terminal arrangement below.

Do not assign physical contact numbers until the exact jack drawing and mating-face/PCB-side views are checked. Record pin-1 marker, viewing convention, cable conductor colors and continuity results after receiving the actual jack and harness.

Verify that the +5V_SYS contact and cable conductor can safely carry the combined current of both pressure sensors at one station, including startup/fault margin. Verify analog signal conductor resistance, noise pickup, cable length and connector retention.

## 2. Shared temperature probe connectors — RJ11 6P4C

Use J_TEMP_UPPER and J_TEMP_LOWER, two 6P4C jacks, one per DS18B20 probe.

The DS18B20 interface is a three-wire powered bus:
- +3V3_LOGIC — probe supply;
- GND_LOGIC — probe return;
- DS18B20_DATA — shared OneWire data bus, pulled up to +3V3_LOGIC on the controller;
- fourth contact — reserved / NC; do not connect it to +5 V or another signal without a documented redesign.

Do **not** pull the OneWire data line up to +5 V. Verify the actual DS18B20 probe pinout and cable colors by datasheet or continuity measurement; never infer pinout from wire color. The two probes share GPIO25 / DS18B20_DATA logically, but each has its own physical connector. Firmware ROM identity maps upper and lower probes.

## 3. Spare I²C connectors — RJ11 6P4C

Use J_I2C_A and J_I2C_B, two 6P4C jacks for future I²C expansion. These RJ11 jacks replace the previously planned separate I²C terminal connectors; do not retain duplicate I²C terminal blocks in the BOM or schematic. Four contacts are logically allocated:
- +3V3_LOGIC;
- GND_LOGIC;
- I2C_SDA;
- I2C_SCL.

These ports are reserved expansion interfaces, not currently populated functional peripherals. Define one bus, its pull-up strategy and allowed cable length before use. Do not fit duplicate pull-ups blindly; calculate the combined parallel pull-up resistance when both ports or multiple devices are connected. Keep I²C voltage at 3.3 V unless a level-shifting design is added.

## 4. PLC station-active connectors — two RJ45 connectors

Use J_PLC_A and J_PLC_B, two 8-contact RJ45 connectors. Allocate eight station-active signals to each connector:
- J_PLC_A: PLC_ST01_ACTIVE through PLC_ST08_ACTIVE;
- J_PLC_B: PLC_ST09_ACTIVE through PLC_ST16_ACTIVE.

The PLC field return is a separate common conductor connected through the KF300-2Pin screw-terminal interface, not through the RJ45 signal contacts. The exact terminal quantity and which terminal position is used for PLC 0 V versus field return must be fixed in the schematic once the field wiring arrangement is confirmed. Do not connect this return to GND_SENSOR or GND_LOGIC.

Each RJ45 contact carries one PLC PNP station signal (nominal +24 V active, potentially up to the previously reported 28–30 V). The linked ECA listing advertises 125 V AC/DC maximum and 1.5 A per contact for its 8P8C connector, with 0.1-inch pin pitch and −40 to +85 °C operating temperature. Treat these as seller-listed ratings only; verify the actual delivered part, PCB solder-tail dimensions, cable suitability, insulation and risk of accidental connection to Ethernet equipment. The planned 24–30 V PLC input and optocoupler LED current are below those advertised electrical maxima, but this alone does not establish creepage, surge immunity or suitability for the installation environment. Mark these ports prominently **PLC 24 V — NOT ETHERNET** on silkscreen and in documentation. Do not connect them to an Ethernet switch, PC or network device.

The two RJ45 connectors carry only the 16 active signals. The isolated PC817 input loops use the separate PLC_RETURN_0V terminal arrangement. Maintain the optocoupler isolation barrier.

## 5. KF300-2Pin screw terminal

Use the selected blue KF300-2Pin terminal for the documented common PLC field-return interface and any other two-wire screw-terminal function only when explicitly assigned in the schematic. The current intended role is a shared PLC 0 V / PLC_RETURN_0V connection for the 16 field-side optocoupler input loops.

Do not use this terminal to bond PLC_RETURN_0V to GND_SENSOR or GND_LOGIC. Confirm whether one or more terminal blocks are needed from the physical field wiring plan; quantity remains TBD rather than guessed. The linked ECA listing advertises 5.0 mm pitch, 300 V AC, 16 A, AWG 14–22 and −30 to +120 °C. The seller states that the 16 A rating is nominal and has not been practically tested. Confirm actual wire range, current rating, pitch, pin numbering and footprint from the delivered part; do not design the PLC return around the headline 16 A value.

## Net naming and cross-sheet rules

- Pressure jacks: PRESSURE_UPPER_STxx, PRESSURE_LOWER_STxx, +5V_SYS, GND_SENSOR.
- Temperature jacks: +3V3_LOGIC, GND_LOGIC, DS18B20_DATA, fourth contact NC.
- I²C jacks: +3V3_LOGIC, GND_LOGIC, I2C_SDA, I2C_SCL.
- PLC RJ45: PLC_ST01_ACTIVE…PLC_ST16_ACTIVE, eight signals per jack.
- PLC terminal: PLC_RETURN_0V only on isolated field side.

## Capture / release checklist

1. [x] Capture 16 pressure, two temperature and two spare I²C RJ11 logical jack instances (20 total). Physical contact mapping and footprints remain open.
2. [x] Capture two RJ45 logical instances and map exactly eight PLC active inputs to each; physical contact numbering remains open.
3. [x] Capture one logical KF300-2Pin return terminal: contact A = PLC_RETURN_0V, contact B = NC/reserved. Physical quantity remains TBD until wiring plan is finalized.
4. Verify every physical jack contact numbering and footprint against the exact delivered parts; do not assume generic RJ11/RJ45 symbol numbering equals the PCB footprint numbering.
5. Verify pressure sensor current and RJ11 contact/cable current capacity.
6. Verify PLC RJ45 contact voltage/current ratings, cable insulation and safety marking; label **PLC 24 V — NOT ETHERNET**.
7. Verify the PLC return remains isolated from GND_SENSOR and GND_LOGIC in the netlist.
8. Verify OneWire data is pulled up only to +3V3_LOGIC and DS18B20 ROM-to-port mapping is documented.
9. Verify I²C pull-up aggregation and bus capacitance before using the spare ports.
10. [x] Export the integrated root schematic/netlist/ERC; latest confirmed run reports 0 ERC errors and 0 warnings. Physical-page inspection and PCB release checks remain open.

No fabrication-ready claim is permitted until exact footprints, contact mapping, electrical ratings and harness tests are complete.


## Current logical schematic capture

The hierarchy now has four connector child sheets: `PRESSURE_CONNECTORS_01_08`, `PRESSURE_CONNECTORS_09_16`, `PLC_CONNECTORS` and `AUX_CONNECTORS`. All connector footprints are intentionally blank. Schematic contact IDs A–D and A–H are abstract identifiers only; they do not claim any physical RJ11, RJ45 or KF300 pin numbering. The pressure, PLC, temperature, I²C and field-return net mapping is checked against the root hierarchical netlist. Physical contact orientation, pin-1 marker, PCB solder tails and exact footprint still require inspection of the delivered parts.

The KF300 page currently assigns one logical contact A to PLC_RETURN_0V and marks contact B NC/reserved. This does not freeze the physical terminal quantity or field wiring arrangement.


## Vendor evidence reviewed — 2026-12-12

- **RJ45 plastic PCB jack, ECA item 2171013002:** the listing specifies 8P8C, 0.1 inch (2.54 mm) pin pitch, −40 to +85 °C, 125 V AC/DC and 1.5 A. Product images show eight through-hole tails and two locating pegs, but the page does not provide a complete hole-pattern drawing or physical contact numbering. Therefore the logical A–H mapping remains separate from the physical footprint. Source: https://eshop.eca.ir/کانکتور-فیش-شبکه-و-تلفن/994-کانکتور-شبکه-rj45-پلاستیکی.html
- **KF300-2Pin, ECA item 2171012002:** the listing specifies nominal 5.0 mm pitch, up to 300 V AC, 16 A nominal, AWG14–22, −30 to +120 °C, PBT UL94V-0 and PCB mounting. However, a seller response in the same listing gives 4.4 mm center-to-center pin spacing, conflicting with the 5.0 mm headline specification. The seller also states the 16 A rating is nominal and has not been practically tested. Measure the delivered part before assigning a footprint or relying on its current rating. Source: https://eshop.eca.ir/ترمینال-پیچی-و-کشویی/380-ترمینال-پیچی-مدل-kf300-2pin-رنگ-آبی.html
- **RJ11 6P4C right-angle jack:** the user-supplied Jahan Electronics page is currently inaccessible to the web reader. A separate RoboChip listing uses the generic code `C-E-Conn-6P4C-OnBoard`, but gives dimensions as unknown and is not confirmed to be the exact same manufacturer/variant. Do not transfer dimensions or pin numbering from unrelated RJ11 drawings. Source: https://robochip.ir/Product/RBC-13544/سوکت-تلفنی-روبردی-4-پین-تلفنی/
