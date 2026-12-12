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
