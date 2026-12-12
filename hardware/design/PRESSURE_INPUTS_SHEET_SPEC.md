# PRESSURE_INPUTS Sheet Capture Specification

Status: **channel architecture defined; divider/protection values deliberately TBD pending calculation and selected mux/ESP32 constraints**.

## Channel organization

There are 16 stations and two pressure sensors per station, for 32 analog pressure channels total.

- Upper nozzle sensors: PRESSURE_UPPER_ST01…PRESSURE_UPPER_ST16 → U_MUX_UPPER channels 0…15.
- Lower nozzle sensors: PRESSURE_LOWER_ST01…PRESSURE_LOWER_ST16 → U_MUX_LOWER channels 0…15.
- Each station sensor is powered from +5V_SYS and returns to GND_SENSOR.
- Sensor output nominally spans 0.5–4.5 V for 0–4 bar. Expected operating pressure is approximately 0.7–2 bar; retain the full sensor output range for electrical design and fault analysis.

## Per-channel connector interface

For each station connector J_STxx:
- PRESSURE_UPPER_STxx: upper pressure output.
- PRESSURE_LOWER_STxx: lower pressure output.
- +5V_SYS: supply to both sensors.
- GND_SENSOR: sensor return.
- PLC_STxx_ACTIVE: isolated field-side PLC signal; not an analog signal.
- PLC_RETURN_0V: dedicated field-side return for the PC817 input loop; never join to GND_SENSOR or GND_LOGIC.

Physical connector contact numbering remains TBD pending exact jack drawing and harness continuity check.

## ADC interface

- U_MUX_UPPER common output is conditioned and routed to ESP32 GPIO34.
- U_MUX_LOWER common output is conditioned and routed to ESP32 GPIO35.
- Neither ESP32 ADC pin may see more than its verified permitted voltage under normal operation, power sequencing, open/short sensor faults, MUX switching, or transient conditions.
- ESP32 ADC input range is not equivalent to a guaranteed accurate linear measurement range. Use calibration and characterize attenuation/nonlinearity on the actual DevKit.
- Do not assume a nominal 3.3/5.0 divider ratio unless the selected resistor values produce that ratio within tolerance and the worst-case sensor/mux output remains below the safe ADC limit with margin.
- The current firmware's fixed 5.0/3.3 reconstruction multiplier is provisional and must be updated if the final divider ratio differs. Store/derive the measured ratio as an explicit calibration constant, not an undocumented assumption.

## Conditioning topology decision

Two possible approaches must be compared before schematic capture:

1. **One divider/protection network per mux common output (2 networks total):** low component count and no additional loading on each pressure sensor, but the mux output sees the divider and ADC sampling capacitor. Validate source impedance, settling, channel-to-channel charge injection and clamp leakage. Add buffering only if measurements show it is required.
2. **One divider/protection network per sensor channel (32 networks):** lower source impedance at the mux inputs and independent channel protection, but increases BOM, tolerance spread and sensor loading. Validate sensor output drive capability and component count.

Do not mix the two approaches or duplicate dividers unintentionally. The selected topology must be reflected in both schematic and firmware scaling.

## ADC range and divider design gate

The firmware uses the classic ESP32 DevKit ADC1 pins GPIO34/GPIO35 with `ADC_11db`. Espressif's Arduino-ESP32 documentation lists a measurable range of approximately 150 mV to 3.1 V for the classic ESP32 at 11 dB attenuation; this is a measurement range, not a guarantee of best linearity at the endpoints. Design the divider against the actual ESP32 silicon/board revision and keep the worst-case ADC voltage below the chosen accuracy target with margin. Do not design for 3.3 V merely because the logic rail is 3.3 V.

For preliminary comparison only, a divider ratio near 0.45 would map a 5.25 V fault/high-side case to about 2.36 V at the ADC, leaving headroom below the documented 3.1 V measurement ceiling. This is **not a released resistor selection**: calculate with the measured maximum +5V_SYS, sensor output fault cases, resistor tolerance/tempco, mux leakage/on-resistance, clamp leakage, ADC sampling behavior and required pressure accuracy. A 12 kΩ series / 10 kΩ lower-leg pair is only an illustrative ratio example (10/22 ≈ 0.455), not an approved BOM value.

The current firmware reconstruction constant `5.0/3.3` is incompatible with any divider other than exactly 0.66. The actual transfer function must be represented explicitly as `V_MUX = V_ADC / divider_ratio` and calibrated per assembled channel/bank. Do not update the firmware multiplier until the final measured divider ratio and calibration method are approved.

## Protection

- Clamp design must be based on the selected diode's exact datasheet and pinout; BAT54S and BAT54C are not interchangeable pin-for-pin assumptions.
- Place series impedance and clamps so fault current is limited into the actual protection rails without back-powering an unpowered ESP32.
- Verify the selected mux's powered-off behavior and whether sensor voltage can inject current into an unpowered +5V_SYS rail.
- Keep analog return current paths controlled; show the intentional single-point GND_SENSOR-to-GND_LOGIC/ESP32 ADC reference bond explicitly on the POWER sheet. PLC_RETURN_0V must remain isolated from both.
- Avoid routing pressure analog signals adjacent to ESP32 Wi-Fi antenna, buck converter switch nodes, or high-current LED/PLC paths.

## Capture checklist

1. Show 32 separately named pressure nets and the correct upper/lower mux channel mapping.
2. Show +5V_SYS and GND_SENSOR on each station connector.
3. Keep PLC_STxx_ACTIVE and PLC_RETURN_0V isolated from analog sensor ground.
4. Show the two common-output ADC conditioning paths and clearly mark the chosen divider ratio.
5. Add test points for both conditioned ADC signals and analog reference.
6. Mark unresolved values/footprints as TBD rather than guessing.
7. Export netlist and test that all 32 sensor outputs reach the intended mux input and no station channels are swapped.

## Required calculations and bench evidence

- Divider ratio worst-case using sensor output max, +5V_SYS tolerance, resistor tolerances and ADC safe limit.
- Sensor loading from any input-side divider.
- Clamp current for normal and credible fault cases.
- Mux on-resistance, leakage, charge injection and output settling.
- ADC attenuation range, calibration error, noise and channel-to-channel crosstalk.
- Full 32-channel scan while Wi-Fi is active.
