# Pressure calibration voltage-domain interface audit

Status: **confirmed interface ambiguity; no protocol, firmware or hardware change is approved by this audit**.

Branch: `hardware/complete-hierarchical-design`

## 1. Confirmed implementation path

The current firmware path is:

1. GPIO34/GPIO35 read the two pressure MUX common outputs using `analogReadMilliVolts()`.
2. `reconstructMuxVoltage()` multiplies the measured ADC-pin voltage by `TM_MUX_FULL_SCALE_VOLTS / TM_ADC_FULL_SCALE_VOLTS` (currently 5.0/3.3) and clamps the result to 0–5 V.
3. `SensorSnapshot.pressureVoltage[station][nozzle]` stores that reconstructed value.
4. `main.cpp::calibratedPressure()` receives this reconstructed value and applies the saved per-channel 2-point LINEAR or 5-point NON-LINEAR piecewise-linear calibration.
5. The live telemetry field `raw_pressure_voltage` is populated from the same reconstructed value, not the physical ADC pin voltage.

Therefore the value being calibrated and sent as `raw_pressure_voltage` is currently a **reconstructed pressure-sensor-side voltage estimate**. It is not the raw ADC pin voltage, despite the generic variable name and the protocol's current description of calibration points.

## 2. Normative-document conflict

The approved specification DR-27/DR-30 describes a per-channel calibration voltage domain of 0–5 V, and the approved protocol contract v1.2.0 describes calibration points as **“ADC-input volts (0–5 V, after any divider)”**.

The current firmware's actual calibration input is a reconstructed 0–5 V value after applying a fixed 5.0/3.3 multiplier. The hardware candidate divider 12 kΩ / 10 kΩ has an inverse gain of 2.2, so the current reconstruction is not correct for that candidate. There are two separate issues:

- **Terminology / data-contract issue:** the contract calls the calibration coordinate “ADC-input volts”, while the firmware uses a reconstructed sensor-side voltage coordinate. The numeric 0–5 V range suggests the latter, but that intent must not be assumed or silently reinterpreted.
- **Transfer-function issue:** the firmware reconstruction factor does not match the candidate divider. This causes systematic error before per-channel calibration is applied and also affects the reported raw voltage.

A two-point or five-point calibration can mathematically absorb a stable fixed gain/offset error if calibration is performed against the exact same reported coordinate. That does **not** make the raw-voltage field physically correct, does not fix changing rail/tolerance/temperature behavior, and does not validate the analog input safety. The calibration must never hide a wrong or undocumented electrical transfer function.

## 3. Required voltage names and boundaries

Use distinct names in future design/code reviews:

| Quantity | Meaning | Current implementation |
|---|---|---|
| Sensor output voltage | Physical voltage at the pressure sensor output connector, relative to sensor return | Not directly measured |
| MUX common voltage | Voltage at the selected analog MUX common output, before the divider | Not directly measured |
| ADC pin voltage | Physical voltage at ESP32 GPIO34/GPIO35 after divider/protection | Measured by `analogReadMilliVolts()` |
| Reconstructed sensor voltage | Estimate derived from ADC pin voltage and a measured/validated front-end transfer function | Stored in `pressureVoltage[][]`; passed to calibration |
| Calibrated pressure | Result of the per-channel conversion points | Calculated by `calibratedPressure()` |

Do not use “raw ADC voltage”, “raw pressure voltage”, “ADC-input volts” and “reconstructed sensor voltage” interchangeably.

## 4. Proposed resolution for a future explicit decision

The least disruptive interpretation consistent with the existing 0–5 V calibration window and the current firmware structure is:

- Keep the per-channel 2-point / 5-point calibration model.
- Define its x-coordinate explicitly as **reconstructed pressure-sensor output voltage in volts**, measured/referred to the sensor output terminals.
- Define a separate diagnostic field for actual ADC-pin millivolts if needed; do not overwrite the raw/reconstructed field with a different meaning.
- Correct the reconstruction function to use the measured complete analog transfer function, including the final divider, any series resistor, MUX R_ON, and calibration of the ESP32 ADC.
- Preserve the physical ADC-pin measurement as an internal diagnostic value or telemetry field with a distinct name.
- Ensure the PC configuration UI labels the calibration points with the same voltage domain and units as the firmware.
- Clarify in the protocol whether `raw_pressure_voltage` means sensor-side reconstructed voltage or physical ADC-pin voltage. If changing the approved contract, version and migrate it explicitly; do not silently reinterpret existing stored calibration points.

This is a recommendation for a future decision, not an amendment to DR-27, DR-30 or protocol v1.2.0.

## 5. Calibration sequence and test design

For each of the 32 pressure channels:

1. Inject or generate a traceable sensor-side voltage at the sensor connector, referenced to the correct sensor return. Include at least five points across the required 0.5–4.5 V range.
2. Measure simultaneously at the sensor connector, selected MUX input, MUX common output and ESP32 ADC pin using suitable high-impedance instruments.
3. Record +5V_SYS at the sensor distribution node and local connector voltage/ground drop.
4. Record the raw ADC pin millivolts returned by the calibrated ADC API and the reconstructed sensor-side voltage.
5. Fit the approved two-point or five-point calibration in the explicitly defined voltage domain. Keep the raw points, reference-instrument uncertainty and firmware/hardware revision with the record.
6. Validate at independent intermediate points not used for fitting. Report pressure error, repeatability, channel spread, residual nonlinearity and settling after MUX switching.
7. Repeat with Wi-Fi active, realistic harnesses, minimum/nominal/maximum sensor supply and expected environmental conditions.
8. Confirm the PC's calibration form, JSON config payload, ESP32 persisted NVS structure, live telemetry and historical raw-voltage records all use the same voltage-domain definition.

Do not use the sensor's nominal 0.5–4.5 V / 0–4 bar description as an approved calibration curve until the exact sensor part number and manufacturer transfer specification are verified. The existing sensor-agnostic DR-26 requirement and pressure-sensor hardware candidate must be reconciled explicitly.

## 6. Verification and release gates

- Add a unit test for the complete ADC-mV → ADC-pin-volts → reconstructed-sensor-volts transform using the final measured transfer ratio and tolerance bounds.
- Add unit tests for calibration endpoint handling, interpolation in all segments, extrapolation along the end segment (as required by DR-30), invalid/duplicate/non-ascending points, NaN/Infinity rejection and window boundaries.
- Add an integration test proving a known sensor-side input produces the same calibration coordinate and pressure result in ESP32 and PC tooling.
- Ensure out-of-range decisions use the approved 0–5 V calibration domain only after its physical meaning is settled; never clamp the raw voltage to a plausible value.
- Verify all 32 pressure channels retain independent calibration configuration after NVS save/reboot/migration.
- Do not claim ±0.1 bar accuracy from 0.1 bar display resolution or from nominal sensor endpoints. Prove the full system error budget with traceable independent validation.

## 7. Current disposition

**Release blocker:** the physical divider candidate and firmware reconstruction factor are inconsistent.

**Contract clarification required:** “ADC-input volts (0–5 V)” and the firmware's reconstructed sensor-side voltage are not demonstrably the same quantity.

**No change made:** firmware, approved protocol v1.2.0, specification DR-27/DR-30, calibration NVS layout, hardware schematic and component selection remain untouched.
