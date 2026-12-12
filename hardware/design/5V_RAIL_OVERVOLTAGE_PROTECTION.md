# +5V_SYS Overvoltage Protection Architecture

**Status: selected architecture for schematic development; component values and fabrication remain on hold**  
**Date: 2026-12-12**

## 1. Decision

Use a two-layer protection architecture on the 5 V power path:

1. **Source-side overvoltage disconnect:** place a TI TPS25940-Q1 eFuse between the LM2596 5 V converter output and the protected +5V_SYS distribution rail. Configure its adjustable input overvoltage cutoff to disconnect the load if the converter output rises above the qualified normal range. Use its reverse-current-blocking behavior to prevent a downstream rail from feeding fault current back into the converter.
2. **Load-side active shunt:** place a dedicated active shunt/clamp directly across +5V_SYS after the eFuse. Its job is to absorb the pressure-input clamp injection current and keep the downstream rail within the verified safe voltage envelope. It must be designed for the 32-channel simultaneous-fault case, plus tolerance and temperature margin.

The eFuse and active shunt serve different failure cases; neither replaces the other.

## 2. Why TPS25940-Q1 is the selected source disconnect candidate

TI specifies TPS25940-Q1 for 2.7 V to 18 V operation, adjustable overvoltage/undervoltage thresholds, reverse-current blocking, adjustable current limit and fault reporting. Its integrated back-to-back FETs and reverse blocking make it a reasonable candidate for a 5 V post-converter power path.

- It is **not** suitable on the 24 V input: its operating input maximum is 18 V (20 V absolute maximum).
- Place it only after the LM2596 module, where its input is nominally 5 V.
- Configure OVP so the worst-case minimum trip point remains above the maximum legitimate LM2596 output (including tolerance, ripple and startup overshoot), while the worst-case maximum trip point remains below the safe input limit of the downstream rail/shunt and devices.
- Select the **TPS25940L-Q1 (latch-off)** variant for the current design direction. A persistent OVP/overcurrent event must require deliberate service/reset rather than repeated automatic restart. Confirm the exact orderable suffix and reset/recovery procedure before BOM release.
- Select current limit from measured peak load and inrush, not from the advertised 3 A module rating.
- Check thermal dissipation at actual continuous current: the device's typical 42 mΩ path resistance is not zero and PCB copper/thermal layout are part of its rating.
- Check the exact ordering code, package, pinout, OVP divider equations, threshold accuracy, timing, current-limit resistor and layout against the current TI datasheet before capture.

Official source: https://www.ti.com/lit/ds/symlink/tps25940-q1.pdf  
Product page: https://www.ti.com/product/TPS25940-Q1

## 3. Why the load-side shunt is still mandatory

The pressure-channel BAT54S upper clamps were proposed to steer fault current into +5V_SYS. With the current 4.7 kΩ series-resistor candidate and an assumed 5.3 V clamp node, the first-order +30 V fault current is about 5.26 mA per channel, or about 168 mA for 32 simultaneous faults.

This current is injected on the **load side** of the eFuse. Reverse-current blocking can isolate it from the LM2596, but it cannot make the downstream rail disappear or absorb the current. The active shunt must therefore hold +5V_SYS safely while sinking at least the verified worst-case injected current.

Initial sizing floor for the shunt is 168 mA continuous at the worst-case clamp voltage, before design margin, tolerance, temperature and any additional fault current. At 5.3 V this corresponds to about 0.89 W. The final shunt needs a thermal design with margin and a defined fault-duration rating. The shunt setpoint must be coordinated with the normal rail maximum and the exact MUX/sensor limits. Do not choose a generic 5.1 V/5.6 V Zener or TVS by nominal voltage alone.

## 4. Active-shunt implementation direction

For schematic development, use a precision threshold detector/reference driving an external N-channel MOSFET shunt element. The control circuit must:
- remain off throughout the measured normal +5V_SYS range, including startup and ripple;
- turn on before the protected rail exceeds its approved maximum;
- continuously sink the maximum credible pressure-clamp injection current;
- tolerate the converter's output capacitor and the rail's transient energy;
- have a defined response to a sustained converter overvoltage if the eFuse fails or is bypassed;
- avoid oscillation/chatter at threshold;
- fail in a documented way and not create a fire hazard;
- be tested both with +5V_SYS powered and with the upstream supply absent.

The MOSFET must be selected from its **linear-mode safe operating area** for the actual voltage/current/time envelope; low RDS(on) alone is not sufficient. The reference/comparator, gate drive, hysteresis, gate-source protection, MOSFET dissipation, copper and thermal spreading must be calculated. A small Zener directly across the rail is not a substitute for this active shunt at the stated aggregate current.

Do not assign resistor values or a MOSFET part number until the measured rail limits, actual sensor fault current and load budget are available.

## 5. Pressure clamp topology coordination

If BAT54S upper clamps remain in the design, connect them to the protected +5V_SYS rail **after** the eFuse and place the active shunt at that same protected node. This is the only rail node intended to absorb their injection current.

The BAT54S clamp voltage is approximately one forward drop above +5V_SYS during conduction. This is a fault-only transient condition, not a normal operating condition. Verify the exact MUX's recommended and absolute maximum input limits against the measured rail and clamp voltage. If it cannot be kept within an acceptable fault envelope, change the per-channel clamp topology rather than relying on the MUX's internal protection diode.

The shunt does not eliminate powered-off phantom-power risk: when the board is unpowered, test whether the clamp network raises +5V_SYS and partially powers downstream components. The shunt control circuit itself must also have a defined unpowered behavior.

## 6. Required qualification

1. Measure LM2596 output min/max, ripple, startup overshoot and shutdown waveform at minimum/maximum 24 V input and full load.
2. Measure the actual 5 V load and inrush; set eFuse current limit with margin but below the safe current of the module, connectors and copper.
3. Calculate TPS25940-Q1 OVP divider values from the exact datasheet equations and tolerance stack; verify both trip-point extremes.
4. Calculate eFuse conduction loss and thermal rise at maximum continuous load.
5. Size the active shunt for the worst-case aggregate clamp current and fault duration, with MOSFET linear SOA and thermal margin.
6. Inject current-limited faults into one and then multiple pressure channels while measuring +5V_SYS, MUX VCC, clamp-node voltage and component temperatures.
7. Test a simulated LM2596 overvoltage at the eFuse input; confirm prompt cutoff and safe downstream behavior.
8. Test powered-off, brownout and shutdown cases; monitor +5V_SYS, +3V3_LOGIC, ESP32 pins and MUX pins for phantom powering.
9. Verify the eFuse does not nuisance-trip during Wi-Fi/sensor load transients and does not auto-retry destructively during a persistent fault.
10. Review PCB placement: eFuse close to converter output, active shunt close to protected rail/load injection point, short high-current return loop, adequate copper and thermal spreading.

## 7. Hold points

- TPS25940-Q1 is an architecture-level candidate, not yet a released BOM item.
- No OVP threshold, current-limit resistor, shunt threshold, MOSFET or fuse value is approved yet.
- No KiCad schematic, BOM or firmware change should imply this circuit has passed bench validation.
- Keep the pressure-input BAT54S network unapproved until the shunt and power-off tests pass.
- Do not release PCB/Gerbers until the eFuse and active-shunt calculations, schematic review, ERC/DRC and bench validation are complete.

## 8. Engineering conclusion

The preferred architecture is **LM2596 → TPS25940-Q1 eFuse → protected +5V_SYS, with a precision active shunt across the protected rail**. The eFuse protects against an upstream converter overvoltage and blocks reverse current toward the converter; the active shunt absorbs downstream clamp injection. This layered approach addresses both known overvoltage paths without pretending that a TVS or the buck converter can absorb unlimited fault energy.


## 9. TPS25940L-Q1 datasheet audit and calculation rules — 2026-12-12

The current TI Rev. E datasheet (SLVSDJ0E, January 2021) was checked directly. The design direction is now narrowed to **TPS25940L-Q1**, not the generic TPS25940-Q1 family name.

### 9.1 Verified device facts

- TPS25940L-Q1 is the **latch-off** variant. TPS25940-Q1 and TPS259401A-Q1 are auto-retry variants.
- Operating input range: 2.7–18 V; absolute maximum is 20 V. Therefore it belongs only after the 5 V buck, never on the 24 V input.
- The 20-pin RVC/WQFN package is 3.0 mm × 4.0 mm. Exposed PowerPAD must connect to the ground plane with multiple thermal vias.
- Adjustable current limit range for TPS25940-Q1 / TPS25940L-Q1 family: 0.5–5.3 A; datasheet gives ±8% accuracy. The 0.5 A minimum is important: the part cannot be programmed to protect a downstream branch whose safe current is below that threshold.
- Typical switch-path resistance is 42 mΩ; maximum listed in the device comparison table is 64 mΩ. Thermal evaluation must use the applicable maximum and real PCB thermal conditions, not only the typical figure.
- OVP rising threshold is 0.99 V typical, 0.97–1.01 V limits; falling threshold is 0.92 V typical, 0.90–0.94 V limits.
- The OVP comparator disconnects the internal FET; the device does not act as a shunt regulator.
- FLT is open-drain, active-low. PGOOD is open-drain, active-high according to the datasheet pin table. If status is not routed to ESP32, each unused open-drain output may be left open as allowed by the datasheet.
- dVdT capacitor controls startup ramp; with no external capacitor the internal ramp is 30 V/ms. The external-capacitor relation is approximately:
  `t_dVdT = 8.3 × 10^4 × V_IN × C_dVdT`
  with V in volts, C in farads, t in seconds. Final C is dependent on measured output capacitance and load/inrush.
- Current limit relation:
  `I_LIM(A) = 89 / R_ILIM(kΩ)`
  Datasheet design guidance requires selecting R_ILIM from actual load, startup and thermal constraints. Do not copy the 17.8 kΩ / 5 A example into this 5 V design.
- OVP/UVLO programming uses the three-resistor divider in the TI reference circuit:
  `V_OV_trip = 0.99 × (R1 + R2 + R3) / R3`
  `V_UV_rise = 0.99 × (R1 + R2 + R3) / (R2 + R3)`
  Use the full min/max comparator thresholds and resistor tolerances for worst-case trip calculations. If programmable UVLO is not required, follow the datasheet's permitted EN/UVLO connection rather than leaving the pin floating; retain a separate, correctly calculated OVP divider.

### 9.2 What can and cannot be selected now

**Selected for next schematic iteration:** TPS25940L-Q1, RVC 20-pin WQFN package, latch-off response.

**Not selected:** OVP threshold/divider values, UVLO policy, R_ILIM, C_dVdT, output capacitance, FLT/PGOOD pull-ups and MCU routing, and thermal copper/via geometry.

Reason: the actual LM2596 module output range, ripple, startup overshoot, downstream peak current, output capacitance and allowed +5V_SYS maximum have not yet been measured. Setting an OVP threshold now would either risk nuisance trips or leave insufficient protection margin.

### 9.3 Mandatory threshold coordination

Define these measured quantities before calculating the divider:
- V5_NORMAL_MIN and V5_NORMAL_MAX, including the full input range, load range, module temperature and tolerance;
- V5_STARTUP_PEAK and V5_SHUTDOWN_PEAK;
- V5_SAFE_MAX, the lowest maximum permitted by the selected MUX, sensors, clamp network and shunt;
- measurement uncertainty and resistor/reference/comparator tolerance.

The design must satisfy both conditions:
1. Minimum possible OVP trip threshold is higher than the highest legitimate normal/startup excursion with documented margin.
2. Maximum possible OVP trip threshold is lower than V5_SAFE_MAX with documented margin.

If these inequalities cannot both be met, the LM2596 module is not suitable for this protected rail or the downstream protection topology must change. Do not solve a poor tolerance window by choosing a nominal threshold alone.

### 9.4 Package and implementation risk

The RVC package is a fine-pitch 20-pin WQFN with exposed thermal pad. Before committing it to the PCB:
- confirm availability of the exact TPS25940L-Q1 orderable part from a reputable supplier;
- verify the KiCad symbol pin numbers against the TI top-view pinout, including all five IN pins, all five OUT pins and the exposed PowerPAD;
- provide thermal vias and copper area per TI layout guidance;
- ensure assembly capability for a 3 mm × 4 mm WQFN with exposed pad and inspectability;
- consider a commercially available evaluation module or a more hand-assemblable alternative if prototype assembly cannot reliably handle this package.

No hand-wired or adapter-board substitution is assumed safe without its own thermal, parasitic and layout review.
