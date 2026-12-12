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


## 10. Active-shunt control candidate and current-limit interaction — 2026-12-12

### 10.1 Comparator/reference candidate

The control-stage candidate is **TI TLV3012B-Q1** (not yet an approved BOM item):
- Supply range: 1.65–5.5 V.
- Integrated reference: 1.242 V nominal; initial accuracy 1.5%.
- Push-pull comparator output.
- Built-in hysteresis: 6 mV typical.
- Power-on-reset and fail-safe inputs.
- 2 µs response time (B version).
- SOT-23-6 or SC-70-6 package options.

The reference's 1.5% initial accuracy is significant: it contributes about ±1.5% threshold uncertainty before divider tolerance, comparator offset, temperature and PCB leakage are included. A 6 mV typical hysteresis at the comparator input is not automatically sufficient hysteresis at the 5 V rail; convert it through the divider and check the resulting rail hysteresis. If this is insufficient to prevent chatter, add controlled positive feedback or use a different supervisor/comparator with specified hysteresis.

TI datasheet: https://www.ti.com/lit/ds/symlink/tlv3012-q1.pdf

### 10.2 Candidate functional topology (not schematic-approved)

- Power TLV3012B-Q1 from the protected +5V_SYS rail, with local decoupling.
- Compare a precision divided sample of +5V_SYS against the internal 1.242 V reference.
- Use comparator polarity so the external N-channel shunt MOSFET is held OFF below the threshold and commanded ON only when the rail exceeds the qualified threshold.
- Include a gate series resistor, a gate-to-source default-OFF resistor, and gate-source voltage protection if required by the selected MOSFET.
- Put a dedicated power resistor in series with the MOSFET shunt path. This is essential: a direct low-side MOSFET crowbar can draw current from the eFuse/source as well as the injected clamp current, potentially triggering the eFuse's minimum 0.5 A current-limit setting or causing repeated latch-off events.
- The series resistor must be selected from the maximum clamp-injection current, minimum threshold voltage, resistor tolerance, pulse/continuous power, and temperature rise. It is not a fuse and must not be described as one.
- The MOSFET is a switching shunt element in this concept; verify its linear transition/SOA during comparator response and rail transients, and ensure its fully-on dissipation and resistor dissipation are within ratings.

### 10.3 First-order current-limiting resistor estimate (illustrative only)

Using the existing simplified 32-channel fault estimate:
- Aggregate clamp injection: 168 mA.
- Assumed clamp/rail level: 5.3 V.
- A series shunt resistor around 30–33 Ω would limit a fully-on shunt branch to roughly 160–177 mA at 5.3 V, before MOSFET drop and resistor tolerance.
- At 168 mA, a 30 Ω resistor dissipates about 0.85 W; a 33 Ω resistor about 0.93 W. A practical part would need a suitably derated continuous-power rating and thermal spacing; a nominal 1 W part may not provide sufficient enclosure/ambient margin.
- These values do not yet guarantee capture of the full 168 mA: the minimum clamp current/rail threshold, actual BAT54S forward voltage, source resistance, and resistor tolerance determine the worst-case sink current. The shunt must be validated at the lowest possible clamp voltage and highest resistor value.
- A resistor in the shunt branch also reduces the available current for clamping if chosen too large. This is a tradeoff to quantify, not a value to copy.

### 10.4 eFuse interaction and operating modes

The shunt branch is downstream of the eFuse. A direct crowbar may cause the eFuse to supply the shunt current and trip its current limit. The series-limited shunt reduces this risk but does not remove the need for a full current budget.

The eFuse minimum programmable current limit is 0.5 A (family datasheet table); the normal 5 V load plus any source-fed shunt current must remain below the guaranteed minimum current-limit trip after tolerance. Do not set ILIM from the 3 A marketing rating of the LM2596 module.

The shunt is intended to handle **downstream pressure-clamp injection only**. It is not presently sized or claimed as a backup crowbar for a failed/bypassed eFuse or a sustained LM2596 overvoltage. Source-side overvoltage protection remains the eFuse's job. A separate catastrophic-failure analysis is required if single-fault tolerance against eFuse short failure is a project requirement.

### 10.5 Required next calculations and tests

1. Build the complete +5V load budget, including 32 sensor supply currents, ESP32/logic, all three MUXes and status interfaces.
2. Measure the actual +5V source envelope and define the strict downstream maximum before choosing the shunt threshold.
3. Calculate TLV3012B-Q1 reference/divider worst-case threshold over temperature and resistor tolerances; calculate rail-referred hysteresis.
4. Calculate shunt resistor current and power at both extremes of BAT54S clamp voltage, 32-channel fault count and resistor tolerance.
5. Verify the eFuse guaranteed minimum current-limit behavior against normal load plus maximum source-fed shunt current.
6. Check MOSFET VDS/VGS ratings, transient SOA during turn-on, gate drive, off-state leakage and thermal rise.
7. Test single-channel and 32-channel equivalent current injection at low/high rail, powered-off, brownout and recovery conditions.
8. Confirm the active shunt does not oscillate, overheat, or force the eFuse into nuisance latch-off.

**Hold:** TLV3012B-Q1, any threshold divider, shunt resistor and MOSFET remain evaluation candidates only. Do not capture them as approved components or release PCB/BOM until the measured load and rail envelopes are available.


### 10.6 Kirchhoff current-balance correction — do not misinterpret eFuse loading

The statement that the shunt necessarily adds its full branch current to eFuse current is incomplete. For the protected rail, use the node-current balance:

```text
I_eFuse + I_injected = I_normal_load + I_shunt
I_eFuse = I_normal_load + I_shunt - I_injected
```

Here I_injected is current delivered by the external pressure-input fault through the BAT54S clamps; it does not originate at the eFuse. During the intended clamp-injection event, a shunt that sinks approximately the injected current does not automatically add that entire current to the eFuse load. If the shunt current is lower than injection, the rail rises; if it is higher, the eFuse supplies the difference in addition to the normal load. Therefore evaluate the worst-case positive difference, not simply I_normal_load + I_shunt in every fault mode.

Conversely, if the shunt turns on without external injection (for example because of a bad threshold, startup overshoot, or a separate overvoltage), then I_injected=0 and the eFuse supplies the full shunt current plus normal load. That condition can cause current-limit operation and latch-off. The architecture deliberately assigns sustained source-originated overvoltage to the eFuse OVP disconnect; the shunt must not be treated as a backup crowbar for that case.

Revised design requirement: calculate and test at least these separate cases: (a) normal rail, shunt OFF; (b) maximum downstream injection with the shunt regulating; (c) injection below/above shunt capacity; (d) shunt falsely ON with zero injection; and (e) eFuse disconnected while downstream injection remains. Include current-limit tolerance and transient response. Do not claim that a 30–33 Ω branch is adequate from the 168 mA nominal estimate alone. Its worst-case current at the minimum rail threshold, resistor maximum tolerance, MOSFET drop and temperature must exceed the minimum credible injected current sufficiently to hold the rail below the strict downstream limit, while its zero-injection current must not create an unsafe sustained condition.

This correction does not approve the active-shunt topology or values. The exact BAT54S forward I–V curve, pressure-source fault current, sensor output impedance, actual rail limits and downstream MUX safe voltage remain unmeasured. The 32-channel load worksheet is still entirely unpopulated; no numeric regulator/eFuse current setting can be selected yet.
