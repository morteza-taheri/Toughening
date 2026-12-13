# Hardware Bring-Up and Bench Validation Plan

Status: the 12-page logical schematic passes integrated KiCad ERC (0 errors, 0 warnings) and the root-netlist contract. This plan defines the next physical validation stage. It does **not** authorize fabrication or firmware scaling changes before measurements.

## Required equipment

- Current-limited bench supply for 24 V, 5 V and 3.3 V rails.
- Calibrated DMM; oscilloscope with ×10 probes; logic analyzer if available.
- Precision voltage source or pressure calibrator covering 0.5–4.5 V sensor output.
- Electronic load or representative load resistors for the 5 V and 3.3 V converters.
- Thermocouple/IR thermometer for converter, resistor and connector temperature.
- Exact MUX modules, PC817C devices, pressure sensors, DS18B20 probes, RJ11/RJ45/KF300 parts and ESP32 DevKit intended for the build.

## 0. Before power is applied

1. Confirm the exact part markings and pinouts for all three MUXes, PC817C optocouplers, regulators, sensors and connectors.
2. Check resistance between +24V_IN, +5V_SYS, +3V3_LOGIC, GND_LOGIC, GND_SENSOR and PLC_RETURN_0V.
3. Verify the single R_GND_SENSOR_BOND link is the only intentional GND_SENSOR-to-GND_LOGIC bond. PLC_RETURN_0V must remain isolated from both.
4. Check polarity and continuity of all connector harnesses against the physical pin map obtained from the delivered parts.
5. Do not connect an ESP32 USB cable while external 3.3 V injection is unverified.

## 1. Power system

- Before connecting the converter/ESP32 assembly, qualify the input-protection stage separately. The current +24V_PROTECTED net is only post-F1; reverse-polarity and TVS protection are not yet implemented. Follow `24V_INPUT_PROTECTION_REQUIREMENTS.md` and do not perform destructive polarity/surge tests on the populated controller.
- Apply the documented minimum, nominal and maximum continuous 24 V input using a current-limited bench supply; verify no unexpected current or heating.
- Measure +5V_SYS and +3V3_LOGIC at no load and at representative worst-case loads.
- Measure ripple, startup overshoot, shutdown behavior and recovery after short-circuit/current-limit events.
- Run all 16 PLC inputs and all three MUXes while loading the 5 V and 3.3 V rails.
- Verify LM2596 module thermal margin and fuse values from measured load current; do not infer continuous current from module listing claims.
- Verify ESP32 external 3.3 V power path and USB back-feed behavior before simultaneous connection.

## 2. MUX address drive — mandatory acceptance gate

TI CD74HC4067 Rev. D specifies HC VIH(min)=3.15 V at VCC=4.5 V and VIL(max)=1.35 V at VCC=4.5 V. The HCT variant has different TTL thresholds (VIH=2.0 V, VIL=0.8 V at 4.5 V); do not assume HCT unless the actual marking confirms it.

- Test at both the minimum and maximum permitted +5V_SYS rails, with all three MUXes connected.
- Measure S0–S3 HIGH and LOW directly at every MUX pin, not only at the PC817 output.
- For confirmed HC parts, VIH(min)=0.7×VCC and VIL(max)=0.3×VCC. At VCC=4.5 V, require HIGH ≥3.55 V and LOW ≤0.95 V (0.4 V margin). At VCC=5.25 V, require HIGH ≥4.075 V and LOW ≤1.175 V (same 0.4 V margin). Recalculate thresholds from the actual measured rail extremes and the exact datasheet; do not assume the supply maximum is 5.25 V unless the regulator tolerance allows it.
- Exercise all 16 binary address combinations and confirm the three devices select the same station index.
- Check address rise/fall time, settling, bounce and crosstalk during channel changes.
- The existing 10 kΩ pull-down draws about 0.45 mA at 4.5 V; verify the PC817 output stage can source this current with margin at temperature and minimum LED current.
- If this test fails, do not raise the MUX supply or alter resistor values blindly. Revisit the interface using the exact part data and measured waveforms.

## 3. Analog pressure path

- Measure each sensor's actual output at 0, 0.7, 1, 2, 3 and 4 bar (or equivalent calibrated voltage points).
- Measure both 12 kΩ / 10 kΩ divider ratios using actual resistor values and the actual MUX module.
- Include MUX on-resistance: TI CD74HC4067 reference is 70 Ω typical / 200 Ω maximum at VCC=4.5 V over −40 to +85 °C. Verify actual module Ron and sensor output impedance; do not treat the nominal 0.4545 ratio as exact.
- Confirm no sensor output, startup transient, open-circuit or short-circuit condition exceeds the MUX or ESP32 ADC safe range.
- Record GPIO34/35 ADC counts vs measured voltage at multiple points; characterize nonlinearity, attenuation, noise and Wi-Fi activity.
- Test all 32 channels, channel-to-channel variation, settling after MUX address changes, and crosstalk from adjacent channels.
- Verify firmware scaling only after the measured hardware transfer is approved. The legacy 5.0/3.3 reconstruction factor is not compatible with the candidate 0.4545 divider without a coordinated firmware calibration update.

## 3.1 ESP32 ADC range and accuracy — reference calculations (classic ESP32 only)

The current firmware uses GPIO34/GPIO35 with 12-bit resolution and `ADC_11db`. This is consistent with ADC1 pins on the classic ESP32 DevKit V1 assumption, but the exact module/SoC marking must be checked before applying these figures.

For the proposed 12.0 kΩ / 10.0 kΩ divider (ideal ratio = 0.454545; inverse gain = 2.2):

| Sensor output | ADC pin voltage (ideal) |
|---:|---:|
| 0.50 V | 0.227 V |
| 0.70 V | 0.318 V |
| 2.00 V | 0.909 V |
| 4.50 V | 2.045 V |
| 5.00 V | 2.273 V |
| 5.25 V | 2.386 V |

Espressif's classic ESP32 documentation gives an approximate most-accurate range of 150–2450 mV for the highest attenuation setting (legacy 11 dB / current naming depends on framework version). The table above places the nominal sensor range and the 5.25 V high-side case inside that approximate range. The 5.25 V case has only about 64 mV nominal headroom to 2.45 V; resistor tolerance, rail/sensor maximum and the actual board's attenuation transfer must be included before declaring margin.

Espressif's ESP32 datasheet reports a calibrated ADC1 total-error range of up to ±60 mV for attenuation setting 3 over 150–2450 mV. Referred through an ideal 2.2 gain, this is up to ±132 mV at the sensor side. With the sensor's nominal 1.0 V/bar sensitivity (0.5–4.5 V for 0–4 bar), that corresponds to approximately ±0.132 bar. Therefore the generic datasheet/calibrated ADC figure alone does **not** guarantee the requested 0.1 bar resolution/accuracy target. Treat 0.1 bar as a display resolution requirement, not proven measurement accuracy. Board-specific multi-point calibration and a complete error budget are mandatory.

The ESP32 reference voltage varies between chips; use the framework's calibrated millivolt API only as a starting point, and verify it against a traceable DMM/precision source on the actual DevKit. Do not infer ADC accuracy from 12-bit code width. The nominal ideal code step is not the same as effective accuracy.

### ADC acquisition and settling test

- Verify the exact ESP32 SoC and Arduino-ESP32 core version; confirm the selected attenuation enum and calibrated conversion behavior for that version.
- Measure actual divider resistors and calculate the actual sensor-to-ADC transfer ratio. Include sensor output impedance, channel series protection resistor (if later approved), MUX R_ON, leakage, cable capacitance and clamp leakage.
- For each station change, record the first ADC conversion separately. Compare first sample vs subsequent samples; discard the first conversion after switching if repeatable settling error is observed. Do not assume four averaged samples remove a systematic first-sample error.
- Sweep the post-address delay from short to long values and determine the minimum delay that meets the project error target under worst-case channel-to-channel voltage steps, cable length, temperature and Wi-Fi activity. The current 500 µs delay is provisional, not a validated guarantee.
- Calibrate each ADC path (GPIO34 upper, GPIO35 lower) independently. Use at least five known sensor-side voltages spanning 0.5–4.5 V, repeat measurements, and retain raw codes, calibrated millivolts, reference DMM values, temperature and rail voltage.
- Convert voltage residuals to pressure error using the actual sensor transfer curve; report offset, gain, nonlinearity, repeatability and worst-case error. If the worst-case error exceeds ±0.1 bar, improve the analog/ADC architecture or explicitly revise the accuracy requirement; do not hide the error with display rounding.

References:
- Espressif ESP32 datasheet, ADC calibration results and attenuation range: https://documentation.espressif.com/ESP32_datasheet_en.pdf
- Espressif ESP-IDF ADC calibration guide: https://docs.espressif.com/projects/esp-idf/en/latest/esp32/api-reference/peripherals/adc/adc_calibration.html
- Arduino-ESP32 ADC API (`analogReadMilliVolts` calibrated millivolt conversion): https://docs.espressif.com/projects/arduino-esp32/en/latest/api/adc.html
- TI CD74HC4067/CD74HCT4067 Rev. D datasheet: https://www.ti.com/lit/ds/symlink/cd74hc4067.pdf

## 4. PLC station-active inputs

- Use a current-limited isolated 24 V source; test at 24 V, 28 V and 30 V.
- Verify active-LOW logic at each station, optocoupler CTR margin, off-state leakage and noise immunity.
- The captured field-side chain is PLC_ACTIVE → 4.7 kΩ 1206 → red indicator LED → PC817 input LED → PLC_RETURN_0V (all series). Measure both LED forward drops and the actual resistor value. As an example, with 2.6 V combined LED drop and a 4.7 kΩ resistor at −5% tolerance, 30 V gives about 6.14 mA and 0.168 W per resistor; 16 simultaneously active channels would dissipate about 2.69 W across the 16 resistors. A nominal 0.25 W 1206 would be at about 67% of its room-temperature rating before thermal derating. Prefer a resistor rated at least 0.5 W at the actual operating temperature, or prove the derated rating of the exact 0.25 W part remains above 0.168 W with suitable margin. Measure the board ambient and resistor body temperature with all 16 channels active. If margin is inadequate, use a higher-power part or split the same total resistance across two series resistors per channel; recalculate voltage and power ratings rather than assuming 30 V is harmless.
- Test all 16 channels active simultaneously; estimate field-return current from measurements (about 98 mA in the illustrative 6.14 mA/channel case at 30 V).
- Verify PLC_RETURN_0V remains isolated from GND_SENSOR and GND_LOGIC; no cable shield or connector contact may create a second bond.
- No debounce capacitors are added in this design; verify noise behavior using the actual PLC signal and cable as requested.

## 5. DS18B20 and I²C ports

- Verify the two DS18B20 probes share one DS18B20_DATA bus with exactly one 4.7 kΩ pull-up to +3V3_LOGIC.
- Record each probe's 64-bit ROM ID and bind UPPER/LOWER by fixed ROM identity, not enumeration order.
- Test both probes connected, each probe disconnected, data shorted low/high and the longest intended cable.
- Verify temperature accuracy, bus rise time, fault reporting and stable UPPER/LOWER assignment.
- The two I²C connectors are currently spare parallel ports. Before attaching devices, calculate aggregate pull-up resistance and bus capacitance; do not add duplicate pull-ups without checking.

## 6. System-level acquisition

- Run all 16 station status channels and 32 pressure channels with Wi-Fi active.
- Compare ESP32 web UI and PC GUI: 16 station states, 32 pressures and only two global temperatures (upper/lower).
- Verify no ADC2/Wi-Fi conflict; pressure acquisition uses ADC1 GPIO34/35.
- Test missing sensor, sensor short, disconnected harness, MUX address fault, PLC signal loss and power cycling.
- Log raw ADC counts, converted pressure, MUX address, station status, temperatures and timestamps for repeatable review.

## 7. Release criteria

Do not approve PCB fabrication until:
- Physical connector and ESP32 footprints are based on measured delivered parts.
- All MUX address HIGH/LOW and analog range tests pass at worst-case rails/temperature.
- Divider/ADC calibration and firmware conversion are jointly verified.
- Power/thermal/fuse and isolation tests pass.
- Full station-by-station continuity and channel-map tests pass.
- PCB DRC, Gerber/drill review and assembly clearances are checked.
