# Power Budget and Regulator Qualification

Status: **open engineering gate — no fuse, regulator module, connector current rating or PCB copper width is released by this document.** The two LM2596 modules are non-isolated adjustable buck modules. Their catalogue/IC headline current ratings must not be treated as guaranteed continuous output current for an unknown module PCB.

## 1. Rail ownership

| Rail | Loads | Required measurement |
|---|---|---|
| +5V_SYS | 32 pressure sensors (two per station), three CD74HC4067 modules, any approved analog protection | Maximum current with all sensors powered and worst-case pressure/temperature |
| +3V3_LOGIC | ESP32 DevKit (including Wi-Fi transmit peaks), four MUX-address PC817 input LEDs and any logic pull-ups, two DS18B20 probes | Peak and average current, transient droop and regulator/board temperature |
| PLC_RETURN_0V domain | Sixteen PLC input loops: 4.7 kΩ + red LED + PC817 input LED in series | Current is supplied by the external PLC field supply, not by either LM2596 rail; measure return current and maintain isolation |
| GND_SENSOR | Sensor return and ADC reference | Verify the single R_GND_SENSOR_BOND connection only |

The 16 station PC817 input loops are not loads on +3V3_LOGIC or +5V_SYS. The four address PC817 LED inputs are supplied from +3V3_LOGIC; their transistor outputs are pulled toward +5V_SYS.

## 2. Load equations — populate from exact datasheets and measurements

Let:
- (I_{P,max}) = maximum current of one pressure sensor at +5V, including startup/fault state.
- (I_{M,max}) = maximum supply current of one exact MUX module at +5V.
- (I_{ESP,peak}) = measured ESP32 DevKit peak current at +3V3 during Wi-Fi transmission and sensor scanning.
- (I_{ADDR}) = measured current of one address PC817 LED branch.
- (I_{TEMP,max}) = maximum current of one DS18B20 at the selected conversion mode.
- (I_{other,5}), (I_{other,3.3}) = any additional measured rail loads.

Then:
- (I_{5V,steady,max} = 32 I_{P,max} + 3 I_{M,max} + I_{other,5})
- (I_{3V3,steady,max} = I_{ESP,peak} + 4 I_{ADDR} + 2 I_{TEMP,max} + I_{other,3.3})

Do not assume that all 32 pressure sensors draw identical current; use the maximum sensor specification and confirm the aggregate on the actual harness. Add margin for startup, tolerance, enclosure temperature and future expansion only after peak and thermal measurements are known.

For a buck converter with output (V_o), output current (I_o), input (V_{in}=24V) and measured efficiency (eta):
- (P_o = V_o I_o)
- (I_{in} approx P_o/(24eta))
- (P_{loss} = P_o(1/eta - 1))

Calculate the two converter input branch currents separately, then size the 24 V input, wiring and fuses using the selected module's documented input limits, startup/inrush behavior and fault protection. The 3.3 V branch current at 24 V input can be much lower than its output current; do not size the input fuse from output current alone.

## 3. Measurement worksheet

Complete this table using the actual parts and assembled wiring:

| Parameter | Datasheet value | Bench value | Evidence / part marking |
|---|---:|---:|---|
| Pressure sensor maximum current, one sensor | TBD | TBD | Exact sensor model/datasheet |
| Aggregate 32-sensor current | TBD | TBD | All 32 connected |
| MUX module current, one device | TBD | TBD | Exact IC/module revision |
| Aggregate three-MUX current | TBD | TBD | All three powered |
| ESP32 average current | TBD | TBD | Wi-Fi idle/scan |
| ESP32 peak current | TBD | TBD | Wi-Fi transmit + scan, oscilloscope capture |
| One address LED branch current | TBD | TBD | Four channels measured |
| DS18B20 maximum current, one probe | TBD | TBD | Exact probe/IC datasheet |
| 5 V buck efficiency at actual load | TBD | TBD | Measure input/output power |
| 3.3 V buck efficiency at actual load | TBD | TBD | Measure input/output power |
| Converter temperature rise | TBD | TBD | Enclosure at maximum ambient |
| 5 V / 3.3 V ripple and transient droop | TBD | TBD | Scope capture at load step |
| 24 V startup/inrush current | TBD | TBD | Current probe or shunt |

## 4. LM2596 module qualification

The BOM lists two adjustable LM2596 modules. Before assigning them to continuous service:

1. Photograph both sides and record the exact module manufacturer, PCB revision, inductor marking, diode marking, IC marking, input/output capacitor markings and terminal order.
2. Confirm the module is genuine/known-source and obtain the exact IC and component datasheets. A module advertised as “3 A” does not establish 3 A continuous capability.
3. Test the 5 V module at the calculated worst-case +5V_SYS load, including all 32 sensors and all three MUXes.
4. Test the 3.3 V module with ESP32 Wi-Fi bursts and the two temperature probes. Measure the rail at the DevKit 3V3 input, not only at the converter terminals.
5. Measure efficiency, ripple, startup overshoot, load-step droop and thermal rise at 24 V input and maximum intended enclosure ambient.
6. Test current-limit and short-circuit behavior with a controlled electronic load. Do not deliberately short an unprotected prototype.
7. Verify the converter's minimum/maximum input voltage, output adjustment range, inductor saturation current, diode current/thermal rating and capacitor voltage/temperature ratings.
8. Confirm the two non-isolated buck output grounds are intentionally common at GND_LOGIC. Keep PLC_RETURN_0V isolated. Keep the single GND_SENSOR bond at R_GND_SENSOR_BOND only.

If either module fails its load/thermal test, replace it with a documented converter/module sized for the measured load; do not assume a larger advertised current number solves thermal or layout limitations.

## 5. ESP32 power and USB back-feed gate

The design proposes feeding the DevKit's 3V3 pin from the external +3V3_LOGIC regulator. This is not approved until the exact DevKit revision is identified.

- Determine whether USB 5 V feeds the onboard 3.3 V regulator and whether the 3V3 pin can back-feed that regulator or USB circuitry.
- Define a safe service/programming method: USB and external 3.3 V may not be connected simultaneously unless the exact board's power path explicitly supports it.
- Measure 3.3 V startup ramp, overshoot, Wi-Fi burst droop and reset behavior at the board.
- Check ESP32 brownout logs while all sensors are scanned and Wi-Fi transmits.
- Do not connect external +3V3_LOGIC to the DevKit until the back-feed path has been proven safe. A dedicated load switch, jumper or power mux may be required depending on the board.

## 6. Fuse and copper release gates

Do not assign fuse values from nominal load alone. Determine:
- maximum steady current and startup/inrush for each rail;
- converter short-circuit/current-limit behavior;
- wire gauge, connector rating, PCB copper thickness and allowable temperature rise;
- fuse DC voltage rating, interrupt rating, time-current curve and ambient derating;
- whether branch fuses protect wiring and downstream components under credible faults.

The existing BOM's three 5×20 fuse holders are inventory/planning only. No fuse rating is selected.

## 7. Release checklist

- [ ] Exact sensor and MUX part numbers recorded.
- [ ] 32-sensor aggregate +5V current measured.
- [ ] ESP32 peak +3V3 current measured during Wi-Fi transmit.
- [ ] Both LM2596 modules qualified at 24 V input and maximum load.
- [ ] Rail ripple, transient droop, startup overshoot and temperature pass.
- [ ] USB/external-3V3 back-feed behavior resolved.
- [ ] Input and branch fuse ratings calculated and documented.
- [ ] Connector, wire and PCB copper current/thermal limits checked.
- [ ] Ground-domain isolation and single sensor-ground bond verified.

Until all gates pass, keep both regulator modules, all fuses and the power connector marked **provisional / no fabrication release**.
