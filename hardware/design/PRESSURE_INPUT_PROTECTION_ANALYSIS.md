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
