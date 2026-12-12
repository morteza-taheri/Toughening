# 24 V Input Protection — Design Requirements and Selection Gates

Status: **not implemented / no part numbers selected.** The current schematic shows J1 → F1 → +24V_PROTECTED and separate F2/F3 regulator branches, but it does not yet capture a verified reverse-polarity or transient-protection network. The label +24V_PROTECTED currently means only after the main fuse; it must not be interpreted as surge-protected or reverse-polarity-protected.

## 1. Existing topology and its limits

The logical input path is J1 pin 1 (+24V_IN) → F1 → +24V_PROTECTED, then F2/F3 feed the two non-isolated LM2596 modules. J1 pin 2 is GND_LOGIC / common negative return.

The current schematic does not yet contain reverse-polarity protection, a selected TVS clamp, input decoupling chosen against the actual harness/modules, a documented surge envelope, or fuse/TVS fault-energy coordination.

## 2. Known upstream supply envelope (new evidence)

The user identified the upstream device as Siemens SITOP PSE202U redundancy module, order number 6EP1961-3BA21. The Siemens data sheet states:
- DC input range: 24 to 28.8 V.
- Controlled output: approximately input voltage minus 0.5 V; nominal output 24 V.
- Therefore the calculated normal output envelope from the stated input limits is approximately 23.5 to 28.3 V DC. Treat this as a derived envelope, not a measured cabinet value.
- The module is a redundancy/decoupling device for two SITOP supplies (maximum 20 A per input, 40 A aggregate); it is not itself the upstream AC/DC power supply.

The board input at J1 is downstream of this module. Confirm actual minimum/maximum at J1 under normal operation, startup, load changes and redundancy switchover before freezing the design. The upstream power supply models and their own tolerance/transient specifications are still unknown.

The selected ECA LM2596 CV/CC module listing (item 3011015038) specifies 5–35 V DC input, 1.25–30 V adjustable output, 3 A maximum output, 150 kHz, and CV/CC adjustment. The derived 23.5–28.3 V normal input envelope is inside the advertised 5–35 V module input range, with 6.7 V between the derived high end and the advertised 35 V ceiling. This does not establish transient immunity or module safety margin; verify the actual board components and input surge envelope. TI's LM2596 IC itself is specified for 4.5–40 V, but the complete ECA module is the limiting assembly until all onboard component ratings are verified.

TI LM2596 datasheet distinction: recommended operating input is 4.5–40 V; absolute-maximum input is 45 V. The 45 V absolute maximum is a stress limit, not an operating target and must not be used as TVS clamp design headroom. For this design, the seller's complete-module 35 V input limit is the tighter published limit. At the derived 28.3 V normal high end, nominal headroom to that advertised module ceiling is 6.7 V; this is not a guaranteed transient allowance. The exact board's input capacitor voltage rating, catch diode reverse rating, inductor, controller authenticity and thermal performance must be checked before deciding whether the module can remain.

Still record the transient amplitude/polarity/duration/source impedance/repetition, cable length and routing, available fault current, and ambient/enclosure conditions. Do not infer surge immunity from the redundancy module's industrial EMC claims.

Do not assume a nominal 24 V bus never exceeds 24 V. Battery and industrial buses can have different continuous maxima and transient environments.

## 3. Reverse-polarity protection options

### A. Series Schottky diode
- Simple polarity blocking, but forward drop creates heat: P_D ≈ I_IN × V_F.
- Check continuous and surge current, reverse voltage, thermal resistance and worst-case ambient.
- Evaluate whether voltage drop and heat are acceptable at measured board current.

### B. Series P-channel MOSFET / ideal-diode controller
- Lower forward loss is possible, but a MOSFET alone is not automatically a complete ideal-diode solution.
- Check V_DS, V_GS, SOA, avalanche rating, body-diode behavior, startup and reverse-current blocking.
- Verify gate protection and safe failure behavior.

Do not insert a generic diode or MOSFET symbol into the production schematic until the exact device and topology are calculated.

## 4. Transient suppression and TVS selection

A TVS is not selected from the 24 V label alone:
1. V_RWM (stand-off) must exceed the highest legitimate continuous input, including supply tolerance and temperature.
2. V_C at the actual surge current must remain below the lowest downstream absolute-maximum limit, including wiring/layout inductance and dynamic overshoot.
3. Peak pulse power/energy and waveform rating must exceed the defined transient with suitable margin.
4. Check repetitive-event capability, temperature derating and leakage at maximum normal input.
5. Assess failure mode and interaction with F1. A shorted TVS must cause a suitably coordinated upstream fuse to clear safely.
6. Place the TVS close to the input/protected bus return with a short, low-inductance current loop.

The LM2596 controller IC absolute maximum is not automatically the correct clamp target. The complete module may contain lower-rated capacitors, diodes or other parts. Use the lowest verified downstream limit.

## 5. Fuse coordination

F1 must protect input wiring and the downstream protection path. Select it using DC voltage rating, interrupt capacity, time-current curve, startup/inrush, available fault current, TVS short-circuit behavior, connector rating and PCB copper thermal limits.

F2 and F3 are separate branch-protection decisions based on measured load, converter behavior and downstream wiring. Do not choose fuse ratings from nominal output wattage or an advertised 3 A module label.

## 6. Input capacitance and layout

After identifying the exact LM2596 modules and their onboard capacitance, determine whether additional bulk capacitance is required at J1 or each branch. Check voltage rating, ripple current, ESR, temperature, lifetime and inrush. Keep the TVS/fuse/input loop compact, and route converter switching loops away from ADC, OneWire and MUX analog signals.

Do not assume the module's onboard capacitors are sufficient without inspecting the actual modules.

## 7. Net naming and release criteria

- +24V_IN: raw positive input from J1.
- +24V_PROTECTED: post-F1 node only; not yet fully protected.
- GND_LOGIC: common input return and non-isolated converter return.

Before PCB release:
- [ ] Input operating range and surge environment documented.
- [ ] Reverse-polarity topology selected and calculated.
- [ ] TVS or justified no-TVS decision documented.
- [ ] F1 coordinated with wiring, TVS and available fault current.
- [ ] F2/F3 coordinated with converter and load behavior.
- [ ] Input capacitance and inrush checked.
- [ ] All downstream voltage limits checked.
- [ ] Layout reviewed for short surge-current loops and analog separation.
- [ ] Bench test includes polarity error with current-limited source, input min/max, startup, load step and a defined transient test method.

No protection rating or component footprint is approved by this document. Validate the protection stage separately with controlled equipment before connecting the ESP32 or MUX assemblies.