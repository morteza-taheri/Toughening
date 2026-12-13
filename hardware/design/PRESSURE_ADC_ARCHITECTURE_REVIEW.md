# Pressure ADC architecture review

Status: engineering comparison; **no hardware or firmware architecture is approved by this document**.

Scope: 32 pressure channels (16 upper + 16 lower), selected by two 16:1 analog multiplexers and sampled by the ESP32 DevKit V1 ADC1 inputs on GPIO34/GPIO35. The pressure sensors are specified as 0.5–4.5 V for 0–4 bar. The present design target is 0.1 bar display resolution; this is not yet a demonstrated ±0.1 bar measurement accuracy.

## 1. What the current firmware actually does

The current acquisition implementation:

- selects a station using four GPIO address lines;
- waits a fixed 500 microseconds;
- takes four readings per ADC input using `analogReadMilliVolts()` and averages them;
- configures 12-bit resolution and `ADC_11db` attenuation;
- reconstructs the sensor voltage with the fixed multiplier `5.0 / 3.3`;
- clamps reconstructed values to 0–5 V.

The PlatformIO environment declares `espressif32@6.12.0`, `board = esp32dev`, and `framework = arduino`; it does not explicitly pin the resolved Arduino-ESP32 framework package version. The exact DevKit SoC/board revision and resolved framework must be recorded from the actual build before relying on variant-specific ADC behavior.

### Immediate transfer-function conflict

For the proposed 12 kΩ upper / 10 kΩ lower divider, the ideal divider ratio is 0.454545 and its inverse is 2.2. The present firmware multiplier is approximately 1.515. Thus the firmware's reconstructed value is only about 68.9% of the sensor voltage (approximately −31.1%), before other errors. At a 4.5 V sensor output, the ADC pin would see about 2.045 V, but the current code reconstructs only about 3.10 V.

This is a release blocker. Do not compensate by changing a single constant until the final resistor network, protection components, MUX resistance, ADC loading and tolerances are settled. In particular, a series fault-limiting resistor changes the divider transfer function and must be included in the calculation and calibration.

## 2. Architecture options

| Option | Advantages | Limitations / risks | Current assessment |
|---|---|---|---|
| ESP32 internal ADC, direct from present MUX/divider | Lowest component count; no new bus or power rail; uses existing GPIO34/35 and firmware structure | Classic ESP32 ADC has significant chip-to-chip/nonlinearity/attenuation error; Wi-Fi and supply noise can affect readings; divider and MUX source impedance affect acquisition; calibration required per input path | Keep as baseline candidate, but not yet proven to meet ±0.1 bar |
| ESP32 internal ADC with a buffer after each MUX | Lower source impedance seen by ADC; can isolate ADC sampling capacitance from the MUX/divider; potentially improves settling/repeatability | Does not correct ADC intrinsic transfer error; op-amp input/output range, offset, bias, stability, supply and protection must be checked; two buffers add parts and layout area | Consider only if bench tests identify settling/source-impedance error |
| External dual-channel SPI ADC after the two MUXes | More predictable conversion characteristics may be available; separates pressure measurement from ESP32 ADC calibration; two channels map naturally to upper/lower MUX outputs | Adds IC, SPI wiring, reference/decoupling/layout and driver; still inherits MUX on-resistance, leakage, settling, divider tolerance and sensor errors; input range/reference must match the conditioned signal | Strong alternative if internal ADC fails accuracy/noise tests; choose exact ADC only after requirements and datasheet comparison |
| External ADC per channel or a major front-end redesign | Can reduce multiplexing interactions and potentially improve channel settling | Large increase in BOM, wiring, PCB area and firmware complexity; unnecessary unless measurements show current topology cannot meet requirements | Not justified at this stage |

An external ADC is not automatically accurate merely because it is external. Its reference, INL, offset, gain error, input common-mode/range, acquisition time, source impedance and calibration method must be included. The previously removed ADS1115 must not be silently reintroduced as a default choice.

## 3. Accuracy budget and acceptance criteria

The classic ESP32 datasheet's calibrated ADC error figure is large enough that, when referred through a 2.2:1 sensor-to-ADC gain, it can exceed the 0.1 bar requirement for a 1 V/bar sensor. That datasheet figure is not a prediction of the error on this particular board; it is a warning that nominal 12-bit resolution is not proof of accuracy.

Keep these requirements separate:

- **Resolution:** smallest displayed/incremental pressure step (currently 0.1 bar).
- **Accuracy:** maximum difference from a traceable reference over the operating range (not yet approved; ±0.1 bar must be explicitly confirmed if intended).
- **Repeatability/noise:** spread when the same stable input is measured repeatedly.
- **Response/settling:** time from selecting a different MUX channel until the reading is within the accepted error.
- **Channel-to-channel consistency:** difference between the 32 paths after calibration.

Averaging four conversions can reduce uncorrelated noise; it cannot remove systematic gain/offset error, MUX leakage, divider tolerance, ADC nonlinearity or a consistently biased first conversion.

## 4. Required bench characterization before selecting an architecture

1. Identify the exact ESP32 module/SoC marking, DevKit revision, MUX manufacturer/marking and module schematic. Confirm the MUX supply and actual signal path.
2. Record the resolved PlatformIO package versions from a clean CI/build log, including Arduino-ESP32 and ESP-IDF versions. Preserve this with the test report.
3. Measure the actual divider/protection network and calculate its transfer function including every series resistor, clamp leakage, MUX on-resistance and ADC input loading.
4. Apply a calibrated sensor-side voltage at no fewer than five points spanning 0.5–4.5 V (include endpoints and intermediate points). Test both upper and lower paths independently. Compare against a calibrated DMM/reference.
5. Repeat measurements over multiple channels and repeated scans. Record offset, gain, residual nonlinearity, standard deviation, maximum error and channel spread. Do not derive a single global calibration from one path.
6. Characterize MUX settling using worst-case channel steps (low-to-high and high-to-low), not only adjacent channels. Capture the first conversion separately; compare discard-first, 500 µs, and longer settling delays. Sweep the delay until the result is stable within the accepted error.
7. Repeat with Wi-Fi idle and active, realistic cable lengths, normal sensor supply, and expected temperature/rail variation. Test upper and lower paths simultaneously as used in operation.
8. Test fault and power-sequencing cases separately: sensor disconnected, short to ground, short to supply, ESP32 unpowered while sensor/MUX rails are present, and clamp current/backfeed. ADC accuracy testing does not qualify input protection.
9. Produce a per-path calibration record and validate it on points not used to fit the calibration. Store calibration coefficients with versioning and reject invalid/out-of-range readings rather than silently clamping them to a plausible endpoint.

### Suggested acceptance gate

If ±0.1 bar is the required maximum measurement error, require every path to remain within ±0.1 bar over the defined operating range and environmental conditions, using independent validation points. Allocate margin to sensor accuracy, reference uncertainty, resistor tolerances, ADC/MUX errors and noise; do not spend the entire ±0.1 bar allowance on the ADC alone.

If the requirement is only 0.1 bar display resolution, document the separately accepted accuracy and avoid describing the system as ±0.1 bar accurate.

## 5. Provisional decision

1. Keep the existing internal-ADC topology as the lowest-cost baseline for characterization; do not yet approve it for production.
2. Correct the documented transfer-function mismatch only after the complete analog front end is frozen and measured.
3. First test whether per-path calibration plus appropriate settling and filtering meets the approved accuracy target.
4. Add buffers only if measured source-impedance/settling behavior requires them.
5. Move to an external dual-channel ADC only if internal-ADC characterization fails the target or has insufficient production margin. Select the exact part using a documented datasheet comparison, not by name or nominal bit count.
6. Do not change firmware scaling, add ADC hardware, or alter the removed ADS1115 decision based solely on this comparison.

## 6. Open decisions

- Exact ESP32 SoC/module and DevKit revision.
- Exact resolved Arduino-ESP32 / ESP-IDF versions.
- Exact MUX part and module circuit, including on-resistance and leakage over supply/temperature.
- Final divider and protection topology, resistor values/tolerances and fault-energy path.
- Whether ±0.1 bar is a maximum accuracy requirement or 0.1 bar is only display resolution.
- Required environmental range, scan rate and maximum acceptable channel settling time.
- Calibration storage format, coefficient versioning and field recalibration procedure.

Until these are resolved and bench data is attached, the ADC architecture and pressure measurement accuracy remain **not production-approved**.
