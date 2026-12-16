# PRESSURE_INPUTS Sheet Capture Specification

Status: **32-channel mapping captured; the ProtoFlow schematic/PCB now use two fixed common-output dividers (12 kΩ / 10 kΩ) and no adjustable trimmers. The complete transfer includes the 1 kΩ per-channel series resistor and MUX on-resistance. Bench calibration and protection validation remain open.**

## Channel organization

There are 16 stations and two pressure sensors per station, for 32 analog pressure channels total.

- Upper nozzle sensors: PRESSURE_UPPER_ST01…PRESSURE_UPPER_ST16 → U_MUX_UPPER channels 0…15.
- Lower nozzle sensors: PRESSURE_LOWER_ST01…PRESSURE_LOWER_ST16 → U_MUX_LOWER channels 0…15.
- Each station sensor is powered from +5V_SYS and returns to GND_SENSOR.
- Sensor output nominally spans 0.5–4.5 V for 0–4 bar. Expected operating pressure is approximately 0.7–2 bar; retain the full sensor output range for electrical design and fault analysis.

## Station pressure connector interface — RJ11 6P4C

For each station connector J_STxx, exactly four logical conductors are used:

| Role | Net | Direction |
|---|---|---|
| Upper nozzle pressure output | PRESSURE_UPPER_STxx | Input |
| Lower nozzle pressure output | PRESSURE_LOWER_STxx | Input |
| Supply for both pressure sensors | +5V_SYS | Output |
| Pressure sensor return | GND_SENSOR | Return |

**PLC signals are not part of this RJ11 interface.** PLC_STxx_ACTIVE travels through one of the two separate RJ45 PLC connectors. PLC_RETURN_0V uses the separate KF300-2Pin terminal arrangement and remains isolated from GND_SENSOR and GND_LOGIC. Do not add PLC_ACTIVE or PLC_RETURN nets to J_STxx.

Physical RJ11 contact numbering remains TBD pending the exact jack drawing and harness continuity check.

## ADC and MUX interface

- U_MUX_UPPER common output is conditioned and routed to ESP32 GPIO34.
- U_MUX_LOWER common output is conditioned and routed to ESP32 GPIO35.
- The MUX devices are targeted for +5V_SYS operation; exact IC/module marking and powered-off behavior must be verified.
- Neither ESP32 ADC pin may see more than its verified permitted voltage under normal operation, power sequencing, open/short sensor faults, MUX switching or transients.
- Use ADC1 pins GPIO34/GPIO35 to avoid ESP32 Wi-Fi/ADC2 contention.
- ESP32 ADC measurable range is not equivalent to guaranteed linear accuracy. Calibrate the actual DevKit and characterize attenuation/nonlinearity.

## Preferred conditioning topology — two common-output dividers

The preferred capture candidate is **one fixed divider and protection network on each MUX common output** (two networks total), not 32 per-sensor dividers.

Reasons:
- Keeps the 32 sensor-side harnesses simple and identical.
- Avoids adding 32 separate loads to pressure sensor outputs.
- Reduces resistor/clamp count and makes the two ADC transfer paths easier to characterize.
- The divider is downstream of the selected MUX channel, so each channel is measured through the same bank-level transfer network.

The mux output and ADC network must still be checked for source impedance, switch on-resistance, charge injection, ADC sample-and-hold settling, clamp leakage and channel-to-channel memory. If bench measurements show inadequate settling or crosstalk, add a suitable buffer or revisit per-channel conditioning; do not silently duplicate dividers.

## Implemented fixed divider calculation — not fabrication release

The current ProtoFlow schematic and PCB use one fixed divider on each MUX common output:
- R46 / R74: 12.0 kΩ, 1%, from MUX common output to ADC node.
- R47 / R75: 10.0 kΩ, 1%, from ADC node to GND.
- Each selected pressure channel includes a **1 kΩ per-channel series resistor** (R5…R36) before the MUX input.
- Include the CD74HC4067 switch resistance in the total path: TI Rev. D gives 70 Ω typical and up to 200 Ω over the stated −40…+85 °C range at VCC = 4.5 V. The exact module IC and its actual RON must be confirmed.

Nominal effective transfer ratio:
- (10k / (12k + 1k + 70Ω + 10k) = 0.43346).
- Nominal inverse reconstruction gain: **2.307**.
- 4.5 V sensor output maps to approximately **1.951 V** at the ESP32 ADC.
- The expected 1.2–2.5 V sensor range (about 0.7–2.0 bar for the nominal 0.5–4.5 V / 0–4 bar sensor) maps to approximately 0.520–1.084 V.
- A 0.1 bar step corresponds to about **43.3 mV** at the ADC node before ADC calibration and sensor error.
- A 5.25 V high-side/fault case maps to approximately **2.276 V nominal**.
- With 1% resistor tolerances and MUX RON between 0 and 200 Ω, the calculated ratio envelope is approximately 0.426–0.440; the 5.25 V case therefore remains below approximately **2.31 V**. This calculation excludes additional sensor-output impedance, clamp leakage, transient overshoot and module-to-module variation.
- The nominal divider Thevenin resistance at the ADC node is approximately 5.67 kΩ; a 10 nF capacitor would therefore have a first-order time constant near 56.7 µs.

The two 10 kΩ adjustable trimmers MT1/MT2 have been removed from the schematic and PCB. They are not part of the production signal path. The fixed 12 kΩ / 10 kΩ divider and the per-channel 1 kΩ resistor are now represented consistently in the board and firmware. Firmware uses the nominal 2.307 reconstruction gain; final per-board calibration remains mandatory.

This fixed ratio keeps the 5.25 V high-side case below the approximate 2.45 V upper boundary often quoted for the classic ESP32 ADC at its highest attenuation, but that is not a safety certification. Confirm the exact ESP32 SoC, attenuation range, ADC transfer, rail tolerance and transient envelope. The 0.1 bar figure is a display-resolution target, not guaranteed measurement accuracy.

## Protection and filtering

- Select the clamp device only after verifying the exact part number, pinout and datasheet. BAT54S and BAT54C are not interchangeable pin-for-pin assumptions.
- Place current-limiting impedance and clamps so faults cannot inject uncontrolled current into +3V3_LOGIC or an unpowered ESP32 rail.
- A 10 nF capacitor at each ADC node is a useful first bench candidate, not yet a frozen value: with the nominal 5.45 kΩ divider Thevenin resistance its first-order time constant is about 54.5 µs, so the current 500 µs MUX settle delay is about 9.2 time constants. Recalculate if a series resistor or buffer is added, then verify step response and crosstalk on the actual board. Do not fit it without checking stability and settling.
- Verify the selected MUX powered-off behavior and whether sensor voltage can inject current into an unpowered +5V_SYS rail.
- Add test points for MUX_UPPER_OUT, MUX_LOWER_OUT, PRESSURE_UPPER_ADC and PRESSURE_LOWER_ADC.
- Keep analog return current paths controlled. Show the intentional single-point GND_SENSOR-to-GND_LOGIC/ESP32 ADC reference bond explicitly on the POWER sheet. PLC_RETURN_0V must remain isolated from both.
- Avoid routing pressure analog signals adjacent to the ESP32 Wi-Fi antenna, buck converter switch nodes or high-current PLC/LED paths.

## Capture checklist

1. Show 32 separately named pressure nets and correct upper/lower MUX channel mapping.
2. Show +5V_SYS and GND_SENSOR on each of the 16 station RJ11 connectors.
3. Keep PLC_STxx_ACTIVE and PLC_RETURN_0V off the station pressure RJ11 connectors.
4. Show two common-output divider/protection paths and annotate the candidate ratio 10k/(12k+10k), explicitly marked **engineering candidate — verify before release**.
5. Add test points for both conditioned ADC signals and analog reference.
6. Mark unresolved protection values/footprints as TBD rather than guessing.
7. Export netlist and assert all 32 sensor outputs reach the intended MUX input and no station channels are swapped.
8. Verify the physical pressure RJ11 contact numbering against the exact delivered jack and harness.

## Required calculations and bench evidence

- Divider ratio worst case using maximum sensor output, +5V_SYS tolerance, resistor tolerances and ADC safe/accuracy range.
- Sensor output loading and MUX on-resistance/leakage.
- Clamp current for normal and credible fault cases, including ESP32 unpowered.
- ADC source impedance, sampling behavior, settling after channel changes and any proposed capacitor time constant.
- Calibration error, noise, channel-to-channel crosstalk and scan repeatability.
- Full 32-channel scan while Wi-Fi is active.


## MUX on-resistance contribution (TI reference, not module proof)

The TI CD74HC4067 Rev. D datasheet lists 70 Ω typical and 200 Ω maximum switch on-resistance at VCC = 4.5 V over −40 to +85 °C. If the actual module uses this device and the sensor output impedance is small, a conservative 200 Ω series contribution ahead of the 12.0 kΩ upper divider resistor changes the nominal ratio from 10k/(12k+10k) = 0.45455 to 10k/(12.2k+10k) = 0.45045 (about 0.9% lower relative). This is not a replacement for measuring the actual module and sensor output impedance; RON is signal-dependent and clone modules may differ. Include this effect in the bench calibration and verify channel-to-channel variation. Reference: https://www.ti.com/lit/ds/symlink/cd74hc4067.pdf
