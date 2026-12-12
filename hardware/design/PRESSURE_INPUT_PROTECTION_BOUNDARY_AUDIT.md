# Pressure Input Protection — Boundary Audit and Design Gate

Status: **open hardware design gate; no protection network is released for BOM or fabrication.**
Branch: `hardware/complete-hierarchical-design`
Scope: 32 pressure-sensor outputs, two CD74HC4067 16:1 analog MUX banks, common-output dividers, ESP32 ADC1 inputs, and the +5V_SYS fault-energy path.

## 1. Confirmed present schematic topology

The current `hardware/kicad/PRESSURE_INPUTS.kicad_sch` captures only two common-output dividers:

- Upper: `MUX_UPPER_OUT → 12 kΩ (upper leg) → PRESSURE_UPPER_ADC → 10 kΩ → GND_SENSOR`.
- Lower: `MUX_LOWER_OUT → 12 kΩ (upper leg) → PRESSURE_LOWER_ADC → 10 kΩ → GND_SENSOR`.
- The ADC nodes route to ESP32 GPIO34 and GPIO35.
- Test pads are called for at both MUX outputs, both ADC nodes and GND_SENSOR.

The schematic does not show a per-channel series impedance or a protection component at any of the 32 sensor-to-MUX input pins. The common-output divider is downstream of each MUX. It therefore scales the selected signal for the ESP32 ADC but **does not protect the MUX channel pins** against a sensor-port overvoltage, miswire, ESD event or powered-off fault.

This is a confirmed schematic-level observation, not a statement that a specific fault has already occurred.

## 2. Keep the protection boundaries separate

There are three distinct electrical boundaries:

1. **Field connector → MUX channel pin:** protects each sensor output and MUX input against credible cable/connector faults. A component placed only after the MUX cannot protect this boundary.
2. **MUX common output → ESP32 ADC pin:** the 12k/10k divider scales the normal signal. ADC-pin protection must still account for divider failure, MUX switching transients, clamp leakage, GPIO injection limits and ESP32 unpowered states.
3. **Clamp current → +5V_SYS / power system:** any rail-steering clamp can inject current into the 5 V rail. The buck converter must not be assumed to sink that current. A downstream shunt/eFuse arrangement, if selected, must be sized for the actual aggregate fault current and powered-off behavior.

Do not treat one protection element as satisfying all three boundaries.

## 3. Candidate protection architectures — comparison only

### A. Per-channel series resistor plus low-leakage clamp

Place a calculated series resistor at each sensor input, close to the connector or MUX pin as layout permits, and select a clamp arrangement based on the exact MUX recommended operating limits and absolute maximum ratings.

Advantages:
- Limits current entering the MUX input during a defined fault.
- Makes the fault path local and repeatable across all 32 channels.

Risks:
- Resistor value must be calculated against sensor output impedance, normal signal error, MUX leakage, MUX on-resistance, scan settling and fault energy.
- A clamp to +5V_SYS transfers energy into the rail and does not solve the rail-energy problem.
- A clamp to GND_SENSOR may still expose the MUX to an excessive positive voltage unless a valid upper clamp is also provided.
- Clamp capacitance/leakage and resistor/MUX interaction can create channel-dependent settling errors.

### B. BAT54S rail clamp candidate

The stock BAT54S devices are not yet an approved allocation. Verify the exact manufacturer datasheet, package pinout, common-node orientation, reverse leakage, capacitance, forward voltage at the actual current and temperature, and maximum ratings.

A BAT54S arrangement that steers positive fault current into +5V_SYS must be treated as a current-injection network. It is not a standalone solution. A 32-channel simultaneous-fault analysis, rail clamp/shunt, eFuse coordination, unpowered-board behavior and thermal limits are required before it can be accepted.

Do not substitute BAT54C assumptions for BAT54S. Do not infer pinout from a generic symbol.

### C. Clamp to a dedicated protection rail

A separate clamp rail may reduce direct loading of +5V_SYS, but it creates another rail whose startup, discharge, energy absorption, fault current and interaction with the MUX supply must be designed. It is not automatically safer or simpler.

### D. No clamp / series impedance only

This may be acceptable only if the documented credible fault envelope, sensor output stage, cable environment and MUX input ratings show that the series impedance alone keeps all pin currents and voltages within safe limits. It must not be assumed from normal 0.5–4.5 V operation.

## 4. Required calculations before selecting values

For each candidate, calculate and document:

- Normal sensor range and worst-case sensor output including supply tolerance, output tolerance and startup.
- Sensor output impedance and maximum source/sink current.
- Maximum normal voltage and fault voltage at the connector.
- Per-channel series-resistor voltage, power, pulse energy and derating.
- Clamp current at minimum and maximum clamp forward voltage, resistor tolerance and rail voltage.
- MUX input voltage/current against recommended operating conditions and absolute maximum ratings; do not use absolute maximum as a normal design target.
- Aggregate current for 1, 2, 16 and 32 simultaneous faults.
- +5V_SYS rise, shunt dissipation, eFuse behavior and energy during both powered and unpowered states.
- MUX leakage, clamp leakage and sensor source impedance effects on the ADC transfer.
- Worst-case channel switching and settling, including cable capacitance and the first ADC conversion after address change.
- ESP32 ADC pin voltage during single faults, multiple faults, rail sequencing and ESP32 unpowered conditions.

A per-channel resistor candidate of 4.7 kΩ / 0.5 W and a revised common divider upper leg near 7.32 kΩ with 10 kΩ lower leg has appeared in prior engineering notes. It is **not approved**. The nominal ratio is close to the existing 12k/10k ratio, but actual behavior must include MUX on-resistance, resistor tolerance, sensor output impedance, clamp leakage and ADC acquisition. Do not place these values in the released BOM until the calculations and tests pass.

## 5. Required bench test matrix

Use a current-limited, isolated and appropriately rated test setup. Do not apply uncontrolled faults to the ESP32 or production machine.

1. Identify and photograph the exact sensor, MUX IC/module and BAT54S part markings.
2. Characterize each sensor output impedance and transfer at normal operating points.
3. Measure the unprotected baseline at connector, MUX channel, MUX COM and ADC node.
4. Inject controlled, current-limited single-channel faults at the agreed maximum fault voltage and duration. Monitor MUX input, +5V_SYS, ADC node and component temperature.
5. Repeat for simultaneous channels only after single-channel tests establish a safe limit; scale through 2, 16 and the justified worst-case channel count.
6. Repeat with +5V_SYS absent, ESP32 unpowered, brownout and different rail startup/shutdown sequences. Monitor phantom powering and current into every rail.
7. Verify normal 0.5–4.5 V transfer on all 32 channels before and after fault testing.
8. Measure channel-to-channel crosstalk, leakage, noise and settling at low-to-high and high-to-low voltage steps.
9. Repeat at minimum/nominal/maximum rail and the intended temperature range.
10. Retain oscilloscope captures, DMM readings, exact part markings and pass/fail limits with the hardware revision.

## 6. Release criteria

Do not freeze the pressure-input schematic or release PCB fabrication until:

- The credible connector fault envelope is explicitly defined.
- Exact MUX and sensor part numbers/datasheets are verified.
- The 32-channel protection boundary is implemented or a documented engineering decision justifies omission.
- The +5V_SYS injection-energy path and unpowered behavior are proven.
- All component ratings and tolerances are calculated with margin.
- The analog transfer and settling meet the approved accuracy/response requirements on all 32 channels.
- ERC, netlist checks, PCB DRC and physical pinout review pass.
- Prototype bench evidence is recorded.

## 7. Immediate disposition

**Current design is a logical signal-conditioning schematic, not a protected 32-channel field-input design.** The two 12k/10k common-output dividers do not provide per-channel MUX input protection. BAT54S rail clamps remain a candidate only and cannot be approved independently of the 5 V rail-energy design.

No schematic values, firmware scaling, sensor fault limits or BOM allocations are changed by this audit.
