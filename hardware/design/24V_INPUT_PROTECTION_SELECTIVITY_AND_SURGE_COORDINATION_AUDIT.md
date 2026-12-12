# 24 V Input Protection — Selectivity, Surge Coordination and Fault-Path Audit

Date: 2026-12-12  
Status: **engineering hold — input protection is not implemented or qualified. No part number, fuse value or protection threshold is approved.**  
Scope: J1, main fuse F1, the two independently fused LM2596 input branches (F2/F3), the SITOP-fed 24 V bus, and interactions with the downstream 5 V / 3.3 V rails.

## 1. Schematic facts and protection boundary

Review of `hardware/kicad/POWER-MUX-Address.kicad_sch` and the active hierarchical design confirms the present logical path:

```text
J1 +24V_IN -> F1 -> +24V_PROTECTED
                         |-> F2 -> U1 LM2596 -> nominal +5 V
                         |-> F3 -> U2 LM2596 -> nominal +3.3 V
J1 0V ------------------------------------------------ GND_LOGIC
```

The two buck modules are non-isolated and share GND_LOGIC. The `+24V_PROTECTED` name currently means **post-F1 only**. There is no captured reverse-polarity element, TVS, surge-stopper, overvoltage disconnect, or qualified input filter. F1/F2/F3 have no released ratings.

This means the existing fuse symbols do not establish:
- reverse-polarity protection;
- a maximum input-voltage clamp;
- surge/EFT immunity;
- branch selectivity;
- safe interruption of a high-energy fault; or
- protection of the LM2596 module's lowest-rated input component.

The active hierarchical schematic and the preserved legacy POWER sheet both retain this basic power architecture. No electrical protection component was added by this audit.

## 2. Normal input envelope versus module limit

The identified Siemens SITOP PSE202U redundancy module, order number 6EP1961-3BA21, is documented in the project evidence as accepting 24–28.8 V and providing an output approximately 0.5 V below its input. The resulting J1 planning envelope is therefore:

```text
VJ1,min ≈ 24.0 - 0.5 = 23.5 V
VJ1,max ≈ 28.8 - 0.5 = 28.3 V
```

This is a derived steady-state planning envelope, not a measured J1 range and not a transient specification. The redundancy module is not the upstream AC/DC supply and must not be treated as an OVP or surge suppressor.

The ECA LM2596 CV/CC module, catalogue item 3011015038, is seller-advertised for 5–35 V input. The 28.3 V planning high leaves 6.7 V to that advertised ceiling. This margin cannot be assigned to surges because:
- the 35 V statement is a seller-level complete-module limit, not an independently verified surge rating;
- the module's exact input capacitor voltage rating and temperature derating are unknown;
- the catch diode, inductor and controller markings/revisions are not recorded;
- wiring/layout inductance can add local overshoot; and
- the upstream PSU's OVP, startup and transient response are unknown.

TI's LM2596 IC ratings cannot be used as a substitute for the weakest component on the assembled ECA module. A module input capacitor rated 35 V, for example, would not be protected merely because the controller IC itself has a higher absolute-maximum value. The actual fitted components must be inspected.

## 3. TVS feasibility: no part can yet be selected

A shunt TVS has two independent voltage constraints:

1. Its maximum stand-off voltage at the relevant temperature must exceed the highest legitimate continuous J1 voltage, including PSU tolerance, ripple and any permitted steady-state variation. Otherwise it can conduct or heat during normal operation.
2. Its maximum clamping voltage at the actual surge current, including dynamic resistance, tolerance and PCB/wiring inductive overshoot, must remain below the lowest verified withstand limit of every downstream component that remains connected.

The current evidence does not establish a valid overlap between these constraints. A TVS with `VRWM` just above 28.3 V may have a clamp voltage substantially above 35 V at meaningful pulse current. Conversely, choosing a lower stand-off value to obtain a lower clamp can cause conduction at legitimate high-line operation.

Therefore:
- Do not select a TVS from the nominal “24 V” label.
- Do not use the LM2596 IC absolute maximum as the module clamp target.
- Do not assume a high-wattage TVS automatically clamps to a safe voltage; pulse power rating and clamp voltage are different specifications.
- Do not place a TVS across J1 until the real surge waveform, source impedance and downstream withstand limit are known.

If the measured environment confirms that no shunt TVS can satisfy both voltage constraints, record a justified no-direct-TVS decision and evaluate a **series disconnect / surge-stopper** or replace the converter modules with an assembly having documented operating and surge ratings. A surge-stopper must itself be checked for maximum pass voltage, response time, MOSFET SOA, energy, input transient survival and failure mode; it is not automatically a complete solution.

## 4. Reverse-polarity protection is a separate function

F1 in the positive conductor does not provide reverse-polarity protection. With the input reversed, the fuse may remain intact while the buck modules and downstream circuitry receive reverse voltage through their input paths.

Architectures to evaluate:

### 4.1 Series Schottky diode
- Provides straightforward polarity blocking when correctly placed.
- Loss is approximately (P_D=I_{IN}V_F); voltage drop reduces converter headroom and dissipates heat.
- Verify maximum continuous and surge current, reverse voltage, leakage at temperature, thermal resistance and short/open failure behavior.
- Recalculate at the measured combined input current of both converters, not the 5 V output current alone.

### 4.2 Series MOSFET / ideal-diode controller
- Can reduce conduction loss but must be designed as a complete circuit.
- Verify VDS, VGS under all input transients, SOA, body-diode direction, startup, reverse current during power-down and gate clamp.
- A single MOSFET may block one current direction but may not provide the desired reverse-current behavior in every powered/unpowered state.
- Confirm safe behavior for an open MOSFET, shorted MOSFET and failed gate controller.

Do not insert a generic diode or MOSFET into the schematic without exact part data and a fault-state analysis.

## 5. Fuse coordination and selectivity

F1, F2 and F3 have different jobs and must be selected independently from documented data.

### F1 — main input protection
F1 must protect the input wiring, connector and downstream distribution/protection path. Its selection requires:
- DC voltage rating greater than the maximum system voltage and the specified transient environment;
- interrupt rating above the available prospective fault current at J1;
- time-current curve compatible with both converter startup/inrush currents;
- coordination with any TVS or surge-stopper fault mode;
- holder/contact rating and temperature derating;
- PCB copper and terminal thermal limits; and
- upstream SITOP/PSU protection characteristics.

A fuse's nominal current rating does not state how quickly it opens at a particular fault current. Its total-clearing I²t and DC interruption rating must be compared with the energy withstand of the TVS, wiring, connector, PCB and any series semiconductor.

### F2/F3 — independent converter branches
F2 protects the 5 V converter input branch; F3 protects the 3.3 V converter input branch. Their values must follow each branch's measured input current, startup behavior, wiring and module fault response. The 3.3 V converter output current must not be used directly as its 24 V input fuse current.

For each converter:

```text
Pout = Vout × Iout
Iin ≈ Pout / (Vin,J1 × η)
Ploss = Pout × (1/η - 1)
```

Use measured efficiency at the actual load and J1 voltage. Include converter quiescent current, startup, output capacitor charging and fault behavior. The existing 480 mA pressure-sensor estimate is only the sensor contribution to the 5 V output load; it is not the 24 V branch current and excludes all three MUX modules and other 5 V loads.

Branch selectivity is not guaranteed merely because F2/F3 have lower nominal ratings than F1. Compare actual time-current curves and prospective fault currents. If an output-side short causes the converter to current-limit rather than draw enough input current to open its branch fuse, that is a converter behavior issue, not proof that the fuse protects the output wiring.

## 6. TVS-to-fuse fault path

If a shunt TVS is eventually used, analyze at least:
- TVS short-circuit failure;
- TVS leakage/thermal runaway at maximum normal input;
- surge pulse that does not open F1;
- sustained overvoltage that drives TVS current;
- F1 opening time and total clearing I²t;
- available upstream source current and source current limit;
- local copper, connector and TVS lead temperature before interruption; and
- the voltage seen by both LM2596 modules while the suppressor conducts.

A TVS may fail short, but the fuse is not guaranteed to clear before the TVS or copper overheats. Demonstrate coordination using the actual fuse curve, source impedance and TVS pulse/thermal data. Do not state “TVS short will blow F1” without this calculation and a controlled test.

## 7. Input capacitance, inrush and power-down paths

The exact LM2596 module input capacitance is unknown. Before adding bulk capacitance at J1 or either branch:
- record the installed capacitance, voltage rating, ESR, ripple rating and temperature class;
- calculate the added charge/inrush and measure the actual waveform;
- verify F1/F2/F3 time-current compatibility;
- check the SITOP output response and redundancy switchover;
- check reverse discharge paths between branches and through the two non-isolated converter modules; and
- verify no external 5 V or 3.3 V source can back-feed the 24 V bus through module parasitics or connected test equipment.

The two LM2596 modules share GND_LOGIC but their positive outputs are separate rails. Do not connect their outputs together. Verify all negative/return paths and USB/instrument connections during power-down tests.

## 8. Physical/layout implications

- Put J1, F1 and any future reverse-polarity / surge stage in a clearly ordered input path.
- Keep the high-current transient loop from connector through suppressor back to its return short and wide; do not route surge current through GND_SENSOR, ADC returns or PLC_RETURN_0V.
- Keep input protection and buck switching-current loops away from the pressure MUX analog paths, ESP32 ADC traces and OneWire bus.
- Confirm connector terminal pitch, wire range, current rating and DC voltage rating from the exact delivered part.
- Confirm fuse holder footprint, fuse size, DC interruption capability and safe replacement access.
- Maintain the single intentional GND_SENSOR-to-GND_LOGIC bond and keep PLC_RETURN_0V isolated; no new ground bond is authorized by this audit.

## 9. Required evidence before architecture selection

| Evidence | Required method / record | Blocks |
|---|---|---|
| Upstream PSU make/model and datasheet | Photograph labels; record exact order code and manufacturer limits | Normal range, OVP, source impedance |
| SITOP output / J1 envelope | DMM logging plus oscilloscope during cold start, steady load, load steps and redundancy switchover | Continuous range and startup overshoot |
| Transient environment | Identify cable length/routing, shared inductive loads, grounding and required IEC/installation test level | TVS / surge-stopper selection |
| Available fault current | PSU current-limit and upstream protection data; controlled source characterization | Fuse interrupt and coordination |
| Both LM2596 modules | Front/back photos; PCB revision; IC, diode, inductor and capacitor markings | True downstream withstand |
| Branch loads | Measure 5 V and 3.3 V output current, startup/inrush and efficiency at low/high J1 | F2/F3 and F1 sizing |
| Input connector and wiring | Exact part drawing, conductor gauge/length and contact rating | Wiring/connector protection |
| Thermal environment | Maximum enclosure ambient and airflow | Fuse, diode, MOSFET and converter derating |

## 10. Controlled qualification sequence

1. With converters disconnected, inspect J1 polarity, continuity, fuse-holder wiring and all return paths.
2. Use a current-limited bench source to test the chosen reverse-polarity stage at low energy. Do not test reversed polarity on the assembled ESP32/MUX board.
3. Measure J1 at minimum and maximum expected steady input and during startup, load step and redundancy switchover.
4. Characterize each LM2596 module separately at the measured J1 extremes; capture input/output startup, overshoot, ripple, input current, output load and component temperatures.
5. Validate any surge stage separately with a defined generator, waveform, source impedance and repetition rate. Record the peak voltage at each converter input, not only at the TVS terminals.
6. Test TVS short/fault coordination with a current-limited, controlled setup and a documented safe interruption method; do not create an uncontrolled high-energy fault.
7. Verify F1/F2/F3 time-current and I²t coordination against wiring, connector, TVS and converter behavior.
8. Repeat at the required temperature corners and after repeated pulses; inspect for drift, discoloration, cracked components and fuse-holder heating.
9. Re-run 5 V/3.3 V ripple, startup, load-step, ESP32 Wi-Fi and sensor acquisition checks after the input stage is installed.

## 11. Decision and release status

**No 24 V protection topology can be released from the current evidence.** The present 23.5–28.3 V derived normal envelope and seller-advertised 35 V LM2596 module ceiling create a narrow, unverified TVS window. The exact downstream module ratings and actual transient environment are unknown.

The next engineering decision is evidence-driven:
- If a TVS's worst-case clamp is below all verified downstream limits and fuse/energy coordination passes, a shunt stage may be used.
- If the required TVS stand-off/clamp window does not exist, evaluate a series overvoltage disconnect/surge-stopper or replace the converter modules with a documented higher-input/surge-rated assembly.
- Select reverse-polarity protection independently and verify its voltage drop, dissipation and reverse-current behavior.
- Select F1/F2/F3 only after current, inrush, source fault current, DC interruption, wiring and time-current coordination are known.

No schematic, BOM, footprint, fuse value, capacitor, TVS, diode, MOSFET or surge-stopper part number was changed or approved. **PCB fabrication remains on hold.**


## 12. Manufacturer-source cross-check

The upstream voltage arithmetic was cross-checked against the Siemens product datasheet for order number 6EP1961-3BA21. It states an input range of 24–28.8 V and output approximately Vin − 0.5 V. The 23.5–28.3 V values above are therefore arithmetic endpoints derived from the published limits; the datasheet does not define those values as a guaranteed transient envelope or a measured cabinet range.

- Siemens data sheet (6EP1961-3BA21): https://media.distributordatasolutions.com/siemenscomplete/2021q1/documents/a853aaa715c602096939559567343d09931be5c4.pdf
- TI LM2596 data sheet (Rev. G): https://www.ti.com/lit/ds/symlink/lm2596.pdf

TI specifies the LM2596 IC operating input range as 4.5–40 V and absolute maximum input as 45 V. These are IC-level ratings only. They do not supersede the seller-advertised 35 V limit for the complete ECA module, nor do they establish the ratings of the module's fitted input capacitor, diode or other components. The seller listing for ECA item 3011015038 remains a catalogue claim until the exact delivered module and its components are identified.
