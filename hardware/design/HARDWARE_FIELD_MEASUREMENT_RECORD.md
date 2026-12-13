# Hardware Field Measurement Record — Power and Input Protection

Date: 2026-12-12  
Status: **blank evidence worksheet; no measured values have been supplied or inferred.**  
Applies to: `hardware/complete-hierarchical-design`.

This record is intended to turn the open power/protection decisions into traceable engineering decisions. Fill in measured values, instrument details, test conditions and evidence references. Do not enter catalogue claims as measurements. Do not mark a gate complete from a nominal calculation alone.

## 1. Installation and source identification

| Field | Record |
|---|---|
| Cabinet / machine identifier | TBD |
| Upstream AC/DC PSU manufacturer and exact order code | TBD |
| SITOP PSE202U exact variant / nameplate photo | TBD |
| Redundancy module wiring and source count | TBD |
| PSU output setpoint and tolerance from datasheet | TBD |
| Upstream OVP / current-limit settings | TBD |
| J1 cable type, conductor material, gauge and one-way length | TBD |
| Shared inductive loads / contactors / motors on 24 V bus | TBD |
| Protective earth, chassis and 0 V bonding arrangement | TBD |
| Maximum enclosure ambient and airflow | TBD |

Attach legible photographs of all nameplates and terminal wiring. Record the document revision and page for every manufacturer limit.

## 2. Instrumentation and test configuration

| Instrument | Manufacturer / model | Serial or asset ID | Calibration due | Probe / accessory |
|---|---|---|---|---|
| DMM | TBD | TBD | TBD | TBD |
| Oscilloscope | TBD | TBD | TBD | TBD |
| Differential voltage probe | TBD | TBD | TBD | TBD |
| Current probe / shunt | TBD | TBD | TBD | TBD |
| Electronic load | TBD | TBD | TBD | TBD |
| Thermocouple / thermal camera | TBD | TBD | TBD | TBD |

Record bandwidth limit, sample rate, probe attenuation, current-probe range, measurement uncertainty and grounding method for each capture. Avoid creating an unintended ground bond with earth-referenced oscilloscope equipment. Keep PLC_RETURN_0V isolation intact during measurements.

## 3. J1 normal operating envelope

Measure at the actual board input terminals, not only at the PSU terminals. Record cold start, warm restart, steady state, maximum representative load, load step and redundancy switchover. Capture waveforms with sufficient time resolution to see startup overshoot and fast excursions.

| Test condition | J1 min (V) | J1 max (V) | Ripple p-p (mV) | Event / capture reference | Notes |
|---|---:|---:|---:|---|---|
| Cold start | TBD | TBD | TBD | TBD | |
| Warm restart | TBD | TBD | TBD | TBD | |
| Steady minimum load | TBD | TBD | TBD | TBD | |
| Steady maximum representative load | TBD | TBD | TBD | TBD | |
| 24 V bus load step | TBD | TBD | TBD | TBD | |
| Redundancy switchover | TBD | TBD | TBD | TBD | |
| Power-down / discharge | TBD | TBD | TBD | TBD | |

**Important:** these observations establish the measured normal operating envelope only. They do not define an IEC surge, EFT or lightning waveform. Document required immunity levels and test source impedance separately before choosing a suppressor.

## 4. Exact LM2596 module identification

Complete separately for U1 (+5V_SYS) and U2 (+3V3_LOGIC). Photograph both PCB sides at sufficient resolution to read every marking.

| Item | U1 / 5 V module | U2 / 3.3 V module |
|---|---|---|
| Seller / order code | ECA 3011015038 — verify delivered item | ECA 3011015038 — verify delivered item |
| PCB revision / dimensions | TBD | TBD |
| Controller marking and manufacturer | TBD | TBD |
| Controller datasheet and revision | TBD | TBD |
| Catch diode marking / rating | TBD | TBD |
| Inductor marking / saturation rating | TBD | TBD |
| Input capacitor marking / voltage / temperature | TBD | TBD |
| Output capacitor marking / voltage / ESR | TBD | TBD |
| Other semiconductors / protection | TBD | TBD |
| Terminal polarity verified by continuity | TBD | TBD |
| Photo evidence reference | TBD | TBD |

Do not assume the fitted controller is genuine LM2596 solely from the seller title or board silkscreen. Do not use the controller IC ratings as the complete module ratings. The lowest verified component limit, including derating, governs.

## 5. Rail load and converter measurements

Measure input and output voltage/current simultaneously for each converter. Compute efficiency from measured power, not from a generic efficiency assumption:

`P_{in}=V_{in}I_{in}`  
`P_{out}=V_{out}I_{out}`  
`eta=P_{out}/P_{in}`  
`P_{loss}=P_{in}-P_{out}`

| Measurement | U1 +5V_SYS | U2 +3V3_LOGIC |
|---|---:|---:|
| J1 / module input voltage at test | TBD | TBD |
| No-load input current | TBD | TBD |
| No-load output voltage | TBD | TBD |
| Average output current | TBD | TBD |
| Maximum sustained output current | TBD | TBD |
| Peak output current | TBD | TBD |
| Startup / inrush peak and duration | TBD | TBD |
| Output ripple p-p and bandwidth | TBD | TBD |
| Startup overshoot / duration | TBD | TBD |
| Worst load-step droop / recovery | TBD | TBD |
| Input current at maximum load | TBD | TBD |
| Calculated efficiency | TBD | TBD |
| Calculated converter loss | TBD | TBD |
| CV / CC behavior and setting | TBD | TBD |
| Test capture reference | TBD | TBD |

For U1, the known preliminary sensor-only contribution is 32 × 15 mA = 480 mA at the sensor terminals, before the three MUX modules and other 5 V loads. This is not a measured total rail current.

For U2, measure the complete DevKit at its actual 3V3 supply point during Wi-Fi idle, association, repeated transmit bursts, simultaneous acquisition and startup. Include onboard DevKit loads. Do not connect an external 3.3 V source to the DevKit until its exact power-path and USB back-feed behavior have been established.

## 6. Thermal qualification

Run at the maximum intended enclosure ambient and at the actual worst sustained load until thermal equilibrium. Record ambient, airflow, enclosure state, test duration, thermocouple attachment and emissivity settings for thermal imaging.

| Component / location | U1 temperature (°C) | U2 temperature (°C) | Maximum permitted by exact datasheet (°C) | Evidence |
|---|---:|---:|---:|---|
| Controller IC case | TBD | TBD | TBD | TBD |
| Catch diode case | TBD | TBD | TBD | TBD |
| Inductor surface | TBD | TBD | TBD | TBD |
| Input capacitor case | TBD | TBD | TBD | TBD |
| Output capacitor case | TBD | TBD | TBD | TBD |
| PCB hot spot | TBD | TBD | TBD | TBD |
| Fuse / holder / terminals | TBD | TBD | TBD | TBD |

A thermal pass requires verified component identity, relevant datasheet limit, derating and margin. A surface temperature alone does not establish semiconductor junction temperature.

## 7. +5 V station harness measurements

Measure at every station connector under the maximum representative simultaneous sensor load. Measure local sensor ground relative to board GND_SENSOR as well as the supply voltage. Do not infer remote sensor voltage from the board regulator output.

| Station | +5 V at connector (V) | Local GND offset (mV) | Both sensor currents (mA) | Harness one-way length / gauge | Notes |
|---|---:|---:|---:|---|---|
| ST01–ST16 | TBD — enter one row per station | TBD | TBD | TBD | |

Add one explicit row for every station before closing this gate. Record cable type, conductor material, cross-section, connector contact resistance and temperature. Confirm each sensor terminal remains within its specified 4.75–5.25 V range and quantify the analog ground-reference offset.

## 8. Protection architecture evidence

| Required input | Evidence / measured value | Status |
|---|---|---|
| Maximum legitimate continuous J1 voltage including uncertainty | TBD | OPEN |
| Startup / switchover overshoot envelope | TBD | OPEN |
| Required surge / EFT test level and waveform | TBD | OPEN |
| Surge generator source impedance / coupling | TBD | OPEN |
| Field cable routing and inductive exposure | TBD | OPEN |
| Lowest verified module input component withstand after derating | TBD | OPEN |
| Reverse-polarity fault current and required behavior | TBD | OPEN |
| Available prospective DC fault current at J1 | TBD | OPEN |
| F1/F2/F3 DC voltage and interrupt ratings | TBD | OPEN |
| Fuse time-current and total-clearing I²t curves | TBD | OPEN |
| Converter input capacitance and measured inrush | TBD | OPEN |
| Connector / wire / PCB current and temperature limits | TBD | OPEN |

### TVS decision worksheet

A candidate TVS is acceptable only if all of the following are demonstrated using worst-case datasheet values and the defined waveform:

- Maximum stand-off voltage at temperature is above the maximum legitimate continuous input, including measurement uncertainty and ripple.
- Maximum clamping voltage at the actual peak surge current is below the lowest verified downstream withstand limit, including wiring and PCB overshoot.
- Peak pulse current, pulse energy, repetition and thermal recovery are within the TVS rating.
- Leakage at maximum normal voltage and temperature is acceptable.
- Short-circuit failure, fuse clearing time, total-clearing I²t and copper/wiring withstand are coordinated.
- Powered-off, startup, brownout and power-down states do not create an unsafe current path.

If no candidate satisfies these constraints, document rejection of a direct shunt TVS and compare a series surge-stopper/OVP disconnect or replacement converter module. Do not relax the downstream limit or select a TVS from nominal voltage alone.

### Reverse-polarity decision worksheet

Evaluate independently from surge suppression. Compare series diode and MOSFET/ideal-diode options for worst-case voltage drop, dissipation at combined input current, thermal derating, VDS/VGS/SOA, startup, reverse current during power-down and short/open failure behavior.

## 9. Fuse coordination worksheet

Do not enter a fuse rating until all rows below are evidenced.

| Fuse | Protected conductors / load | Steady current | Inrush waveform | Available fault current | DC interrupt rating | Time-current / I²t evidence | Status |
|---|---|---:|---|---:|---:|---|---|
| F1 | Main 24 V input and distribution | TBD | TBD | TBD | TBD | TBD | OPEN |
| F2 | U1 input branch | TBD | TBD | TBD | TBD | TBD | OPEN |
| F3 | U2 input branch | TBD | TBD | TBD | TBD | TBD | OPEN |

Check selectivity using actual time-current curves and the available fault current. Lower nominal branch-fuse ratings alone do not prove selectivity. Check holder, terminal, wire and PCB copper limits and temperature derating.

## 10. Release gate and sign-off

Do not release schematic/BOM values or PCB fabrication until:

- [ ] Upstream PSU and redundancy module exact variants are identified.
- [ ] J1 normal envelope is measured and transient requirements are defined.
- [ ] Both converter module component sets are identified and qualified.
- [ ] Full +5 V and +3.3 V average/peak/inrush loads are measured.
- [ ] Startup, ripple, load-step and thermal tests pass with documented margin.
- [ ] All 16 station connector supply and ground offsets are measured.
- [ ] Reverse-polarity and surge protection architectures are calculated and fault-reviewed.
- [ ] F1/F2/F3 ratings and selectivity are supported by curves and fault-current evidence.
- [ ] USB / external 3.3 V power-source interaction is verified on the exact DevKit.
- [ ] Isolation and ground-bond requirements are preserved.
- [ ] Updated schematic, BOM and PCB pass ERC/DRC and independent review.
- [ ] Prototype passes the documented bench plan.

| Review role | Name | Date | Decision / signature |
|---|---|---|---|
| Hardware designer | TBD | TBD | |
| Electrical reviewer | TBD | TBD | |
| Test / commissioning | TBD | TBD | |

**Disposition remains HOLD until evidence is complete.** This worksheet creates no component approval and does not change any schematic, BOM, footprint, fuse, protection threshold or PCB geometry.
