# +5V Pressure-Input Clamp Energy and Power-Off Review

**Status: engineering study / no topology approved for fabrication**  
**Date: 2026-12-12**  
**Scope:** 32 pressure-signal inputs, their external clamps, the CD74HC4067 MUX supply, and behavior when +5V_SYS is unloaded or unpowered.

## 1. Purpose and current candidate

The present pressure-input study evaluates a per-channel 4.7 kΩ, 0.5 W flameproof series resistor and a BAT54S dual-diode clamp (pin 1 to GND_SENSOR, pin 3 to protected signal, pin 2 to +5V_SYS). The common divider is being recalculated around 7.32 kΩ / 10.0 kΩ to preserve approximately the previous sensor-to-ADC gain.

This is **not an approved circuit**. The BAT54S upper diode transfers fault energy into +5V_SYS. The LM2596 buck module is not assumed to sink current. The design therefore needs a deliberate energy destination and a defined powered-off state.

## 2. Fault-current envelope (illustrative)

Assuming a sustained +30 V fault at one pressure input and a protected node near 5.3 V:

- Per-channel current: (30 V - 5.3 V) / 4.7 kΩ = approximately 5.26 mA.
- Per-channel resistor dissipation: approximately 0.13 W.
- 32 simultaneous faults: approximately 168 mA injected into +5V_SYS.
- If the clamp node were held near 5.3 V, the clamp network would transfer approximately 0.89 W to the rail in aggregate (before considering the distribution of energy and actual clamp voltage).

These are first-order DC calculations, not a validated fault waveform. They omit resistor tolerance, diode I-V/temperature, rail impedance, cable transients, connector contact behavior and source current limiting. The 0.5 W resistor is an evaluation candidate, not a fuse.

## 3. Why no 5 V shunt part is selected yet

A shunt placed directly across +5V_SYS must satisfy conflicting requirements:

1. It must remain effectively off over the highest legitimate +5V_SYS voltage, including regulator tolerance, startup overshoot, ripple and temperature.
2. It must hold the rail below the safe maximum for the MUX and every other device connected to that rail.
3. It must absorb the credible injected current (up to the aggregate fault envelope above) for the required fault duration, including with the normal load absent.
4. Its tolerance, knee current, dynamic resistance and wiring inductance must be included. A nominal Zener voltage alone is not a clamp-voltage guarantee.
5. It must not cause the buck converter to enter an unstable, repetitive hiccup or thermal overload state.
6. Its failure mode must not leave the rail unprotected or create a fire/overheating hazard.

A nominal 5.1 V Zener can begin conducting too close to a nominal 5 V rail once tolerance and knee behavior are considered. A nominal 5.6 V Zener may allow the rail to rise too high for a 5 V-connected device before it absorbs the fault current. A generic “5 V TVS” commonly has a clamping voltage substantially above its standoff voltage; its part number and full I-V curve are essential. Therefore no generic Zener/TVS value is approved by this review.

## 4. Candidate architectures to evaluate

### A. BAT54S injection into +5V_SYS plus a centralized shunt

Advantages:
- Retains a simple per-channel clamp and a common protected rail.
- A single shunt can be sized and thermally managed centrally.

Risks / proof required:
- Shunt must handle worst-case simultaneous injection and no-load operation.
- Shunt threshold must coordinate with normal rail tolerance and all +5V_SYS device limits.
- Verify buck stability, startup and shutdown with shunt connected.
- Verify the shunt's open-circuit and short-circuit failure consequences.
- Verify powered-off injection does not raise +5V_SYS or back-power the buck, sensors, MUX, ESP32 or 3.3 V rail.

### B. Per-channel clamp to GND_SENSOR (no injection into +5V_SYS)

Advantages:
- Avoids deliberately pumping fault current into the 5 V supply.
- Fault energy can be returned locally to the signal reference.

Risks / proof required:
- A clamp voltage low enough to protect the MUX may load or distort a legitimate 0.5–4.5 V sensor output.
- A low-voltage Zener's tolerance, leakage and knee current may be incompatible with the 4.5 V normal maximum.
- A TVS's actual clamp voltage at a few milliamps may be much higher than its nominal marking.
- Verify sensor output impedance, accuracy, leakage, temperature and fault duration.
- A clamp to GND_SENSOR does not by itself protect against a fault that raises the local ground reference or injects current through other paths.

### C. Separate, deliberately designed clamp rail

A dedicated clamp/reference rail could isolate fault energy from the ordinary sensor supply, but it is not automatically safe. It would need a defined maximum voltage, shunt capacity, discharge path, power-off behavior and proof that the MUX input remains within its recommended range relative to its actual VCC. Do not connect this rail to +5V_SYS or MUX VCC without a complete power-tree review.

### D. Protection device with controlled disconnect

A fuse, qualified fusible resistor, current-limiting switch or other disconnect element may prevent a sustained miswire from feeding the clamp indefinitely. This is a separate protective function: an ordinary resistor must not be described as a fuse. Any disconnect solution needs its actual time-current or fault-response data and must coordinate with the sensor, cable and connector fault envelope.

## 5. Powered-off / phantom-power analysis

The BAT54S upper clamp can conduct whenever a pressure input is above the unpowered +5V_SYS rail by a diode drop. With the candidate 4.7 kΩ resistor and a +30 V fault, the simplified current is approximately (30 V - 0.3 V) / 4.7 kΩ = 6.3 mA if the rail is near 0 V. Across many channels this can raise the unpowered rail or feed current into devices through their supply/input structures.

Required checks:
- Apply a current-limited sensor-input voltage with +24 V board input absent and +5V_SYS at 0 V.
- Measure +5V_SYS, MUX VCC, ESP32 3V3, GPIO34/35 and all relevant device supply pins.
- Confirm no device is partially powered outside its specified power sequence.
- Repeat with one input and the credible maximum number of simultaneous inputs.
- Measure discharge time after removing the fault and verify no latch-up or unexpected restart.
- Repeat during normal power-down and brownout, not only from a fully discharged state.

Until these tests are passed, the BAT54S-to-+5V_SYS topology must be considered capable of phantom powering and remains unapproved.

## 6. Measurements and evidence required before selecting a topology

1. Identify the exact pressure-sensor manufacturer and model; obtain output impedance, output short-circuit behavior, maximum output voltage, supply range and whether its output is protected against 24/30 V miswiring.
2. Identify the exact CD74HC4067 manufacturer/marking and confirm its recommended operating conditions.
3. Measure +5V_SYS minimum, maximum, startup overshoot, ripple and shutdown waveform at the MUX pins with the real buck module and representative load.
4. Characterize each candidate clamp's I-V curve at minimum/maximum temperature and actual fault current; include tolerance and dynamic resistance.
5. Test one-channel and multi-channel faults with a current-limited source, including 24 V and 30 V sustained cases only under controlled bench conditions.
6. Test the powered-off and brownout cases in Section 5.
7. Verify resistor working voltage, overload/pulse rating, flame behavior and thermal derating; do not infer fuse behavior from wattage.
8. Measure analog accuracy, settling after every MUX address change, cross-channel memory, cable-capacitance effects and ADC acquisition behavior across all 32 channels.
9. Record rail current and temperature of the buck, clamp/shunt, series resistors and connectors during worst-case tests.

## 7. Design hold points

- Do not allocate or mark the 32 BAT54S devices and 32 series resistors as approved BOM parts.
- Do not update the KiCad schematic to present this candidate as finalized.
- Do not alter firmware scaling until the complete assembled sensor-to-ADC transfer is measured.
- Do not release PCB/Gerbers for fabrication until the energy path, power-off behavior and analog settling are closed with documented measurements.

## 8. Decision

**Selected architecture for further schematic development:** LM2596 → TPS25940-Q1 eFuse → protected +5V_SYS, with a precision active shunt across the protected rail. The eFuse disconnects a converter-originated overvoltage and blocks reverse current toward the converter; the active shunt absorbs downstream BAT54S clamp injection. This does not approve the part values or the pressure-input clamp network. Obtain exact sensor/MUX data and measured rail/load envelopes, calculate the eFuse settings and shunt SOA/thermal design, then validate powered-on, powered-off and multi-channel faults. If this cannot satisfy the MUX input limits, replace the BAT54S rail-injection concept.
