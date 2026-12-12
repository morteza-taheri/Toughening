# Power Budget and Regulator Qualification

Status: **open engineering gate — no fuse, regulator module, connector current rating or PCB copper width is released by this document.** The two LM2596 modules are non-isolated adjustable buck modules. Their catalogue/IC headline current ratings must not be treated as guaranteed continuous output current for an unknown module PCB.

## 1. Rail ownership

| Rail | Loads | Required measurement |
|---|---|---|
| +5V_SYS | 32 pressure sensors (two per station), three CD74HC4067 modules, analog protection, SN74HCT14 buffer and LED-side driver for the 21st/status-output PC817 | Maximum current with all sensors powered and worst-case pressure/temperature |
| +3V3_LOGIC | ESP32 DevKit (including Wi-Fi transmit peaks), four MUX-address PC817 input LEDs, two DS18B20 probes, MUX-side status pull-up, GPIO27 pull-up and output-PC817 transistor load | Peak and average current, transient droop and regulator/board temperature |
| PLC_RETURN_0V domain | Sixteen PLC input loops: 4.7 kΩ + red LED + PC817 input LED in series | Current is supplied by the external PLC field supply, not by either LM2596 rail; measure return current and maintain isolation |
| GND_SENSOR | Sensor return and ADC reference | Verify the single R_GND_SENSOR_BOND connection only |

The 16 station PC817 input loops are not loads on +3V3_LOGIC or +5V_SYS. The four address PC817 LED inputs are supplied from +3V3_LOGIC; their transistor outputs are pulled toward +5V_SYS.

A **21st PC817 is required as the output optocoupler after the third/status MUX (U3)**. U3 COM must not directly drive the PC817 LED: the MUX is an analog switch, not a guaranteed LED-current driver. Insert a low-current-input transistor/buffer stage between U3 COM and the output-PC817 LED branch. The buffer polarity must be selected so that the complete chain preserves the active-low firmware convention (station active → GPIO27 LOW). The LED-side driver and output-PC817 LED are powered from the MUX-side rail; the output-PC817 transistor and GPIO27 pull-up are on the ESP32 3.3 V side. Do not connect U3 COM directly to GPIO27.

Use explicit terms in the load equations: IHCT14 is the SN74HCT14 supply current, IOUT_OPTO_LED is the output PC817 LED current, INPN_DRIVER is the NPN driver/base current, IMUX_STATUS_PULLUP is the 3.3 V MUX-COM pull-up current in the active state, IGPIO27_PULLUP is the ESP32-side 3.3 V pull-up current in the active state, and IOUT_OPTO_COLLECTOR is the ESP32-side optocoupler collector current. The final resistor values, transistor type, CTR grade, base/gate drive, logic polarity and fault-state behavior remain unreleased pending schematic-level calculation and bench verification. The current candidate is an SN74HCT14 inverter followed by an NPN low-side LED driver. The previous PNP high-side proposal has been withdrawn because U3 COM's inactive HIGH is only the 3.3 V pull-up level, not a 5 V PNP emitter-level HIGH. The HCT14/NPN candidate is not approved for fabrication until the exact circuit and parts are verified. The CD74HC4067 datasheet's ±25 mA figure is an absolute-maximum stress rating, not a design target or proof of a safe LED drive capability; use the guaranteed operating characteristics and keep U3 loading to a small, calculated buffer-input current.

**Galvanic-isolation qualification:** the output PC817 only provides a true galvanic barrier if its LED-side supply/return is electrically separate from the ESP32-side supply/return. If the LED side uses GND_SENSOR and GND_SENSOR is bonded to GND_LOGIC at R_GND_SENSOR_BOND, the optocoupler still provides optical signal transfer but the overall circuit is not galvanically isolated across this stage. Verify all ground paths before describing this as an isolation barrier.

## 2. Load equations — populate from exact datasheets and measurements

Let the variables be:
- IP,max: maximum current of one pressure sensor at +5 V, including startup/fault state.
- IM,max: maximum supply current of one exact MUX module at +5 V.
- IESP,peak: measured ESP32 DevKit peak current at +3V3 during Wi-Fi transmission and sensor scanning.
- IADDR: measured current of one address PC817 LED branch.
- ITEMP,max: maximum current of one DS18B20 at the selected conversion mode.
- Iother,5 and Iother,3.3: any additional measured rail loads.

Use these equations (all currents in amperes):

```text
I_5V,max   = 32 × IP,max + 3 × IM,max + IHCT14 + IOUT_OPTO_LED + INPN_DRIVER + Iother,5
I_3V3,max  = IESP,peak + 4 × IADDR + 2 × ITEMP,max + IMUX_STATUS_PULLUP + IGPIO27_PULLUP + IOUT_OPTO_COLLECTOR + Iother,3.3
```

Do not assume that all 32 pressure sensors draw identical current; use the maximum sensor specification and confirm the aggregate on the actual harness. Add margin for startup, tolerance, enclosure temperature and future expansion only after peak and thermal measurements are known.

For a buck converter with output voltage Vo, output current Io and measured efficiency η, use the measured J1 voltage rather than assuming exactly 24 V:

```text
Po    = Vo × Io
Iin   ≈ Po / (Vin_J1 × η)
Ploss = Po × (1/η − 1)
```

Known upstream evidence: Siemens SITOP PSE202U redundancy module 6EP1961-3BA21 specifies 24–28.8 V input and output approximately Vin − 0.5 V, implying a preliminary 23.5–28.3 V planning envelope at J1. The ECA LM2596 CV/CC module listing (item 3011015038) advertises 5–35 V input, 1.25–30 V output and 3 A maximum. The calculated planning envelope is within the advertised input range, but actual cabinet voltage, transients, module component ratings and continuous thermal capability remain to be verified.

Calculate the two converter input branch currents separately, then size the 24 V input, wiring and fuses using the selected module's documented input limits, startup/inrush behavior and fault protection. The 3.3 V branch current at the measured J1 input can be much lower than its output current; do not size the input fuse from output current alone.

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

### 4. LM2596 module qualification

## 4.1 Exact selected catalogue module

The selected part is the ECA eShop CV/CC adjustable LM2596 DC-DC buck module, catalogue item **3011015038** (user-provided product listing). Record the seller-advertised characteristics as catalogue claims, not independently verified board-level guarantees:

- Input: 5–35 V DC.
- Adjustable output: 1.25–30 V.
- Advertised maximum output current: 3 A; seller notes cooling is required for the full-current claim.
- Switching frequency: 150 kHz.
- CV (constant-voltage) and CC (current-limit / constant-current) adjustment controls.
- Advertised board dimensions: approximately 48 × 23 × 10 mm.

For the Toughening rails, configure the module in **CV mode** to provide the fixed 5 V or 3.3 V rail. The CC control is a current limit; it is not a second regulated voltage output and must not be used as a substitute for a fixed-voltage rail. Set and verify the output with no load before connecting electronics, then verify it again under representative load.

The seller listing does not establish the exact fitted IC manufacturer/marking, input/output capacitor voltage and ripple ratings, catch-diode part number, inductor saturation current, PCB copper/thermal capability, or guaranteed continuous current at the intended enclosure temperature. Do not fill those fields from photographs of visually similar LM2596 boards or from the generic TI reference design. The seller-advertised 35 V module input ceiling remains the limiting published value for this selected assembly unless ECA supplies a more specific datasheet for the exact revision.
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


## 2.1 User-supplied pressure-sensor electrical specification — 2026-12-12

The user supplied the following operating specification for the pressure-sensor type used in this project. The project uses **pressure output only**; the sensor's internal NTC temperature element is not used. Its two NTC conductors are left open/unconnected at the station harness and must not be tied to GND, +5 V or any other net.

| Parameter | User-supplied value | Design treatment |
|---|---:|---|
| Sensor supply | 5 V DC; allowed range 4.75–5.25 V | Keep +5V_SYS within this range at the sensor connector, including ripple and transient behavior. |
| Typical supply current | 6–10 mA per sensor | Informational; not used for worst-case sizing. |
| Maximum supply current | 12.5–15 mA per sensor | Use 15 mA per sensor for preliminary worst-case load budgeting until exact part-number datasheet confirms it. |
| Pressure output | Ratiometric, nominal 0.5–4.5 V at 5.00 V supply | ADC conversion/calibration must account for actual sensor supply; do not assume a fixed absolute transfer independent of VCC. |
| Pressure range | Usually 0.5–4 bar; some versions 0.5–5 bar absolute | Exact pressure range/transfer function remains unresolved; confirm the installed sensor variant before final calibration. |
| Signal output current | Approximately 0.5–1 mA maximum stated | Treat output as a measurement signal; do not add a low-impedance load. Verify source impedance and short-circuit/fault behavior from the exact datasheet. |
| Response time | Approximately 1–2 ms | Sensor response is not the only scan limit; MUX settling and ADC acquisition must also be measured. |
| NTC element | Approximately 2.0–2.5 kΩ at 25 °C | Not used by this project; both NTC pins remain unconnected. No NTC bias current is included in either rail budget. |

### Preliminary +5 V pressure-sensor load

Each station has two pressure sensors. For 16 stations there are 32 sensors:

```text
I_sensor_typical = 32 × (6…10 mA) = 192…320 mA
I_sensor_max      = 32 × 15 mA       = 480 mA
P_sensor_max      = 5.00 V × 0.480 A = 2.40 W
```

The 480 mA figure is the preliminary maximum sensor-only load at nominal 5 V. It excludes all three CD74HC4067 devices, protection leakage, indicator/logic loads and wiring losses. It is not the complete +5V_SYS load budget and must not be used alone to set the eFuse current limit or converter rating.

At the sensor's stated supply limits, the simple upper-bound sensor power using 15 mA per sensor is 2.28 W at 4.75 V and 2.52 W at 5.25 V. The 5.25 V case is relevant to power/thermal budgeting, while the connector voltage must still remain within the specified 4.75–5.25 V operating window.

### Four-conductor station pressure harness

With two sensors per station and the NTC functions unused, the station harness can use four conductors if the two sensors share the 5 V supply and sensor return:

1. +5V pressure-sensor supply shared by both sensors;
2. GND_SENSOR return shared by both sensors;
3. upper pressure analog output;
4. lower pressure analog output.

The two NTC pins on each sensor are left individually open. Do not connect either NTC lead to the shared ground. Verify the actual sensor connector pinout from markings/datasheet before wiring; generic four-pin sensor pin numbering is not universal. Check the connector contact rating and wire gauge against the combined two-sensor maximum current of 30 mA per station, plus margin and any fault-current requirements.

### Ratiometric measurement implications

Because the pressure output is ratiometric, the ideal output scales with sensor supply voltage. At nominal 5.00 V the stated endpoints are 0.50 V and 4.50 V. A first-order normalized ratio is Vout/Vsupply = 0.1…0.9; use the exact sensor transfer function and exact pressure range for calibration. If firmware continues to reconstruct sensor voltage from the ADC path, document whether it measures or assumes sensor supply voltage. Supply drop along the harness, shared-ground voltage drop and sensor-to-ADC reference offsets can otherwise appear as pressure error.

**Evidence limitation:** these values are user-supplied specifications, not yet tied to a confirmed manufacturer/model/part number or a manufacturer datasheet. Keep the 15 mA maximum as a conservative project input for preliminary budgeting, but retain exact model verification as a release gate.

## 2.2 Proposed ESP32 ADC1 measurement of the +5V pressure-sensor rail

**Decision status: approved for design evaluation; not yet captured in KiCad or firmware.** Reserve one spare ESP32 ADC1-capable input to measure the actual +5V_SYS rail and provide a measured supply parameter for ratiometric pressure conversion/calibration.

### Candidate pin

- GPIO34 and GPIO35 are already assigned to the upper/lower pressure-MUX ADC outputs.
- GPIO32 and GPIO33 are shown as ADC1-capable on the ESP32 DevKit V1 pinout and are not assigned in the currently documented logical mapping. Candidate: **GPIO32** for +5V_SYS sense; keep GPIO33 as a spare unless later pin-map evidence shows a conflict.
- ADC1 is mandatory because Wi-Fi is active; do not use an ADC2 pin for this measurement.
- Confirm the exact purchased DevKit V1 revision, exposed header pin and full firmware pin map before schematic capture. GPIO32 is input-capable and ADC1_CH4 on the ESP32; this remains a proposed assignment pending physical verification.

### Divider concept — calculation only, not a released circuit

The 5 V rail must never be connected directly to an ESP32 ADC pin. A resistor divider is required. The earlier 10 kΩ upper / 12 kΩ lower proposal is superseded: although its nominal node voltage is below 3.3 V, it places the classic ESP32 ADC input above the approximately 2.45 V upper end of the older Espressif-recommended accuracy range for 11 dB attenuation. Use a **12 kΩ upper resistor from +5V_SYS and 10 kΩ lower resistor from the ADC node to GND_LOGIC** as the revised study candidate:

```text
V_ADC = V_5V × 10k / (12k + 10k) = 0.454545 × V_5V
At 4.75 V: V_ADC = 2.159 V
At 5.00 V: V_ADC = 2.273 V
At 5.25 V: V_ADC = 2.386 V
```

This places the nominal 4.75–5.25 V operating span inside the classic ESP32 11 dB suggested accuracy window of approximately 0.15–2.45 V documented in Espressif's older ESP-IDF guidance. The current ESP-IDF documentation names the corresponding highest attenuation 12 dB; Arduino-ESP32 3.x commonly exposes the legacy-compatible `ADC_11db` symbol. The repository firmware currently uses `ADC_11db` on GPIO34/35 and `analogReadMilliVolts()`; the rail channel should use the same verified framework convention, but must be independently calibrated. Confirm actual core/IDF version and consult the matching datasheet/API before schematic release.

The divider's Thevenin resistance remains 12k || 10k = 5.455 kΩ, and its load is approximately 0.227 mA at 5.00 V. A 100 nF capacitor at the ADC node remains a test candidate (τ≈0.545 ms, fc≈292 Hz), not a released BOM value. Include resistor tolerance, measured rail overshoot and ESP32 input absolute maximum in the final safety calculation; the 2.386 V figure is not an overvoltage-protection guarantee.

### Measurement and calibration policy

- Measure the rail at the sensor-distribution point, preferably near the outgoing pressure-sensor harness feed. A measurement only at the LM2596 output will not capture voltage drop in the protection path, PCB traces or distribution wiring.
- If practical, route a Kelvin sense from the sensor +5 V distribution node. The ADC divider lower leg must return to the intended analog reference (GND_LOGIC near the ADC); document the single GND_SENSOR/GND_LOGIC bond and avoid creating a second ground path.
- Use ADC1 and characterize attenuation, nonlinearity, noise, Wi-Fi interference, temperature drift and repeatability against a calibrated DMM over the full 4.75–5.25 V range. Apply ESP32 ADC calibration support where available; do not assume the raw ADC code is an accurate voltmeter.
- Firmware should convert the ADC reading through the measured divider ratio and calibration coefficients to obtain V_5V_measured. Then use the measured supply as the ratiometric reference when converting each pressure output. The exact sensor transfer function and pressure range still require confirmation.
- Filter/average the rail reading and sample it close in time to pressure acquisition. Since the rail is common, it need not be read for every channel if measured stability and distribution drop justify a slower update; establish the update interval by test.
- If voltage differs materially between sensor connector locations because of harness drop, one board-level measurement is not sufficient to compensate every sensor. Measure worst-case connector drop under all 32 sensors powered and decide whether one representative sense point is adequate.

### Important limitations

A single ADC measurement can correct common-mode supply variation only to the extent that the measured voltage represents the supply actually present at each sensor. It cannot correct individual sensor tolerance, pressure transfer-function variation, ground-return drop, ADC gain/offset error, MUX settling/crosstalk or sensor-specific faults. The divider itself adds a small load to +5V_SYS and its tolerance must be included in calibration. No pressure firmware scale change is authorized until the divider is captured, calibrated against a DMM and verified across supply/load conditions.

### ESP32 ADC implementation notes and first-pass RC study

Espressif's classic ESP32 ADC reference is nominally 1.1 V and can vary approximately 1.0–1.2 V between chips; raw ADC counts must therefore not be treated as a precision voltage measurement. Espressif documents ADC calibration support (line-fitting using available eFuse calibration data) and recommends multisampling and, where appropriate, a bypass capacitor to reduce noise. See the official ESP-IDF ADC and ADC calibration documentation: https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-reference/peripherals/adc/index.html and https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-reference/peripherals/adc_calibration.html.

- For the classic ESP32, use ADC1 channel GPIO32 and configure the highest attenuation suitable for the revised expected 2.16–2.39 V ADC-node range (commonly named 11 dB in Arduino-ESP32 / older ESP-IDF APIs, or 12 dB in newer API naming). Confirm the actual framework/core version and its supported voltage range before coding. Do not copy attenuation constants between API generations blindly.
- Enable the ESP-IDF ADC calibration path where the firmware framework exposes it. Prefer eFuse two-point/Vref calibration when available; record whether the device falls back to a default Vref. Even calibrated ADC voltage still requires calibration of the external divider ratio against a traceable DMM.
- First-pass filter candidate: 100 nF ceramic from GPIO32 ADC node to GND_LOGIC, placed close to the ESP32 pin. With 12 kΩ upper and 10 kΩ lower, divider Thevenin resistance is 12k || 10k = 5.455 kΩ; nominal RC time constant is approximately 0.545 ms and pole frequency approximately 292 Hz. This is a study value, not an approved BOM value. Confirm ADC acquisition behavior, rail ripple spectrum and required settling before fitting.
- Sample the rail with a burst of readings, discard initial conversions after channel/configuration changes if tests show settling artifacts, and use a robust mean/median or trimmed average. Keep the rail-sense channel sampling policy independent of the 32-channel scan so that pressure sampling timing is not unnecessarily delayed.
- Calibrate the complete rail-sense chain at multiple known rail points spanning at least 4.75, 5.00 and 5.25 V. Store slope/offset (or equivalent calibrated divider coefficient) with versioning and validity checks. Detect implausible rail values and mark pressure data invalid rather than silently applying a bad compensation factor.
- The ADC divider loads the rail by approximately 5V/(22 kΩ) = 0.227 mA at 5.00 V. Include this small load in the +5V_SYS budget.
- This pin measures the board's sensor-distribution rail only. If measured connector voltage differs across stations, the single reading cannot fully compensate remote sensor supply variation. Check the worst-case connector voltage and ground offset under all 32 sensors loaded.

### Ratiometric conversion equation — provisional

If the sensor is confirmed to provide 10–90% of its actual supply over its specified full-scale pressure span, calculate the normalized output ratio using the sensor voltage referred to the same ground:

```text
ratio = V_sensor_output / V_sensor_supply
normalized_pressure = (ratio - 0.10) / (0.90 - 0.10)
pressure = normalized_pressure × confirmed_full_scale_pressure
```

Clamp only small numerical noise after validating the sensor's valid electrical window; out-of-window voltage, ADC saturation, missing rail measurement or invalid supply must raise a sensor fault, not be coerced into a plausible pressure. The 0.10–0.90 endpoints and full-scale pressure are provisional until the exact sensor model/datasheet is identified. Do not apply this equation to the firmware until its existing ADC/MUX scaling and calibration pipeline have been inspected and reconciled.

### Firmware compatibility audit — existing implementation

The current PlatformIO configuration pins `espressif32@6.12.0`, Arduino framework, and the sensor acquisition code sets 12-bit resolution, `ADC_11db` attenuation on GPIO34/GPIO35, and reads calibrated millivolts through `analogReadMilliVolts()` with four samples. This is useful existing precedent, but it is not proof that the ADC calibration and accuracy are sufficient for a precision rail measurement. GPIO32 is not yet configured or sampled. Any future rail-sense implementation must:
- configure GPIO32 as ADC1 with the same API generation's attenuation symbol;
- use `analogReadMilliVolts(GPIO32)`, not raw ADC counts, as the starting point;
- apply a separately measured divider calibration (and preserve the ESP-IDF calibration behavior already used by the Arduino core);
- keep its samples and filtering independent of the two pressure-MUX ADC channels;
- reject out-of-range or stale rail readings and expose a diagnostic status;
- not change pressure reconstruction until a separate end-to-end validation proves the existing MUX divider factor and the new measured supply reference are consistent.

The existing pressure acquisition code reconstructs MUX voltage using the constant `TM_MUX_FULL_SCALE_VOLTS / TM_ADC_FULL_SCALE_VOLTS` (5.0/3.3). Do not silently replace that constant with V5 measurement: the analog MUX-to-ADC divider and the sensor ratiometric supply are different electrical quantities. The eventual algorithm must first reconstruct sensor output voltage using the measured pressure-channel divider, then normalize it against the measured sensor supply voltage, with the same ground reference and confirmed sensor transfer function.


### 2.3 Sensor-rail distribution drop and measurement qualification

**Purpose:** determine whether one board-level +5V_SYS measurement can represent the supply actually present at all 32 pressure sensors. No harness length, wire gauge, connector contact resistance or branch topology has yet been verified, so no numerical cable-drop claim is approved.

#### Load envelope

- Supplied preliminary maximum: 15 mA per pressure sensor × 32 = **480 mA** sensor-only.
- Per station: two sensors × 15 mA = **30 mA** maximum through that station's shared +5V/GND conductors and contacts.
- Three CD74HC4067 mux ICs add only a small quiescent-current term. TI's HC-device table gives up to 160 µA per device at the most severe listed temperature range; use 0.48 mA for three devices as a conservative preliminary allowance, subject to the exact purchased suffix and operating temperature. This does not include switching/transient current or other board loads. TI datasheet Rev. D: https://www.ti.com/lit/ds/symlink/cd74hc4067.pdf.
- Add the 0.227 mA rail-sense divider load, ESP32/DevKit current, optocoupler LED currents, DS18B20 current, status circuitry, eFuse losses and startup/inrush only after each is measured or guaranteed from its exact datasheet. Do not size the 5V regulator/eFuse from the 480mA sensor load alone.

#### Required measurement setup

1. Use a current-limited, regulated 5.00 V bench supply at the intended board +5V input; do not use an unqualified LM2596 module for the baseline.
2. Populate or emulate the complete 32-sensor load. Preferred: all actual sensors connected. Alternative: 16 station loads, each drawing 30 mA, using calibrated electronic loads/resistors at the far ends of representative harnesses. Confirm current distribution matches the real wiring.
3. Measure simultaneously or sequentially with the same calibrated DMM: (a) regulator output, (b) protected +5V_SYS distribution node where GPIO32 Kelvin sense will connect, and (c) +5V at each station connector under load. Measure GND return drop as well: sensor local ground to the board's defined sensor-ground reference.
4. Record no-load, 8-station, 16-station and full 32-sensor load, plus Wi-Fi idle/active and ESP32 peak activity. Repeat with minimum intended input voltage and hot operating condition once the regulator is qualified.
5. Capture startup, load-step and Wi-Fi radio bursts with an oscilloscope at both the board distribution node and the electrically worst station connector. Record minimum, maximum, ripple and recovery time; DMM alone will miss fast excursions.
6. Repeat with realistic cable lengths, actual wire gauge, connectors and contact crimps. Record connector pin resistance/contact rating and temperature rise after thermal soak.

#### Acceptance criteria — proposed engineering gates, not measured results

- At every sensor connector, steady-state supply remains within the sensor's stated 4.75–5.25 V operating range at full load and worst intended input/temperature.
- The maximum station-to-sense-node difference is measured and stable enough that the pressure error contribution is below the project's agreed pressure accuracy budget. That accuracy budget has not yet been specified; therefore a numeric millivolt drop limit cannot responsibly be declared here.
- Ground-return offset is measured separately; a low +5V drop alone does not prove accurate ratiometric measurement because sensor output and ADC must share a consistent ground reference.
- Any connector falling outside 4.75–5.25 V, or showing unstable/transient excursions outside the validated range, blocks firmware compensation release and requires wiring/distribution redesign.
- If connector spread is material, consider separate remote-sense conductors, star distribution, heavier trunk conductors, branch fusing, or per-zone supply sensing. Do not simply raise the regulator output to compensate for the farthest connector; that can overvoltage nearby sensors.

#### Data sheet / uncertainty caveats

The 15mA-per-sensor maximum and 4.75–5.25V range are user-supplied preliminary specifications, not yet tied to an exact sensor model. The final test must include the actual sensor variant and its production wiring. The LM2596 module is a third-party assembly; its real current capability, thermal behavior, output ripple and transient response must be measured on the actual module. TI's IC datasheet is not a qualification of the assembled module: https://www.ti.com/lit/ds/symlink/lm2596.pdf.


## Status-output driver power notes

The status-output interface candidate is specified in `STATUS_OUTPUT_INTERFACE.md`. Its 560 Ω PC817 LED resistor gives a preliminary LED current of roughly 5.6–7.4 mA over the assumed 4.75–5.25 V rail and LED/driver drops. This is an estimate only; confirm the actual PC817 vendor's forward-voltage limits and measure the current. The MUX-side 4.7 kΩ pull-up draws approximately 0.6–0.7 mA when the selected station is active. The ESP32-side 4.7 kΩ pull-up draws approximately 0.6–0.7 mA when the output PC817 is on. The HCT14 and NPN stage add their own current and must be measured. Do not omit any of these terms from regulator qualification.


## MP1584EN alternative evaluated — not approved for direct J1 input (2026-12-12)

The later MP1584EN proposal was compared against the identified SITOP-derived 23.5–28.3 V normal planning envelope. MPS specifies 4.5–28 V recommended operating VIN and 30 V absolute maximum; the 28.3 V planning high end is outside recommended operation. The 30 V absolute maximum is not a valid continuous operating point or transient allowance. MPS additionally marks MP1584 as not recommended for new designs. Therefore, do not connect an MP1584EN module directly to J1 under the current supply assumptions. The existing ECA LM2596 module remains the current candidate baseline, subject to full module inspection and qualification described above. See `REGULATOR_INPUT_COMPATIBILITY_AUDIT.md` for the decision and required measurements.
