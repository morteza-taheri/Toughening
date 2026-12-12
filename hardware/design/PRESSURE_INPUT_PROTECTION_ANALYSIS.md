# Pressure Input Protection — BAT54S Evaluation

Status: **analysis only; no protection component is yet allocated in the schematic.** The current pressure path is sensor connector → 16:1 MUX input → MUX common output → 12 kΩ / 10 kΩ divider → ESP32 ADC. The divider is after the MUX and therefore does not protect the MUX channel pins.

## 1. What the stocked BAT54S actually is

The manufacturer datasheet identifies BAT54S as a dual **series-connected** Schottky pair, not the common-cathode BAT54C or common-anode BAT54A variant.

For the Nexperia BAT54S SOT-23 pinout:
- Pin 1 = A1, anode of diode 1.
- Pin 3 = K1/A2, the internal series junction (cathode of diode 1 and anode of diode 2).
- Pin 2 = K2, cathode of diode 2.
- Datasheet headline limits include 30 V repetitive reverse voltage, 200 mA forward current and up to 0.8 V forward drop at 100 mA.

Manufacturer reference: https://assets.nexperia.com/documents/data-sheet/BAT54S.pdf

**A BAT54S can form a two-rail clamp when connected in the correct orientation:**
- Pin 1 → GND_SENSOR
- Pin 3 → pressure signal
- Pin 2 → +5V_SYS

This makes diode 1 conduct for a sufficiently negative signal and diode 2 conduct for a signal above +5V_SYS. It is not pin-compatible with BAT54A or BAT54C. Confirm the exact manufacturer, package and top marking before using this mapping.

## 2. Why one BAT54S per channel is only a candidate

There are 32 pressure signals, so the 32 stocked BAT54S parts could theoretically provide one rail-clamp pair per channel. However, a clamp diode alone does not define a safe fault-current path:

- A series/current-limiting element is needed to keep sustained overvoltage from exceeding the diode, sensor output, PCB trace or +5V rail limits.
- A positive clamp injects current into +5V_SYS. The LM2596 regulator may not sink that current; consider rail back-feed and power-off sequencing.
- The BAT54S clamp does not provide telephone-line protection. The pressure ports use RJ11 6P4C connectors; a telephone line must never be connected.
- Schottky leakage and capacitance can affect high-impedance or fast-settling analog nodes. Verify actual sensor output impedance, MUX leakage and channel settling.
- The 12 kΩ / 10 kΩ divider is downstream of the MUX and cannot limit current into an upstream MUX input fault.

## 3. Series-resistor trade-off

Illustrative values for a positive fault clamped near +5.3 V (actual clamp voltage depends on current and temperature):

| Per-channel series resistor | Approx. current at 24 V fault | Approx. current at 30 V fault | Approx. resistor power at 30 V |
|---:|---:|---:|---:|
| 1.0 kΩ | 18.7 mA | 24.7 mA | 0.61 W |
| 2.2 kΩ | 8.5 mA | 11.2 mA | 0.28 W |
| 4.7 kΩ | 4.0 mA | 5.3 mA | 0.13 W |

These are simple DC estimates, not a complete protection design. A 4.7 kΩ series resistor ahead of the MUX would add to the 12 kΩ divider upper leg and change the nominal ratio from 0.4545 to about 0.3745. A coordinated divider-value change could restore the desired ratio, but would require new calculations, BOM quantities and ADC calibration. Telephone-line ringing or other high-voltage AC faults are outside this simple estimate and need a different protection approach.

## 4. Decision gates before allocating the 32 parts

1. Verify the exact BAT54S manufacturer and top marking; confirm SOT-23 orientation and pinout from that manufacturer's datasheet.
2. Confirm whether RJ11 pressure ports could realistically be connected to a telephone line or other external voltage source. Add clear PCB silkscreen: **PRESSURE SENSOR ONLY — NO TELEPHONE LINE**.
3. Obtain the pressure sensor's output impedance, absolute maximum output, short-circuit behavior and power-off behavior.
4. Define the fault cases to protect against: ESD/transients only, accidental 24 V DC, or telephone-line/ringing voltage. These require different protection levels.
5. Select the series impedance and rail-energy path; verify diode current, resistor pulse/continuous power, +5V_SYS back-feed and power-off behavior.
6. Recalculate the divider including series resistor and MUX on-resistance; validate the complete path on the bench before updating firmware scaling.

Until these gates are closed, keep all 32 BAT54S devices listed as **unallocated stock** and keep the schematic protection network marked TBD.


## 5. Updated series-resistor decision — do not use resistor wattage as a fuse

The user's preference is to make every pressure input more fault-tolerant and to use a low-power series resistor so that a severe fault is interrupted. The safety review distinguishes two functions:

- A **series resistor** limits current and dissipates energy. Its wattage rating does not define a repeatable trip current or safe-open behavior.
- A **fusible resistor** is a specifically safety-qualified component with documented fusing characteristics, flame behavior and overload curves. An ordinary 0805/1206 resistor selected to be under-rated is not an acceptable substitute. It may crack, char, arc or fail short rather than open cleanly.

Do not intentionally undersize ordinary resistors or claim that they provide fuse protection. If a sacrificial open-circuit function is required, specify a real fuse or manufacturer-rated fusible resistor after defining the fault current/time profile.

### 5.1 Loading impact of a per-channel series resistor

With the existing 12 kΩ / 10 kΩ common-output divider, a series resistor at each connector is electrically in series with the upper divider leg for the selected channel. Ignoring sensor source impedance and MUX on-resistance for this first-order calculation:

| Per-channel series resistor | Effective upper leg | ADC ratio 10k/(upper+10k) | Change vs 12k/10k |
|---:|---:|---:|---:|
| 0 Ω | 12.0 kΩ | 0.45455 | baseline |
| 220 Ω | 12.22 kΩ | 0.45005 | −0.99% |
| 330 Ω | 12.33 kΩ | 0.44783 | −1.48% |
| 1.0 kΩ | 13.0 kΩ | 0.43478 | −4.35% |
| 2.2 kΩ | 14.2 kΩ | 0.41322 | −9.09% |
| 4.7 kΩ | 16.7 kΩ | 0.37453 | −17.61% |

The prior 4.7 kΩ candidate therefore causes a substantial gain change unless the divider is redesigned. A 1 kΩ candidate also changes gain enough that it must be included in the divider calculation and firmware calibration; it is not electrically transparent. Sensor source impedance, MUX R_ON, tolerances and ADC loading add further error.

### 5.2 Illustrative 30 V DC fault

Assuming a positive clamp near 5.3 V and a 30 V source, the approximate current and resistor dissipation are:

| Series resistor | Approx. clamp current | Approx. resistor dissipation |
|---:|---:|---:|
| 220 Ω | 112 mA | 2.77 W |
| 330 Ω | 74.8 mA | 1.85 W |
| 1.0 kΩ | 24.7 mA | 0.61 W |
| 2.2 kΩ | 11.2 mA | 0.28 W |
| 4.7 kΩ | 5.3 mA | 0.13 W |

These are steady-state estimates using a fixed 5.3 V clamp approximation, not guaranteed BAT54S operating points. They show why a low-wattage resistor is not a safe substitute for a fuse: the resistor may be forced to dissipate beyond its rating, but its opening behavior is unspecified. At 1 kΩ, specify at least the calculated continuous/pulse duty and temperature derating; do not choose 0.25 W. A 1 W flameproof/fusible-qualified part may be evaluated, but no part is approved until its datasheet overload/fusing curves are reviewed.

### 5.3 Positive-rail energy and powered-off behavior

The upper BAT54S diode sends positive fault current into +5V_SYS. The LM2596 buck is not assumed to sink reverse current. If multiple channels are faulted, the rail current can add: 32 channels at approximately 24.7 mA each would inject about 0.79 A into +5V_SYS. This is a stress case, not a predicted normal event, but the rail must not rise beyond the MUX/sensor ratings. The powered-off case also needs review because the clamp can phantom-power +5V_SYS and connected devices.

Before approving the rail clamp, provide a defined energy path for injected current (for example, a suitably rated rail shunt/crowbar or a different clamp topology that returns fault energy to the appropriate reference), and verify startup, shutdown and simultaneous-fault behavior. Do not assume the regulator or its output capacitors absorb the energy safely.

### 5.4 Provisional engineering direction

- Keep BAT54S as a valid candidate rail clamp: pin 1 → GND_SENSOR, pin 3 → protected signal, pin 2 → +5V_SYS, subject to exact manufacturer/package confirmation.
- Keep one current-limiting element at every one of the 32 pressure connector inputs, before the corresponding MUX input.
- Do not finalize its resistance or wattage until the exact sensor output impedance/fault behavior, connector fault envelope, MUX input limits, and required scan settling are known.
- If a 1 kΩ-class resistor is selected, redesign the common divider top leg to include its series resistance (13 kΩ is only the ideal first-order compensation for 1 kΩ plus the existing 12 kΩ; re-calculate with sensor impedance, MUX R_ON and tolerances).
- Treat a real fusible resistor or separate fuse as an independent component choice, not as an automatic property of a low-wattage resistor.
- Keep all 32 BAT54S devices and 32 series resistors **unallocated / not approved for fabrication** until the rail-energy and power-off cases are closed.
