# Pressure-input protection coordination and powered-off fault audit

Date: 2026-12-12  
Status: **design-gate analysis only; no protection topology or component value is released.**  
Scope: all 32 field pressure inputs, both CD74HC4067 pressure MUXes, two common-output dividers, ESP32 ADC1 pins, +5V_SYS and +3V3_LOGIC power sequencing.

## 1. Present design boundary

The current pressure signal path is:

`RJ11 station output → pressure MUX channel pin → MUX COM → 12 kΩ / 10 kΩ divider → ESP32 GPIO34/GPIO35`.

There are 16 upper and 16 lower sensor outputs. The existing 12 kΩ / 10 kΩ dividers are after the MUXes. They scale the selected COM signal but provide no series impedance or clamp at the 32 field MUX inputs.

The MUX devices are documented as CD74HC4067, powered from +5V_SYS, with /E held low (enabled). The selected analog channels are therefore connected through the MUX to COM during normal operation; do not assume an unused/disabled MUX state provides isolation.

The protection architecture notes already identify BAT54S, per-channel resistance, a post-eFuse +5 V rail and active shunt as candidates. None is approved for fabrication. This audit checks the interactions and fault cases that must be closed before any candidate is promoted.

## 2. Critical clamp-voltage coordination

A BAT54S rail-steering arrangement from a field input to +5V_SYS can limit current, but its upper diode clamps near:

`V_MUX_PIN ≈ V5_PROTECTED + V_F(BAT54S)`.

The TI CD74HC4067 recommended analog-switch range is 0 V to VCC. Its absolute-maximum input clamp range is not a normal operating target. A positive Schottky clamp that leaves the MUX input above VCC may still force current into the MUX's internal protection network. The exact voltage depends on diode current, temperature, rail impedance and device spread.

Therefore all of the following must be established:
- maximum +5V_PROTECTED during normal operation, startup and shutdown;
- BAT54S forward voltage at the minimum and maximum fault current and across temperature;
- maximum MUX input voltage and current during the fault, including the internal clamp path;
- whether the external diode conducts before the internal MUX protection structure with sufficient margin;
- whether the MUX manufacturer's recommended operating limits are maintained, not merely whether an absolute maximum is avoided.

Do not use the generic statement "Schottky clamp protects the MUX" in the release notes unless the measured MUX-pin waveform and current prove it.

## 3. Powered-off and sequencing cases

The pressure cable can remain connected while the motherboard is switched off, while only one rail is present, or while the 5 V converter is in brownout. These cases are different from a powered steady-state test.

Test at minimum:
1. Sensor powered, motherboard +5V_SYS and +3V3_LOGIC off.
2. Motherboard powered, station sensor supply absent.
3. +5V_SYS rises before +3V3_LOGIC.
4. +3V3_LOGIC rises before +5V_SYS, if the actual power architecture permits it.
5. 5 V brownout while a station sensor remains powered.
6. Board shutdown while the sensor outputs are at their maximum normal output.
7. Hot-plug and unplug of one station while all other stations are operating.
8. A single input held at each defined fault voltage while the board is off and while it is on.

For each state, monitor +5V_SYS, +3V3_LOGIC, MUX VCC, MUX channel pin, MUX COM, ESP32 GPIO34/35 and current into each rail. Look for phantom powering, latch-up, partial powering, reverse current and delayed/abnormal startup.

An eFuse reverse-current-blocking feature between the buck and the protected rail does not absorb current injected downstream of the eFuse. The active shunt concept must also have a defined unpowered state; a shunt that is inactive when the board is off cannot be assumed to prevent phantom powering.

## 4. Field connector and ESD boundary

The pressure RJ11 ports are external cable interfaces. They need a defined ESD/transient environment even if the sensor is normally powered by the motherboard.

Before choosing a suppressor, define:
- cable length, routing and whether it leaves the machine enclosure;
- whether the cable can be handled by operators or routed near motors, contactors, heaters or VFD wiring;
- expected ESD test level and coupling method;
- EFT/burst and surge exposure, if the cable is long or leaves the local enclosure;
- whether accidental connection to telephone wiring or 24 V PLC wiring is physically credible.

A TVS selected only by its nominal standoff voltage may have a clamping voltage too high for the MUX. Conversely, a very low-voltage TVS may have excessive leakage/capacitance or conduct during the sensor's legitimate 4.5 V output and supply tolerance. Compare its full I-V curve, dynamic resistance, capacitance, leakage at hot temperature, pulse rating and return path.

Do not connect a generic TVS directly across the 0.5–4.5 V analog signal without checking its leakage at the maximum normal signal and at maximum operating temperature. A suppressor's ground return must go to the intended field/sensor protection return without forcing surge current through the ADC reference trace or the single ground-bond neck.

The RJ11 connector must be labeled **PRESSURE SENSOR ONLY — NO TELEPHONE LINE**. If telephone-line connection is considered a credible misuse case, this design requires a separate telecom-level fault analysis; the present low-voltage sensor clamp concept is not adequate evidence.

## 5. Series-resistor candidate is not yet a protection solution

A per-channel series element is needed in the protection study because the existing divider is downstream of the MUX. The previous 4.7 kΩ / 0.5 W candidate has the following first-order behavior for a 30 V DC fault and an assumed clamp node of 5.3 V:

- current: (30 − 5.3) / 4.7 kΩ ≈ 5.26 mA;
- resistor dissipation: I²R ≈ 0.13 W;
- at 24 V: about 3.98 mA and 0.074 W.

This is not a complete fault calculation. It omits tolerance, actual diode voltage, resistor pulse rating, sensor source impedance, MUX internal clamp behavior and fault duration. The 0.5 W part is not a fuse and must not be expected to open.

The resistor also changes the normal signal transfer and source impedance seen by the MUX. With the existing 12 kΩ / 10 kΩ divider, simply adding 4.7 kΩ per channel changes the ideal sensor-to-ADC ratio from 0.45455 to 0.37453 if the upper divider remains 12 kΩ. The previously studied 7.32 kΩ upper-leg candidate approximately restores the ideal gain, but its settling, tolerance and sensor-source-impedance performance remain unverified.

The 4.7 kΩ candidate also adds source resistance to the MUX input. Test worst-case channel-to-channel voltage steps, sensor output impedance, cable capacitance, MUX on-resistance, leakage and the actual ADC acquisition sequence. A correct DC ratio does not prove dynamic settling or channel-to-channel accuracy.

## 6. ADC-side boundary remains independent

The common-output dividers do not provide comprehensive protection for GPIO34/GPIO35. A failure/open circuit in either divider resistor, a MUX COM transient, a rail-sequencing event or an external injection through the MUX can expose the ADC node to conditions not represented by normal 0.5–4.5 V sensor operation.

For each ADC input, calculate and test:
- maximum ADC node voltage with all resistor tolerances and maximum MUX COM voltage;
- minimum ADC node voltage during negative transients;
- current into/out of ESP32 internal protection structures;
- ESP32 powered-off and 3.3 V brownout states;
- one divider resistor open/short and solder-bridge faults;
- MUX powered/unpowered while ESP32 is powered/unpowered;
- the effect of any added capacitor or clamp on ADC source impedance and settling.

Do not assume the ESP32 internal protection diodes are a field-input protection device. Use the exact Espressif module/chip datasheet limits and a separately calculated external network if the ADC boundary requires it.

## 7. Simultaneous fault and rail-energy cases

If all 32 inputs can be exposed to a common external fault, evaluate the aggregate injection current, not only one channel. The current candidate estimate of approximately 5.26 mA per channel at +30 V corresponds to approximately 168 mA for 32 channels under the simplified clamp assumption.

That aggregate current is injected into the protected +5V_SYS node if upper clamps steer there. The LM2596 buck is not assumed to sink current. The eFuse reverse-blocking function isolates the source side but does not sink current on its load side. The active shunt must be checked for:
- worst-case minimum and maximum threshold;
- maximum injected current and minimum clamp voltage;
- normal rail tolerance and startup overshoot;
- resistor and MOSFET tolerances;
- MOSFET linear safe operating area and thermal impedance;
- shunt stability, hysteresis and fault duration;
- unpowered and brownout behavior;
- recovery after fault removal.

Also evaluate a single clamp short, open clamp, shorted series resistor, open series resistor, shunt MOSFET short/open, comparator failure and eFuse failure modes. Decide which single faults the project requires the design to tolerate; do not claim single-fault safety without this definition.

## 8. Fault-injection bench matrix

Use a current-limited isolated source and a fixture; never inject 24/30 V into a live prototype without a reviewed current limit, probe setup and emergency disconnect.

| Test | Board state | Input under test | Required observations |
|---|---|---|---|
| Normal low/high | powered | 0.5 V / 4.5 V | transfer, leakage, settling, channel accuracy |
| Negative transient | powered | defined negative pulse | MUX pin, clamp current, ADC node |
| Positive transient | powered | defined positive pulse | MUX pin versus VCC, rail injection |
| DC miswire | powered | staged current-limited 12/24/30 V only if in approved fault envelope | resistor/clamp temperature, rail rise, MUX limits |
| Sensor live / board off | unpowered | max normal sensor output | phantom rail voltage and pin current |
| Hot plug | powered | connect/disconnect station | overshoot, undershoot, latch-up, reset |
| Multi-channel injection | powered | one, two, then worst credible simultaneous channels | shunt current, rail regulation and temperature |
| Single component fault | powered/off | open/short each protection element in fixture | safe state and secondary damage |
| ESD/EFT | defined setup | selected IEC test levels | functional status and permanent damage |

Set actual transient waveforms and voltage levels only after the cable environment and product immunity requirement are agreed. The table is a qualification framework, not permission to apply arbitrary high voltage.

## 9. Required release gates

- Exact sensor model/datasheet, output impedance, absolute maximum output and power-off behavior are recorded.
- Exact MUX manufacturer/orderable part and current datasheet are confirmed; no generic module substitutions.
- The 32 field inputs have a complete protection network with normal-signal loading and fault-current calculations.
- The MUX input pin voltage/current stays within the selected design limits for normal, transient and specified fault cases.
- The protected 5 V rail survives single and aggregate clamp injection, including powered-off and brownout states.
- ADC-side protection is independently justified against ESP32 pin limits and all power-sequencing states.
- ESD/EFT/surge requirements and cable exposure are documented and tested.
- Channel accuracy, crosstalk and settling pass with the complete protection components fitted.
- The fault test fixture, current limits, instrument grounding and test records are reviewed and archived.

## 10. Disposition

**HOLD — no protection component is approved for BOM or fabrication.** Keep BAT54S, 4.7 kΩ / 0.5 W series resistance, 7.32 kΩ divider upper legs, TPS25940L-Q1 and active-shunt parts as evaluation candidates only. Do not change the pressure schematic or BOM until the exact sensor/MUX/ESP32 parts, field fault envelope, rail-energy behavior and bench results are available.

Related records:
- `PRESSURE_INPUT_PROTECTION_ANALYSIS.md`
- `PRESSURE_INPUT_PROTECTION_BOUNDARY_AUDIT.md`
- `5V_RAIL_OVERVOLTAGE_PROTECTION.md`
- `ANALOG_GROUND_AND_MUX_RETURN_PATH_AUDIT.md`
- `OPEN_ITEMS.md` H27.
