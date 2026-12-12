# 24 V Input Protection — Compatibility and Coordination Audit

Date: 2026-12-12  
Status: **engineering blocker; no protection topology or component is approved.**  
Scope: hardware input path from J1 through F1/F2/F3 to the two non-isolated LM2596 modules. No firmware work is included.

## 1. Evidence reviewed

The current logical topology is J1 (+24V_IN/GND_LOGIC) → F1 → +24V_PROTECTED, with F2/F3 feeding the 5 V and 3.3 V LM2596 modules. No reverse-polarity device, selected TVS, or qualified input filter is present in the documented topology.

The upstream Siemens SITOP PSE202U redundancy module 6EP1961-3BA21 has a stated 24–28.8 V input and output approximately Vin−0.5 V. This gives a **derived planning range of approximately 23.5–28.3 V at J1**, not a measured cabinet envelope. The upstream power-supply model, actual J1 measurements, cable characteristics and transient environment remain unknown.

The ECA LM2596 CV/CC module item 3011015038 is advertised for 5–35 V input. This is a seller-level complete-module limit, not a verified transient rating. The exact module PCB revision, input capacitor, catch diode, inductor and controller markings have not been recorded.

## 2. Critical TVS compatibility finding

A TVS must satisfy both:
- its stand-off voltage must remain above the maximum legitimate continuous input (including tolerance and temperature); and
- its clamping voltage at the specified surge current, including layout overshoot, must remain below the lowest verified downstream withstand limit.

With a derived normal high input near 28.3 V, a TVS selected with a stand-off voltage below that value risks conducting during legitimate operation. A higher stand-off device may have a clamping voltage substantially above the ECA module's advertised 35 V input ceiling at meaningful surge current.

Therefore **do not assume that adding a conventional TVS directly across the 24 V bus will protect the present LM2596 modules**. A part whose nominal stand-off is just above 28.3 V is not automatically suitable: its maximum clamping voltage at the actual pulse current is the decisive quantity. The 35 V seller limit is also not a verified absolute-maximum rating for every component on the module.

No specific TVS part number, wattage or fuse value can be responsibly selected from the currently available evidence.

## 3. Required architecture decision

Before selecting components, obtain:
1. Exact upstream 24 V PSU model(s), output tolerance, OVP behavior and manufacturer transient/EMC specifications.
2. Measured J1 minimum/maximum during cold start, steady load, load steps and redundancy switchover.
3. Field wiring length, gauge, routing, inductive loads sharing the supply, grounding/bonding and expected surge waveform/source impedance.
4. Photographs and markings of both LM2596 modules, especially input electrolytic/ceramic capacitor voltage ratings, catch diode and controller IC.
5. Maximum measured 5 V and 3.3 V branch loads and startup/inrush.

Then compare these architectures quantitatively:
- **TVS + coordinated fuse:** only if a selected TVS's worst-case clamp at the defined surge current is below every downstream limit and its short-circuit failure is safely cleared.
- **Series reverse-polarity MOSFET / ideal-diode stage + TVS:** verify MOSFET SOA, VDS/VGS, reverse current, startup and the TVS's position relative to the series element.
- **Dedicated surge-stopper / overvoltage disconnect:** potentially preferable if the normal bus maximum leaves insufficient margin for a shunt TVS to protect a 35 V module; verify its pass-voltage, transient response, energy handling and failure mode.
- **Replace the generic converter modules:** select a documented industrial DC/DC module with input operating and surge ratings that cover the measured environment, then coordinate front-end protection to that module.

A reverse-polarity device alone does not provide overvoltage protection. A TVS alone does not provide reverse-polarity protection. A fuse alone does not provide either function.

## 4. Fuse and energy coordination

F1 must be selected from the input wiring ampacity, connector rating, available fault current, time-current curve, DC interrupt rating, converter inrush and the chosen protection device's fault mode. F2/F3 must protect their respective branches and wiring. No fuse rating can be inferred from the LM2596 module's advertised 3 A output claim.

For a shunt TVS, explicitly calculate its current and energy for the defined source impedance and waveform. Confirm whether F1 will actually clear before the TVS, PCB copper or wiring is damaged. Do not assume a fuse opens quickly enough merely because the TVS is rated to fail short.

## 5. Input capacitor and layout gates

- Verify capacitor voltage rating with derating at maximum continuous input and the selected clamp voltage.
- Verify ripple-current, ESR, temperature and lifetime.
- Include input cable inductance and local loop inductance in overshoot assessment.
- Place any shunt suppressor at the entry/protected node with a short, wide return path; do not route surge current through analog ground or sensor-return paths.
- Keep switching-converter hot loops away from pressure ADC, MUX analog and OneWire routes.
- Check startup/inrush after adding bulk capacitance; it affects F1/F2/F3 selection.

## 6. Bench qualification plan

Use a current-limited source and controlled test equipment. Do not inject uncontrolled transients into the ESP32 or sensor assemblies.

1. Verify polarity protection at current-limited low energy before connecting converters.
2. Measure J1 and each converter input during normal startup, steady load, load step and redundancy switchover.
3. Verify +5V_SYS and +3V3_LOGIC startup overshoot, ripple and droop at minimum/maximum J1 voltage.
4. Validate the protection stage separately using a defined surge generator/waveform and documented source impedance.
5. Record TVS current/voltage, fuse behavior, downstream peak voltage and component temperature.
6. Repeat at temperature corners required by the installation environment.
7. Recheck converter output behavior and all sensor connector voltages after protection-stage testing.

## 7. Release decision

**Hold PCB release.** The present 23.5–28.3 V planning envelope and the advertised 35 V complete-module ceiling leave too little verified information to select a TVS or certify transient margin. First identify the actual upstream PSU and LM2596 module components, measure J1, define the surge envelope, and then choose between a coordinated TVS stage, an overvoltage disconnect, or a better-rated converter module.

No schematic, BOM, footprint, fuse value or protection rating is changed or approved by this audit.
