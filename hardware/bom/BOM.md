# Initial Bill of Materials

This BOM separates the user's supplied inventory (items 1–16) from later design additions/candidates (items 17–20), which are NOT confirmed in stock. The 4.7 kΩ MUX-status pull-up in item 17 is separate from the two DS18B20 pull-up resistors in the supplied inventory. Quantities are planning quantities; passive values, footprints, ratings and exact module variants still require schematic-level verification.

| Item | Part / description | Qty | Intended use | Design status |
|---|---|---:|---|---|
| 1 | LM2596 adjustable DC-DC buck module | 2 | 24 V to 5 V and 24 V to 3.3 V | Verify actual module topology, current and thermal rating |
| 2 | CD74HC4067 16-channel mux module | 3 | Upper pressure, lower pressure, station status; all designed for 5 V VCC | Verify IC marking, VCC and board pin labels |
| 3 | RJ11 6P4C right-angle PCB female jack | 20 | 16 pressure stations + 2 DS18B20 probes + 2 I²C expansion ports | Jahan listing is not accessible for drawing/pinout; cross-reference C-E-Conn-6P4C-OnBoard has dimensions listed as unknown. Verify actual sample and footprint |
| 4 | Plastic RJ45 PCB jack, ECA code 2171013002 | 2 | Sixteen isolated PLC active inputs, eight per connector | 8P8C, 2.54 mm pin pitch, listed −40…+85 °C, 125 V AC/DC and 1.5 A; exact contact numbering/peg-hole footprint still TBD; mark NOT ETHERNET |
| 5 | KF300-2Pin screw terminal, blue, ECA code 2171012002 | TBD | Separate shared PLC_RETURN_0V field return | Listing says 5.0 mm pitch, 300 VAC, 16 A nominal, AWG14–22, −30…+120 °C; seller Q&A says 4.4 mm pin spacing. Verify actual part; do not assign footprint yet |
| 6 | 2-way Phoenix-style screw terminal | 1 | 24 V input | Verify pitch/current rating |
| 7 | 5×20 mm fuse holder | 3 | Main, 5 V, 3.3 V branches | Fuse values TBD by current budget |
| 8 | BAT54S SOT-23 dual-series Schottky diode | 32 in user-supplied stock | Unallocated; possible one-per-pressure-channel rail-clamp candidate | Pin 1=A1, pin 3=K1/A2 junction, pin 2=K2; not interchangeable with BAT54A/C. Do not allocate until series-current limiting, +5V rail back-feed and fault cases are resolved; see PRESSURE_INPUT_PROTECTION_ANALYSIS.md |
| 9 | PC817C SMD optocoupler (ECA item 2101009006; stock manufacturer/MPN TBD) | 24 | 16 station inputs, 4 MUX address emitters, 1 station-status output (#21), 1 reserved output, 2 reserved inputs | Electrical family plausible; seller describes SMD SOIC-4 and names Sharp, but provides no complete MPN or dimensioned land pattern. The linked PDF identity is not independently verified. Do not assume Sharp PC817X3NIP1B or any SOP/SOIC footprint; see `../design/PC817_SMD_IDENTIFICATION.md`. |
| 10 | 4.7 kΩ SMD resistor, 1206 or higher-power package | 16 | Series current limiting for PLC red LED + PC817 input LED | Prefer ≥0.5 W rated at operating temperature; a 0.25 W 1206 is acceptable only with documented derating/thermal evidence. 30 V illustrative worst case ~0.168 W each; verify working voltage |
| 11 | Red SMD LED 0805 | 16 | Station-active indication, in series with PC817 input LED | Preserve tested circuit and confirm current limit / forward voltage |
| 12 | 10 kΩ SMD 0805 resistor | 4 | Pull-down from each PC817 address emitter to MUX address net ground | Verify physical topology |
| 13 | 300 Ω series resistors | 4 | PC817 address LED current limiting from +3V3_LOGIC | Confirm stock/footprint |
| 14 | 10 kΩ trimmer potentiometer | 2 | Bench-only adjustment / spare | Not used in the preferred fixed-divider candidate |
| 15 | 4.7 kΩ SMD 0805 resistor | 2 | DS18B20 pull-up (user inventory) | One shared bus normally needs one pull-up; second may be spare; R_DS18B20_PULLUP has provisional 0805 footprint assigned |
| 16 | Double-sided FR-4 copper-clad board, 15×20 cm | 1 | Initial toner-transfer prototype | Not assumed to be final PCB fabrication material |
| 17 | 4.7 kΩ SMD 0805 resistor | 2 | Separate pull-ups: R_STATUS_MUX_PU on STATUS_MUX_COM and R_STATUS_GPIO_PU on STATION_STATUS_GPIO | Two distinct components/nets; GPIO27 configured as INPUT |
| 18 | 12.0 kΩ SMD resistor, 1% | 2 | Upper legs of two pressure MUX common-output divider candidates | Provisional footprint: 0805; low calculated divider dissipation; exact purchased part and tolerance/power rating still to verify |
| 19 | 10.0 kΩ SMD resistor, 1% | 2 | Lower legs of two pressure MUX common-output divider candidates | Provisional footprint: 0805; low calculated divider dissipation; exact purchased part and tolerance/power rating still to verify |
| 20 | 0 Ω link resistor | 1 | Single intentional GND_SENSOR-to-GND_LOGIC bond, R_GND_SENSOR_BOND | Provisional 0805 footprint candidate to match the passive layout; exact stock/package/power rating and assembly option still to verify. Keep the single-bond rule; do not fit a second link. |
| 21 | Texas Instruments SN74HCT14D, SOIC-14 | 1 | 5 V Schmitt inverter between STATUS_MUX_COM and NPN driver | Captured symbol includes all 14 pins; verify exact manufacturer, package, unused gate handling and footprint |
| 22 | onsemi MMBT3904LT1G, SOT-23 | 1 | Low-side PC817 #21 LED driver | Pin map 1=B, 2=E, 3=C per onsemi datasheet; not confirmed in stock |
| 23 | 2.2 kΩ SMD 0805 resistor | 1 | HCT14 output to NPN base, R_STATUS_BASE | Candidate; not confirmed in stock |
| 24 | 100 kΩ SMD 0805 resistor | 1 | NPN base-emitter default-OFF bias, R_STATUS_BE | Candidate; not confirmed in stock |
| 25 | 560 Ω SMD 0805 resistor, 1% | 1 | PC817 #21 LED series resistor, R_STATUS_LED | Candidate; verify actual LED current and derating |
| 26 | 100 nF ceramic 0805 capacitor | 1 | Local SN74HCT14 supply bypass, C_STATUS_BUF | Candidate; place adjacent to supply pins |

## Selected connector architecture

- **20 × RJ11 6P4C right-angle PCB jacks:** 16 pressure stations, 2 DS18B20 probes (upper/lower), and 2 I²C expansion ports.
- **Pressure RJ11 ports J_ST01…J_ST16:** four used contacts only — upper pressure analog, lower pressure analog, +5V_SYS and GND_SENSOR.
- **Temperature RJ11 ports:** +3V3_LOGIC, GND_LOGIC, DS18B20_DATA and one NC/reserved contact. OneWire pull-up is 3.3 V only.
- **I²C RJ11 ports J_I2C_A/J_I2C_B:** +3V3_LOGIC, GND_LOGIC, I2C_SDA and I2C_SCL. These two RJ11 jacks replace the previously planned I²C terminal connectors; no separate I²C terminal block is retained.
- **2 × plastic RJ45:** eight PLC station-active signals per connector; mark **PLC 24 V — NOT ETHERNET**.
- **KF300-2Pin terminal(s):** separate PLC_RETURN_0V common return, isolated from GND_SENSOR and GND_LOGIC. Quantity remains TBD until field wiring is finalized.

Product references supplied by the user:
- RJ11 6P4C right-angle PCB jack: https://jahan-electronic.ir/product/سوکت-تلفنی-روبوردی-6p4c-رایت
- Plastic RJ45 connector: https://eshop.eca.ir/کانکتور-فیش-شبکه-و-تلفن/994-کانکتور-شبکه-rj45-پلاستیکی.html
- KF300-2Pin terminal: https://eshop.eca.ir/ترمینال-پیچی-و-کشویی/380-ترمینال-پیچی-مدل-kf300-2pin-رنگ-آبی.html

The linked product classes are selected, but exact dimensions, pin numbering, solder-tail pattern, footprints and electrical ratings must be checked against the delivered components before PCB release. Do not assign physical contact numbers from generic RJ11/RJ45 conventions.

## PC817 allocation

The stated 24-piece allocation is:
- 16 channels for the station PLC-active signals;
- 4 channels for the shared MUX address interface;
- 1 channel for station-status output PC817 #21;
- 1 channel reserved for a future digital output;
- 2 channels reserved for future digital inputs.

The two reserved input/output channels are not included in the current functional design and should not consume GPIOs until the pin map is reviewed.

## Notes

- No unlisted component is silently assumed to be in stock.
- PC817C SMD footprint is deliberately unassigned until the exact existing stock is identified. ECA item 2101009006 calls it SMD SOIC-4 but omits the complete MPN and dimensioned land pattern; its linked PDF has not been independently verified. The earlier Sharp PC817X3NIP1B suggestion is not a confirmed match. Do not equate SOP-4 / SMD-4 / gullwing optocouplers by outline name alone; verify body dimensions, lead pitch, toe span, pin-1 orientation and recommended land pattern against the selected manufacturer's drawing. See `../design/PC817_SMD_IDENTIFICATION.md`.
- STATUS_OUTPUT probe pads are a design action, not yet counted as released BOM parts: STATUS_MUX_COM, STATUS_BUF_OUT, Q_STATUS_LED base, STATUS_OPTO_K / collector, STATION_STATUS_GPIO, plus nearby GND_LOGIC reference. Choose physical test-point geometry during PCB placement and then update schematic/BOM.
- The 16 PLC current-limit resistors remain 4.7 kΩ as already tested; confirm working-voltage limit and power derating for the selected 1206 part. The two 12 kΩ and two 10 kΩ divider resistors are newly listed as a design candidate, not as a frozen or fabrication-approved BOM.
- The two 4.7 kΩ 0805 status pull-ups are separate components and are not part of the 16-resistor PLC allocation.
- The four 300 Ω address LED resistors are recorded from the previously agreed address-interface design; confirm that the physical stock quantity is four before schematic freeze.
- R_GND_SENSOR_BOND is the only intended sensor-ground/logic-ground bond. Do not add a second bond and never connect PLC_RETURN_0V to either ground domain.
- A module's advertised peak current is not the same as guaranteed continuous current on the finished board.


## Architecture decision authority

The connector inventory and electrical architecture in this BOM follow `hardware/design/ARCHITECTURE_DECISIONS.md`. If an older inventory note conflicts with that register, use the current selected architecture there and update this BOM in the same change. Selected connector product references are not substitutes for verified physical drawings, ratings or footprints.


## Regulator selection hold — 2026-12-12

Item 1 (two LM2596 modules) remains the current BOM baseline candidate, not a fabrication-approved part. MP1584EN was evaluated as a later proposal but is not approved for direct connection to the board's J1 supply: the derived SITOP PSE202U output planning envelope is 23.5–28.3 V, while MPS specifies MP1584 operating VIN up to 28 V (30 V absolute maximum). See `../design/REGULATOR_INPUT_COMPATIBILITY_AUDIT.md`. Do not substitute MP1584EN in the schematic or BOM without a separately qualified upstream voltage-limiting stage and transient margin. The exact LM2596 module variants and their component ratings/thermal capability also remain to be verified.


## Provisional footprint assignments — PCB preparation

The current hierarchical schematic assigns `Resistor_SMD:R_0805_2012Metric` to the four pressure-divider resistors (`R_PRESS_UPPER_TOP`, `R_PRESS_UPPER_BOTTOM`, `R_PRESS_LOWER_TOP`, `R_PRESS_LOWER_BOTTOM`) and the shared DS18B20 pull-up (`R_DS18B20_PULLUP`). The pressure-divider assignment is a layout candidate supported by the very low divider dissipation at the nominal 5 V MUX output; confirm actual part voltage rating, tolerance, power derating, stock and solder process before release. The DS18B20 pull-up follows the already inventoried 0805 stock. These assignments do not resolve the larger blockers: connector/module outlines, PC817C SMD package, fuse holders, input terminal and ESP32 DevKit power path. They are not a fabrication approval.
