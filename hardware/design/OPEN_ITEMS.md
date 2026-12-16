> **Legacy document notice (2026-12-16):** This file describes the earlier hierarchical KiCad design and the older 78-footprint placement branch. It is not authoritative for the current ProtoFlow project under `hardware/kicad/Toughening`. For the current schematic/PCB findings, corrected pressure divider, connector mismatch and remaining release holds, see `hardware/design/PROTOFLOW_ELECTRICAL_REVIEW_2026-12-16.md`. Do not use the old LM2596 or 12-page schematic references as descriptions of the current ProtoFlow board. The user has explicitly deferred regulator selection; do not modify that part pending their review.

Status: **hierarchical schematic passes CI; the native KiCad PCB at `hardware/kicad/Toughening-Controller.kicad_pcb` is a placement-only prototype, not a fabrication layout. Latest placement commit: `e8c54a74c7e54dc988affe9352df1f9b4a4597c6` (78 candidate footprints placed; 30 physical components explicitly held; zero missing libraries; zero netlist pin/pad mismatches; zero custom footprint geometry errors; zero cross-footprint copper-pad overlaps; 1.050 mm minimum pad gap). The 10 current physical-footprint items are 2 RJ45 jacks, 2 screw-terminal/power interfaces, 3 MUX modules, 2 LM2596 modules and 1 ESP32 DevKit. The former 20-position RJ11 family is removed from the user's current physical selection; 20 legacy schematic references still need interface-level cleanup and are not to receive footprints. The 3 MF563 fuse-holder candidates are now placed in a separate service column. Latest KiCad CI run #657 (`49069575328`) completed successfully and exported all schematic pages; the placement-only DRC regression gate passed with 110 unconnected items intentionally remaining. The board still has no Edge.Cuts outline or copper routing; full DRC, connector/module qualification, power/analog calculations, physical pinout verification, bench tests and fabrication approval remain open. Active branch: `hardware/complete-hierarchical-design`. The root contains POWER_MUX_ADDRESS, MUX, PRESSURE_INPUTS, TEMPERATURE, logical ESP32, both PLC input banks, STATUS_OUTPUT and four logical connector pages. **Do not interpret schematic ERC or placement-only DRC success as fabrication approval.**

**Latest legacy-sheet CI verification (KiCad 9.0.8, 2026-12-10):** commit `3eab976f94b4362ecd0002cb0b2a52e5580130b7` exports the existing one-page A3 portrait draft to PDF, SVG and KiCad netlist. Full ERC reports **0 errors and 0 warnings**. The four PC817 address stages also pass the dedicated pin-to-net checker. This result validates only the inherited power/address draft; it does **not** validate the not-yet-captured 16-station hierarchical design, ADC front end, PLC input bank, connectors or temperature sheet. The new canonical station map is separately checked by CI. Do not interpret legacy-sheet ERC success as fabrication approval.

## A. Resolve before schematic freeze
1. **Exact MUX IC marking:** confirm the physical module IC marking and board pin labels. ECA advertises CD74HC4067 / HP4067; do not substitute HCT assumptions.
2. **MUX supply:** use +5 V as the design target for all three mux modules, after verifying module VCC range and actual board connections.
3. **Address interface:** implement the four PC817 channels as emitter followers: collector to +5V_SYS, emitter to MUX S0–S3, 10 kΩ emitter pull-downs to GND_LOGIC, and active-low PC817 LEDs driven from +3V3_LOGIC through 300 Ω series resistors into ESP32 GPIOs. Verify PC817 SMD pin numbering.
4. **Address HIGH-level acceptance:** measure the address HIGH at every mux S pin. It must exceed the exact selected IC's guaranteed VIH at the maximum measured +5V_SYS, with margin, across all four address patterns and worst-case conditions. For TI CD74HC4067 HC inputs, VIH(min) is 0.7 × VCC (3.15 V at VCC=4.5 V; 3.5 V at 5.0 V; 3.675 V at 5.25 V). Thus the former fixed 3.5 V criterion is not sufficient if +5V_SYS can reach 5.25 V. Use the actual module IC marking and measured rail maximum; do not use HCT thresholds unless the IC is confirmed CD74HCT4067. The PC817 datasheet CTR test point does not itself guarantee emitter-follower voltage; verify the actual circuit on the selected part and load before connecting the MUX. Do not silently substitute a different topology.
5. **Firmware polarity:** retain TM_MUX_OPTO_INVERTED=true only with the specified active-low LED wiring. Verify channel 0–15 is selected correctly in a logic-analyzer/bench test.
6. **Pressure divider:** preferred candidate is two common-output dividers, each 12.0 kΩ upper / 10.0 kΩ lower, 1%, nominal ratio 0.4545. This maps 4.5 V to 2.045 V and a 5.25 V high-side case to 2.386 V. Treat these values as a design candidate only; verify exact sensor/MUX output limits, resistor tolerance, ADC behavior, protection and settling before freeze. Do not use the two 10 kΩ trimmers as the production divider.
7. **BAT54S protection:** verify exact pinout/topology. Select a valid clamp arrangement supported by the datasheet; do not assume BAT54S is BAT54C.
8. **PLC input circuit — topology captured; physical validation open:** preserve the user-confirmed series path PLC +24 V → 4.7 kΩ → red indicator LED → PC817 pin 1, with PC817 pin 2 returning to PLC 0 V. On the output side, PC817 pin 4 goes to the corresponding MUX-S channel, pin 3 goes to GND_LOGIC, and one external 4.7 kΩ pull-up from +3V3_LOGIC is installed at the MUX-S common output / GPIO27. GPIO27 is configured as INPUT; do not rely on the internal pull-up. Do not connect the collector to +3V3 and do not add a per-channel pull-down. Active PLC turns the optocoupler on and pulls the selected signal LOW; inactive PLC leaves it HIGH. This matches firmware's active-LOW station interpretation. The tested 4.7 kΩ series value is retained with a 1206 field resistor, minimum 0.5 W rated part as the preferred selection; if retaining a 0.25 W 1206, require documented thermal derating evidence proving adequate margin at the actual board ambient. Confirm the exact part's working-voltage limit and power derating from its datasheet. Do not use the old 0.094 W estimate as a 30 V worst-case value: with 2.6 V combined LED drop and a −5% resistor (4.465 kΩ), 30 V gives about 6.14 mA and 0.168 W per resistor. Validate the actual LED drops, supply maximum, resistor rating and ambient-temperature derating; redesign if required margin is not met. Add one external 4.7 kΩ 0805 pull-up from +3V3_LOGIC to STATION_STATUS_SIG at the MUX-S common output / GPIO27. Configure GPIO27 as `INPUT` (not dependent on its internal pull-up); do not add per-channel pull-downs or a 5 V pull-up. Verify PC817 sink voltage and status settling with the real MUX and cable.
9. **Power budget / regulator qualification:** upstream device now identified as Siemens SITOP PSE202U 6EP1961-3BA21; its specified 24–28.8 V input and approximately Vin−0.5 V output imply a preliminary 23.5–28.3 V DC J1 planning envelope. ECA LM2596 CV/CC module item 3011015038 advertises 5–35 V input / 3 A maximum. Verify the actual cabinet voltage, transients, exact module component ratings, and complete `POWER_BUDGET_AND_REGULATOR_QUALIFICATION.md`. Measure the aggregate current of all 32 pressure sensors, three MUX modules, ESP32 Wi-Fi peak and DS18B20s; qualify both exact LM2596 modules for ripple, transient response, efficiency and thermal rise at 24 V input. Fuse ratings remain TBD until the load, inrush, wiring and fault behavior are measured.
10. **External 3.3 V injection:** define DevKit 3V3 pin connection and USB programming/service procedure to avoid regulator contention or back-feed.
11. **Ground topology:** the two LM2596 modules are non-isolated; explicitly join their 0 V references for +5V_SYS, GND_LOGIC and ESP32 operation. Use the single 0 Ω link R_GND_SENSOR_BOND on POWER_MUX_ADDRESS as the only GND_SENSOR-to-GND_LOGIC/ESP32 ADC reference bond. Do not add a second bond. Keep PLC_RETURN_0V isolated through PC817; review cable shield/chassis separately.
12. **Connector architecture — CHANGE REQUIRED:** the user has explicitly removed the RJ11 6P4C component from the current hardware selection. Do not assign an RJ11 footprint or include it in the physical BOM. The existing 20 schematic references (`J_ST01…J_ST16`, `J_TEMP_UPPER/LOWER`, `J_I2C_A/B`) are legacy and must be deleted or replaced once the new connector/interface and harness pinout are defined; do not infer a replacement. Continue the two RJ45 PLC ports (PLC 24 V — NOT ETHERNET) and separate KF300 PLC_RETURN_0V terminal, preserving isolation from GND_SENSOR and GND_LOGIC. The A–H logical IDs remain placeholders, not physical pin numbers.
13. **24 V input protection:** complete `24V_INPUT_PROTECTION_REQUIREMENTS.md`. The current +24V_PROTECTED node is only post-F1; reverse-polarity and transient suppression are not implemented. Define the real supply range/surge environment, choose and calculate the reverse-polarity topology and TVS (or document why omitted), coordinate F1 with TVS/wiring/fault current, and verify downstream voltage limits before PCB release.
14. **Fuse ratings:** choose main and rail fuse ratings from measured load current, wire gauge, inrush, available fault current and module limits; do not assign nominal values by guess.
15. **PCB creepage/clearance:** determine based on actual installation environment, pollution degree, overvoltage category and required isolation rating. PC817 presence alone does not establish a certified isolation barrier.

16. **ADC reconstruction is currently inconsistent with the captured divider candidate (confirmed source review):** `firmware/src/sensor_acquisition.cpp::reconstructMuxVoltage()` multiplies ADC pin voltage by `TM_MUX_FULL_SCALE_VOLTS / TM_ADC_FULL_SCALE_VOLTS = 5.0/3.3 ≈ 1.515`. The proposed hardware divider is 12 kΩ over 10 kΩ, so its ideal inverse ratio is `(12k + 10k)/10k = 2.2`, not 1.515. At a 4.5 V sensor output the divider produces about 2.045 V at the ADC; current firmware reconstructs only about 3.10 V, an error of roughly −31% relative to 4.5 V (before ADC calibration, tolerances and MUX effects). At 5.0 V, it reconstructs about 3.44 V rather than 5.0 V. **Do not deploy/calibrate this firmware with the 12k/10k divider as if the scaling were correct.** Before release, either approve a different analog front-end ratio or update firmware reconstruction using measured divider ratio and ESP32 ADC calibration, then add unit tests and bench points at multiple known voltages. Do not change the production firmware or user-approved design ratio implicitly as part of this hardware documentation task.

17. **ADC accuracy budget (new calculation gate):** with the ideal 12k/10k divider, 0.5–4.5 V sensor output maps to approximately 0.227–2.045 V at the classic ESP32 ADC; a 5.25 V fault/high-side case maps to 2.386 V. Espressif's classic ESP32 guidance places the approximate most-accurate 11 dB range at 150–2450 mV. Its datasheet's calibrated ADC1 total-error figure is up to ±60 mV in that range; referred through the ideal 2.2 divider gain this is ±132 mV sensor-side, or approximately ±0.132 bar for a 1 V/bar sensor. Thus the generic datasheet figure alone does not guarantee ±0.1 bar measurement accuracy. Keep 0.1 bar as display resolution only until board-specific multi-point calibration proves accuracy. Include actual resistor tolerance, sensor transfer curve, MUX R_ON/leakage, sensor source impedance, cable capacitance, ADC attenuation/core version, Wi-Fi noise and temperature. The detailed calculation and test procedure are in `BRINGUP_AND_BENCH_TEST_PLAN.md`, section 3.1. Classic ESP32 figures must not be applied until the exact DevKit SoC is confirmed.

## B. Verify against firmware
Current KiCad power/address sheet uses these corresponding nets:
- J1 pin 1: +24V_IN; J1 pin 2: GND_LOGIC;
- U1 LM2596 module: +24V_TO_BUCK_5V input, +5V_SYS output, GND_LOGIC return;
- U2 LM2596 module: +24V_TO_BUCK_3V3 input, +3V3_LOGIC output, GND_LOGIC return;
- four PC817C channels: ESP32_GPIO16..19, +3V3_LOGIC LED supply, +5V_SYS collector supply, MUX_ADDR_S0..S3 emitters and 10 kΩ pull-downs to GND_LOGIC.

Current firmware file firmware/src/sensor_acquisition.h proposes:
- address GPIOs: 16, 17, 18, 19;
- upper pressure ADC: GPIO34;
- lower pressure ADC: GPIO35;
- station status input: GPIO27 (`TM_STATION_STATUS_GPIO`) configured as INPUT, with one external 4.7 kΩ pull-up to +3V3_LOGIC at the MUX-S common output; selected active station reads LOW through its PC817 open-collector output;
- DS18B20 data: GPIO25;
- TM_MUX_OPTO_INVERTED=true;
- pressure voltage reconstruction currently based on nominal 5.0/3.3 ratio; this is incompatible with the 0.4545 divider candidate and requires a coordinated firmware update after electrical verification.

The four MUX-address optocouplers use active-low LED drive and emitter-follower outputs; this is separate from the 16 PLC-status optocouplers. The user-confirmed PLC-status output topology is conventional open-collector: PC817 collector to MUX-S channel, emitter to GND_LOGIC, with one external 4.7 kΩ pull-up to +3V3_LOGIC at the MUX-S common output and GPIO27 configured as INPUT. Active PLC pulls the selected channel LOW, matching firmware's active-LOW station-active interpretation. No firmware polarity change is required.

## E. Architecture consistency findings from firmware review

1. The acquisition code selects one station address and reads two analog mux outputs (GPIO34/GPIO35) plus a third shared station-status mux output (GPIO27). Therefore the physical architecture requires **three 16-channel mux devices/modules**: upper pressure, lower pressure, and station-active status. The phrase “two 16-channel muxes” applies only to pressure measurement; it must not be interpreted as the total mux count.
2. The analog muxes are targeted at +5V_SYS. The preferred capture candidate is two common-output dividers, each 12.0 kΩ / 10.0 kΩ, 1% (ratio 0.4545); verify worst-case sensor output, 5V rail tolerance, MUX limits, ADC accuracy/safe range, protection leakage and settling before freeze. The current firmware's 5.0/3.3 reconstruction multiplier is incompatible with this candidate.
3. The current firmware reconstructs voltage using a fixed 5.0/3.3 multiplier. Do not flash/deploy a board using the proposed 0.4545 divider until firmware reconstruction and calibration are updated to the measured transfer ratio. Keep this as a release-blocking hardware/software interface item.
4. TM_MUX_SETTLE_US=500 and four ADC samples are firmware assumptions, not validated settling guarantees. Bench-test the actual mux, divider, source impedance, ADC attenuation and channel-to-channel step response. Increase acquisition settling/discard the first conversion if measurements require it.
5. GPIO27 is a digital status input and is now named `TM_STATION_STATUS_GPIO`; retain this naming in future wiring and firmware documents.

## C. Bench validation sequence (before machine installation)
1. Power the board from a current-limited bench supply; verify no short and correct polarity.
2. Test each LM2596 module independently without ESP32 attached; adjust and measure output, ripple, startup and thermal rise.
3. Verify 3.3 V and 5 V rail behavior under representative load.
4. Verify all four PC817 address stages: LED current, emitter output voltage, off-state LOW, rise/fall time, and a HIGH level exceeding the exact selected HC/HCT part's guaranteed VIH at maximum +5V_SYS, with margin, at each S input.
5. Test all 16 address combinations and confirm channel 0–15 mapping on all three muxes.
6. Apply known safe voltages to each pressure channel; confirm no MUX or ADC pin exceeds its permitted range.
7. Verify analog readings at 0.5, 2.5 and 4.5 V per channel and across all 32 paths; check settling after channel switching.
8. Test each PLC input in its already-validated 0 V / +24 V states; verify active PLC produces LOW and inactive PLC produces HIGH at GPIO27 through the selected MUX-S channel, verify the 4.7 kΩ external pull-up produces a stable HIGH with all inactive channels and the real harness connected, and verify field-to-logic isolation.
9. Verify DS18B20 ROM mapping, CRC handling, disconnection behavior and shared-bus operation.
10. Run full 16-station scan with Wi-Fi active; confirm no ADC2 dependency and no missed channels.
11. Record measured divider ratios, ADC error, channel-to-channel crosstalk, noise and temperature.

## D. Release gate
Do not label the KiCad project fabrication-ready until:
- all items in section A are closed or explicitly accepted with evidence;
- schematic ERC has no unexplained errors;
- PCB DRC has no unexplained errors;
- connector pinout and polarity are reviewed;
- BOM footprints and package pinouts match stocked parts;
- generated Gerbers/drill files are inspected;
- a prototype has passed the bench validation sequence.


## F. Current implementation status (2026-12-12)

### Implemented and CI-checked
- The independent hierarchical root `Toughening-Controller.kicad_sch` integrates POWER_MUX_ADDRESS, three 16:1 MUX banks, pressure ADC conditioning, shared DS18B20 bus, logical ESP32 I/O, PLC inputs ST01–ST16 and four logical connector pages.
- Integrated KiCad CI run #304 exported all 12 hierarchical pages and reported **0 ERC errors and 0 ERC warnings**.
- The root-netlist contract checks all 48 MUX inputs and the station 01–16 map, common address/enable lines, both pressure dividers, DS18B20 pull-up, ESP32 logical GPIO allocation, the single `R_GND_SENSOR_BOND` link, 16 pressure connectors, 16 PLC signals, temperature/I²C ports and the separate PLC return terminal.
- The connector symbols intentionally use abstract contact IDs A–H and have no footprints. The ESP32 symbol is a logical interface block, not a physical 30-pin header pinout.
- The inherited `Toughening-Hardware.kicad_sch` remains preserved as a legacy reference and is not the active hierarchical root.

### Remaining engineering / physical verification
- Confirm exact CD74HC4067/HC-vs-HCT module marking, VCC limits, local decoupling and guaranteed VIH. For TI CD74HC4067 HC inputs, VIH(min)=0.7×VCC; with a 0.4 V design margin, require at least 3.55 V HIGH at VCC=4.5 V, 3.9 V at 5.0 V, or 4.075 V at 5.25 V. Calculate from the actual maximum rail and measure at every MUX S pin with 10 kΩ pull-downs and all three devices connected. Measure all 16 address patterns.
- Bench-verify the 12k/10k divider transfer including MUX on-resistance (TI CD74HC4067 reference: 70 Ω typ / 200 Ω max at 4.5 V), actual sensor output impedance/fault limits, ESP32 ADC transfer, settling, crosstalk and firmware scaling. Current firmware 5.0/3.3 reconstruction is not compatible with the candidate 0.4545 divider until updated and calibrated.
- Select and verify analog input protection; the 32 BAT54S stock parts may form one rail-clamp pair per channel (pin 1=GND_SENSOR, pin 3=signal, pin 2=+5V_SYS), but current limiting and +5V rail back-feed are unresolved. See PRESSURE_INPUT_PROTECTION_ANALYSIS.md. Optional ADC filter capacitor remains unresolved.
- Verify LM2596 continuous/thermal margins, fuse ratings, input protection and external 3.3 V / USB back-feed behavior.
- Inspect delivered RJ45/KF300 parts and confirm physical contact numbers, mating-face orientation, footprints, solder tails and ratings. Do not treat A–H logical identifiers as physical pin numbers. Remove/replace the 20 legacy RJ11 schematic references before schematic freeze.
- Confirm the exact ESP32 DevKit V1 board revision, physical header mapping, footprint and USB power path.
- Complete bench validation, PCB DRC, Gerber/drill review and fabrication release checks.


## G. Hierarchical design continuation — 2026-12-12

- PR #10 was merged into main as `bd7b95bbc1626f48ecdda3507fe1572579fa1a60`. The active design continuation is isolated on `hardware/complete-hierarchical-design`; do not edit main directly.
- The root hierarchy and all logical sheets are integrated. Latest confirmed integrated KiCad CI run #304 reports 0 ERC errors and 0 ERC warnings, and the hierarchical netlist validator passes all functional connector and channel contracts.
- The pressure RJ11 interface remains four conductors only: upper pressure, lower pressure, +5V_SYS and GND_SENSOR. PLC active signals use the two RJ45 connectors; PLC_RETURN_0V uses a separate KF300 terminal.
- The preferred pressure conditioning candidate remains two 12.0 kΩ / 10.0 kΩ 1% dividers (nominal ratio 0.4545). The current firmware multiplier 5.0/3.3 is incompatible; a coordinated firmware change is required only after the analog network is measured and approved.
- The logical ESP32 symbol deliberately does not assign physical 30-pin header numbers or a footprint. Connector symbols use abstract A–H identifiers only; physical contact mapping and footprints remain open.
- The single 0 Ω R_GND_SENSOR_BOND is the only intended GND_SENSOR-to-GND_LOGIC reference link. PLC_RETURN_0V remains isolated.
- No PCB placement/routing, Gerber/drill output or fabrication approval is granted by schematic ERC/netlist success.


## H. Focused electrical interface audit — 2026-12-12

This audit cross-checked the current root hierarchy, pressure-protection analysis, power-sheet specification and firmware acquisition implementation.

### H1. Confirmed software/hardware mismatch — release blocker

- `firmware/src/sensor_acquisition.cpp::reconstructMuxVoltage()` currently reconstructs sensor voltage as ADC voltage × (5.0 / 3.3), then clamps the result to 5.0 V.
- The preferred hardware candidate is a 12.0 kΩ / 10.0 kΩ divider **after each MUX common output**, with nominal ratio 10/(12+10) = 0.454545.
- Those are different transfer functions. If the 12k/10k divider is populated while the current firmware remains unchanged, reconstructed pressure voltage will be materially wrong. Do not populate/release this analog front end or deploy its firmware until the measured divider transfer and firmware scale are made consistent.
- Required future implementation: use a measured/calibrated divider ratio (not a nominal 5.0/3.3 constant), preserve ADC millivolt calibration, document the valid ADC range, and add tests for the transfer function including clipping/invalid values. Update calibration compatibility deliberately; do not silently reinterpret existing stored calibration.
- The divider is downstream of the 16:1 MUX and therefore **does not protect the MUX input pins**. Any sensor-port fault protection must be considered at the connector/MUX-input side or explicitly accepted as an unprotected fault mode.

### H2. Pressure input protection is intentionally unallocated

The 32 BAT54S parts remain stock, not approved BOM allocations. The proposed BAT54S rail clamp injects positive fault current into +5V_SYS and does not by itself limit sustained fault current. Before schematic capture, decide the actual fault envelope (sensor miswire only, ESD/transient, accidental DC voltage, or telephone-line connection), then calculate a coordinated series impedance/clamp/rail-energy path. Do not add 32 BAT54S symbols merely to make the schematic appear protected. Keep pressure RJ11 ports explicitly marked SENSOR ONLY / NO TELEPHONE LINE.

### H3. Three-MUX address interface is not electrically proven

The PC817 emitter-follower outputs and 10 kΩ pull-downs must be checked against the guaranteed VIH of the exact installed HC/HCT MUX at the measured maximum +5V_SYS. The firmware inversion is consistent with the documented intended polarity, but that does not prove logic-high margin or channel selection. Capture oscilloscope/DMM evidence at every S input and verify all 16 address codes with all three MUX devices connected before approval.

### H4. ESP32 power path remains deliberately open

The POWER sheet's external +3V3_LOGIC injection into the DevKit 3V3 pin is not approved until the exact DevKit revision, regulator path and USB back-feed behavior are established. Do not connect USB and external 3.3 V simultaneously unless the specific board power path is proven safe. This must be settled before assigning a physical ESP32 footprint/header pinout.

### H5. Next engineering order

1. Record exact pressure sensor model/datasheet and define credible connector fault cases.
2. Inspect/photograph exact MUX modules and both LM2596 modules; record IC and component markings and terminal order.
3. Measure cabinet/J1 min/max and transient behavior; measure 5 V/3.3 V rail loads and ESP32 Wi-Fi peak current.
4. Bench-test the MUX address optocoupler interface at maximum 5 V rail and verify all 16 channels.
5. Select and bench-qualify the analog protection topology and divider transfer; only then update firmware scaling and tests.
6. Identify the exact ESP32 DevKit revision and resolve external 3.3 V / USB service strategy.
7. Only after the above evidence: assign footprints, perform PCB DRC, review Gerbers/drills and run the complete bench validation.

No physical part, protection rating, connector contact numbering, fuse rating or fabrication release is approved by this audit.


### H6. Divider loading calculation — candidate values are not an ideal 0.4545 transfer

The nominal divider calculation (10 kΩ / (12 kΩ + 10 kΩ) = 0.454545) ignores the MUX on-resistance and sensor source impedance. With the TI CD74HC4067 on-resistance values cited in the design notes (70 Ω typical, 200 Ω maximum at the stated test condition), the simplified transfer becomes:

```text
V_ADC / V_SENSOR = 10k / (12k + R_SOURCE + R_ON + 10k)
```

Assuming R_SOURCE=0 solely to isolate the MUX contribution:
- R_ON=0 Ω: ratio 0.45455; 4.5 V input -> 2.045 V ADC node.
- R_ON=70 Ω: ratio 0.45310; 4.5 V input -> 2.039 V ADC node.
- R_ON=200 Ω: ratio 0.45045; 4.5 V input -> 2.027 V ADC node.

The real transfer also includes sensor output impedance, resistor tolerance, MUX supply/temperature dependence, board leakage and ADC loading. The MUX on-resistance figure is not a guaranteed universal bound across every module and operating condition; verify the exact IC datasheet conditions and physical part.

**Firmware consequence:** the current reconstruction multiplier 5.0/3.3 = 1.515 is not the inverse of the candidate divider transfer (approximately 2.20–2.22 before sensor source impedance). If the candidate divider were populated unchanged, the current reconstruction would report only about 68–69% of the true sensor voltage in this simplified model (roughly 31% low). This is a large deterministic scale error, not a minor calibration detail. The hardware candidate must remain marked NOT APPROVED until the actual assembled transfer is measured and firmware uses its measured inverse.

**Test requirement:** drive each pressure input with at least five traceable voltage points spanning the sensor's specified output range; repeat on all 32 channels, at minimum and maximum allowed +5V_SYS, after channel switching, and with the complete sensor cable/harness connected. Record per-channel slope, offset, noise, settling and channel-to-channel variation. Decide whether one common calibration is sufficient or whether per-channel correction is required. Check sensor output impedance and verify that the 22 kΩ nominal divider load plus MUX path does not disturb the pressure sensor output.

### H7. ADC protection boundary

The ESP32 ADC pin sees only the divided MUX common output in normal operation, but the 16 MUX channel pins still see the full sensor output. A protection element placed only at GPIO34/GPIO35 cannot protect the selected MUX channel from an overvoltage on a station connector. Conversely, a clamp at each MUX input must be designed for the fault energy and powered-off states, including possible injection into +5V_SYS. Keep these two protection boundaries distinct in the schematic and review checklist.


### H8. Series-resistor / fuse-function clarification — 2026-12-12

- The user's request for low-wattage series resistors on all 32 pressure inputs is recorded as a request for stronger input protection. **Do not treat an ordinary low-wattage resistor as a fuse.** Its overload/open-circuit behavior is not controlled; it may overheat, char or fail in an unsafe mode.
- A dedicated fuse or manufacturer-qualified fusible resistor may be evaluated if a defined sacrificial open-circuit function is required. Its time-current / overload curves, flame behavior, voltage rating and fault interruption rating must match the actual fault envelope.
- A per-channel series resistor also changes the analog transfer because it is in series with the 12 kΩ upper divider leg. First-order ratio changes from 0.45455 (no added resistance) to 0.43478 with 1 kΩ, 0.45005 with 220 Ω, and 0.37453 with 4.7 kΩ, before sensor output impedance and MUX R_ON. Do not keep the existing firmware scale or divider assumption if a series resistor is populated.
- At a simplified +30 V DC fault clamped near +5.3 V, 1 kΩ carries about 24.7 mA and dissipates about 0.61 W; 0.25 W is inadequate for sustained fault. A 220 Ω resistor would dissipate about 2.77 W. These are illustrative steady-state calculations, not guaranteed component operating points.
- The BAT54S upper clamp can inject fault current into +5V_SYS; at 32 simultaneous 1 kΩ-limited faults the illustrative aggregate is approximately 0.79 A. The LM2596 is not assumed to sink reverse current. Define rail energy absorption/shunt behavior and powered-off/phantom-power handling before approval.
- Keep the 32 BAT54S and 32 series resistors unallocated and the protection network unapproved until exact pressure sensor output impedance/fault behavior, credible connector fault cases, exact MUX ratings, resistor/fuse curves, rail clamp energy path, and scan settling are verified.
- Full calculations and provisional design direction are in PRESSURE_INPUT_PROTECTION_ANALYSIS.md.


### H9. Refined 32-channel pressure protection candidate — 2026-12-12

- TI CD74HC4067 Rev. D recommends analog switch I/O from 0 V to VCC; the ±20 mA input-diode current is an absolute-maximum stress rating, not a normal operating target. A BAT54S clamp to +5V_SYS sits approximately one Schottky Vf above the rail during conduction, so it is a transient clamp concept, not proof that sustained overvoltage is within recommended operation. Confirm exact MUX marking and measure clamp voltage/current under fault.
- New evaluation candidate: 4.7 kΩ per channel, 0.5 W flameproof resistor, BAT54S rail clamp per channel, and common divider upper leg re-evaluated near 7.32 kΩ with 10.0 kΩ lower leg. First-order sensor-to-ADC ratio is 10k/(4.7k+7.32k+10k)=0.45413, close to existing 10k/(12k+10k)=0.45455; include MUX R_ON, sensor source impedance, resistor tolerances and ADC acquisition effects in final calculation. This candidate is not approved for fabrication.
- At +30 V fault and assumed 5.3 V clamp, 4.7 kΩ gives approximately 5.26 mA and 0.13 W per resistor; 32 simultaneous faults could inject approximately 168 mA into +5V_SYS. The buck is not assumed to sink current. A properly engineered +5V_SYS shunt/energy path and powered-off/phantom-power test remain mandatory.
- A 0.5 W flameproof resistor is an evaluation choice for thermal margin, not a fuse. If an intentional open-circuit trip is required, evaluate a specified fuse or manufacturer-qualified fusible resistor with documented time-current and overload curves.
- Full TI limits, calculations, gain preservation and design gates are in PRESSURE_INPUT_PROTECTION_ANALYSIS.md. No schematic or firmware change is authorized until the rail-energy path and analog settling tests are closed.


### H10. Clamp energy destination and powered-off phantom-power review — 2026-12-12

- Added `PRESSURE_CLAMP_ENERGY_AND_POWER_OFF_REVIEW.md` to compare centralized +5V_SYS shunt, local GND_SENSOR clamp, separate clamp rail and controlled-disconnect approaches.
- No Zener, TVS, shunt setpoint or clamp topology is selected. A nominal part voltage is insufficient; normal rail tolerance, clamp I-V curve, dynamic resistance, temperature, simultaneous fault current and buck interaction must be evaluated.
- The 4.7 kΩ / 0.5 W + BAT54S candidate could inject about 168 mA into +5V_SYS for 32 simultaneous +30 V faults under the simplified 5.3 V clamp assumption. With +5V_SYS unpowered, the same BAT54S topology can phantom-power the rail and downstream devices.
- Required next evidence: exact pressure-sensor model/output impedance/fault behavior; exact MUX marking; measured +5V_SYS startup/ripple/shutdown envelope; controlled single- and multi-channel fault tests; powered-off/brownout tests; analog settling and crosstalk measurements.
- **Hold:** no protection-network schematic finalization, firmware scale change, BOM approval or fabrication release until the energy path and power-off behavior are demonstrated safe.


### H11. Layered +5V_SYS overvoltage protection architecture — 2026-12-12

- Selected the architecture for the next schematic-design stage: LM2596 5 V output → TPS25940L-Q1 latch-off eFuse source-side disconnect → protected +5V_SYS, with a precision active shunt directly across the protected rail.
- TPS25940-Q1 is selected as an architecture candidate because TI specifies 2.7–18 V operation, adjustable OVP/current limit and reverse-current blocking. It is not suitable on the 24 V bus. The TI Rev. E datasheet audit confirms TPS25940L-Q1 is the latch-off variant (TPS25940-Q1 is auto-retry), in a 20-pin 3×4 mm WQFN. The OVP/UVLO equations, current-limit relation and dVdT behavior are documented in 5V_RAIL_OVERVOLTAGE_PROTECTION.md. Exact divider/ILIM/dVdT values and PCB thermal implementation remain blocked on measured LM2596 rail envelope, peak load/inrush, and downstream safe maximum.
- The active shunt is separately required because pressure-input BAT54S clamps inject current downstream of the eFuse. It must sink the verified simultaneous-channel fault current; the current first-order 32-channel envelope is about 168 mA at the assumed 5.3 V clamp, approximately 0.89 W at the protected rail.
- The eFuse does not absorb downstream injection; the shunt does not replace source-side OVP disconnect. Both layers are required if the BAT54S-to-rail concept remains.
- Exact OVP setpoint, current limit, shunt threshold, MOSFET, fuse and resistor values remain TBD. No KiCad/BOM/fabrication approval yet.
- See `5V_RAIL_OVERVOLTAGE_PROTECTION.md` for architecture, sizing, coordination and qualification steps.


### H12. TPS25940L-Q1 datasheet-level refinement — 2026-12-12

- Narrowed the eFuse choice to TPS25940L-Q1 (latch-off) rather than the family shorthand TPS25940-Q1. This avoids automatic restart cycling during a persistent converter fault; fault recovery is intended to require deliberate service/reset.
- Verified TI Rev. E: 2.7–18 V operating input, 20 V absolute maximum; 0.5–5.3 A adjustable current limit with ±8% accuracy; 0.99 V typical OVP/UVLO rising thresholds; 42 mΩ typical / 64 mΩ maximum switch resistance; 20-pin 3×4 mm WQFN with exposed thermal pad.
- Documented the TI equations for OVP/UVLO divider, ILIM resistor and dVdT capacitor in 5V_RAIL_OVERVOLTAGE_PROTECTION.md.
- No component values are approved. OVP threshold cannot be safely calculated until actual LM2596 normal/startup/shutdown envelope and the strictest downstream safe rail maximum are measured. ILIM and dVdT likewise require peak load, inrush and output capacitance.
- WQFN assembly/thermal-via capability is now an explicit implementation gate; evaluate an easier-to-assemble alternative if this package cannot be reliably assembled and inspected.


### H13. Active-shunt comparator and current-limit coordination — 2026-12-12

- Added TLV3012B-Q1 as a comparator/reference evaluation candidate for the active shunt. Verified TI Rev. D: 1.65–5.5 V supply, 1.242 V reference with 1.5% initial accuracy, 6 mV typical internal hysteresis, push-pull output, POR/fail-safe inputs and 2 µs response (B version). This is not a selected BOM item.
- Identified a critical interaction: a direct MOSFET crowbar may draw source current through the eFuse and trip its 0.5 A minimum programmable current limit. The active shunt concept therefore now includes a dedicated series power resistor to limit shunt current; exact value and rating remain TBD.
- First-order 30–33 Ω / approximately 1 W calculations are illustrative only and require worst-case clamp voltage, resistor tolerance, thermal derating and measured 5 V load budget. Not approved for schematic or fabrication.
- The active shunt is scoped to downstream pressure-clamp injection only; it is not claimed as backup protection against a failed/bypassed eFuse or sustained buck overvoltage.
- Full details and test gates: `5V_RAIL_OVERVOLTAGE_PROTECTION.md`, section 10. No schematic/BOM/fabrication change authorized.


### H14. Active-shunt/eFuse current-balance correction — 2026-12-12

- Corrected the active-shunt analysis to distinguish external clamp-injection current from source current. Protected-rail balance is I_eFuse = I_normal_load + I_shunt − I_injected; the eFuse does not necessarily supply the full shunt current during the intended downstream-injection event.
- A false/independent shunt turn-on with zero injection is a separate case: the eFuse supplies the full normal load plus shunt current and may current-limit/latch off. Do not size or approve the shunt using a single undifferentiated current budget.
- Required cases: normal/shunt-off; maximum downstream injection; injection below/above shunt capacity; shunt falsely on with zero injection; eFuse disconnected with downstream injection continuing. Include tolerances, transient response and rail maximum.
- The 30–33 Ω / approximately 1 W estimate remains illustrative and is not approved. Its worst-case sink current must be proven at minimum threshold and maximum resistance; the 32-sensor +5 V load worksheet remains unpopulated.
- No shunt threshold, resistor, MOSFET, eFuse ILIM or protection topology is released. See section 10.6 of 5V_RAIL_OVERVOLTAGE_PROTECTION.md.

### H15. Pressure-sensor supply/load specification received — 2026-12-12

- User supplied pressure-sensor electrical data. Project uses pressure output only; both NTC leads on every sensor remain unconnected/open and NTC bias current is excluded from the power budget.
- Preliminary worst-case supply current: 15 mA per sensor × 32 = 480 mA sensor-only at nominal 5 V; sensor-only power = 2.40 W at 5.00 V. Typical aggregate is 192–320 mA. These values exclude three MUXes and all other +5V_SYS loads.
- Sensor supply requirement stated as 4.75–5.25 V. Pressure output is ratiometric, nominal 0.5–4.5 V at 5.00 V. Firmware/calibration must account for actual sensor supply and harness ground drop; exact sensor part number and transfer range remain unverified.
- Each station can retain a four-conductor pressure harness for its two sensors when +5 V and GND_SENSOR are shared: common +5 V, common return, upper pressure output, lower pressure output. Leave each sensor's NTC leads individually open. Confirm connector pinout, contact rating and wire gauge; two sensors may draw up to 30 mA per station under the supplied maximum.
- Critical eFuse implication: TI TPS25940L-Q1 datasheet table gives 0.53 A minimum current limit at R_ILIM=150 kΩ under stated test conditions. A 0.48 A sensor-only worst-case load would leave only about 50 mA to cover three MUXes and any other loads at that setting. This is not sufficient evidence to select that ILIM; compute the complete load and inrush budget first. The family minimum programmable setting must not be treated as a usable target without checking guaranteed tolerance and test conditions.
- The supplied sensor data is not yet tied to an exact manufacturer/model datasheet. Keep 15 mA as preliminary sizing input; exact model, output impedance, fault behavior and calibration transfer remain release gates.
- Detailed calculations and wiring assumptions recorded in POWER_BUDGET_AND_REGULATOR_QUALIFICATION.md, section 2.1. No eFuse setting, regulator rating, fuse or connector current rating is approved by this update.

### H16. ESP32 measurement of +5V_SYS for ratiometric pressure compensation — 2026-12-12

- User proposed dedicating an internal ESP32 ADC input to measure the 5 V pressure-sensor rail and use the measured value as a ratiometric calibration parameter. Accepted for design evaluation.
- Candidate pin GPIO32 / ADC1_CH4; GPIO34/35 remain pressure-MUX ADC1 inputs. GPIO33 retained as spare. ADC1 is required because Wi-Fi operates; do not use ADC2.
- Revised divider study: 12 kΩ from +5V_SYS to ADC node, 10 kΩ from ADC node to GND_LOGIC, ratio 0.454545; predicts approximately 2.16–2.39 V for 4.75–5.25 V rail. This fits the classic ESP32 11 dB recommended accuracy span (~0.15–2.45 V), but remains a calculation candidate, not a schematic/BOM release. Never connect +5 V directly to ESP32.
- Measure the rail at the sensor distribution node, not only at the buck output. Verify connector-level drop and whether one common measurement represents all 32 sensors. Use Kelvin sense if layout permits.
- Characterize ESP32 ADC nonlinearity, attenuation, noise, Wi-Fi interference, temperature drift and calibration against a DMM. Include divider tolerance and rail overshoot in the input-safety calculation.
- Firmware change is gated: use measured V5 as the ratiometric reference only after confirming sensor transfer function and measurement calibration. A single rail reading cannot compensate individual cable/ground drops or sensor tolerances.
- Full analysis in POWER_BUDGET_AND_REGULATOR_QUALIFICATION.md §2.2 and pin-map note in docs/PROJECT_SPECIFICATION.md. Not yet captured in KiCad or firmware.
- First-pass ADC filter study: 100 nF from GPIO32 ADC node to GND_LOGIC. With 10 kΩ/12 kΩ divider, Rth≈5.455 kΩ, τ≈0.545 ms, fc≈292 Hz; not yet an approved BOM value. Divider load at 5.00 V ≈0.227 mA.
- Classic ESP32 ADC Vref is nominally 1.1 V but varies by chip (Espressif cites about 1.0–1.2 V). Use the framework's supported ADC calibration scheme/eFuse data where available, multisampling, then calibrate the external divider against a DMM. Verify attenuation naming/range for the actual Arduino-ESP32 or ESP-IDF version.
- Provisional sensor equation if exact datasheet confirms 10–90% ratiometric output: ratio=Vout/Vsupply; normalized=(ratio−0.10)/0.80; pressure=normalized×confirmed full-scale. Full-scale range and endpoints remain unverified; no firmware conversion change yet.
- Official Espressif references: https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-reference/peripherals/adc/index.html and https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-reference/peripherals/adc_calibration.html. Expanded design notes in POWER_BUDGET_AND_REGULATOR_QUALIFICATION.md §2.2.

- **ADC accuracy correction (2026-12-12):** the previous 10 kΩ upper / 12 kΩ lower proposal would produce 2.59–2.86 V, above the classic ESP32 11 dB recommended accuracy range documented in Espressif's older ESP-IDF guidance (~0.15–2.45 V). Superseded by 12 kΩ upper / 10 kΩ lower (2.16–2.39 V). This is a deliberate accuracy-margin improvement, not a released value. The current firmware uses `ADC_11db` and `analogReadMilliVolts()` on GPIO34/35 under PlatformIO espressif32@6.12.0; GPIO32 rail sampling has not been implemented. Official docs: https://docs.espressif.com/projects/esp-idf/en/v4.4/esp32/api-reference/peripherals/adc.html and https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-reference/peripherals/adc_calibration.html.
- Revised divider has Rth≈5.455 kΩ, load≈0.227 mA at 5 V. 100 nF remains an evaluation candidate (τ≈0.545 ms, fc≈292 Hz), not a BOM commitment.
- Do not confuse the sensor supply reference with the MUX-to-ADC reconstruction factor (currently 5.0/3.3). They are separate calibration stages; firmware must reconstruct the sensor output first, then normalize against measured sensor supply, only after validating the analog frontend and exact sensor transfer function.


### H17. Validate +5V distribution drop at all sensor connectors — 2026-12-12

- Sensor-only preliminary worst-case load is 32 × 15 mA = 480 mA; each station branch carries up to 30 mA for its two sensors. This excludes ESP32, optocouplers, DS18B20, MUX and other loads.
- Three CD74HC4067 devices add a small quiescent load; TI Rev.D table gives up to 160 µA/device at the most severe listed temperature range (0.48 mA for three), subject to exact device suffix/conditions. Rail-sense divider adds ~0.227 mA at 5V. Neither figure qualifies the complete power budget.
- Bench qualification procedure and proposed acceptance gates are in POWER_BUDGET_AND_REGULATOR_QUALIFICATION.md §2.3. Measure regulator output, board distribution sense node, every station connector +5V and local ground offset at no-load, partial load and full 32-sensor load; capture transients with an oscilloscope.
- Require all actual sensor connector voltages to remain within the supplied 4.75–5.25V sensor operating range at full load and worst intended input/temperature. Exact pressure-accuracy budget is not yet specified, so no arbitrary millivolt drop limit is assigned.
- Do not raise regulator output to mask remote cable drop; that may overvoltage nearby sensors. If the spread is material, redesign distribution (star branches/heavier trunk/remote sense/per-zone sensing) before firmware ratiometric compensation.
- No measured results exist yet. This is a required bench test, not a claim that the current wiring passes.


## Regulator candidate conflict — added 2026-12-12

- MP1584EN was considered as a later 24 V-to-5 V converter candidate, but it is **not approved for direct J1 input**: the identified SITOP PSE202U-derived normal planning envelope is 23.5–28.3 V, while MPS specifies 4.5–28 V recommended operation and 30 V absolute maximum. The 28.3 V planning high end is outside recommended operation; the absolute maximum is not a design target or transient allowance. MPS also marks MP1584 as not recommended for new designs.
- Keep the two ECA LM2596 modules as the current documented candidate baseline only. Verify complete module component ratings, measured J1 transients, output behavior and thermal performance. Seller-advertised 5–35 V input does not prove transient immunity.
- Follow `REGULATOR_INPUT_COMPATIBILITY_AUDIT.md`. Do not change the schematic/BOM to MP1584 unless an upstream stage demonstrably guarantees the converter's operating range with transient margin and the complete module is qualified.

### H18. Pressure calibration voltage-domain contract — 2026-12-12

- Confirmed firmware chain: `analogReadMilliVolts()` measures the physical ESP32 ADC pin; `reconstructMuxVoltage()` applies a fixed 5.0/3.3 multiplier; `SensorSnapshot.pressureVoltage[][]` stores the reconstructed 0–5 V estimate; `calibratedPressure()` applies the per-channel 2-point / 5-point conversion to that estimate; live `raw_pressure_voltage` reports the same reconstructed estimate, not the physical ADC pin voltage.
- Approved protocol v1.2.0 calls calibration points “ADC-input volts (0–5 V, after any divider)”. This is ambiguous/inconsistent with the actual firmware calibration coordinate, which is reconstructed sensor-side voltage. Do not silently reinterpret approved DR-27/DR-30 or protocol fields.
- A fixed calibration may absorb a stable scale error mathematically, but it cannot make the reported raw-voltage field physically accurate, correct changing transfer behavior, or prove ADC input safety.
- The preferred future clarification is to explicitly define calibration x-values as reconstructed pressure-sensor output volts, retain a separate physical ADC-pin millivolt diagnostic if needed, and version any protocol semantic change. This is a proposal only; no contract decision has been made.
- Add end-to-end tests for ADC millivolts → ADC pin volts → reconstructed sensor volts → per-channel conversion, plus NVS persistence and PC/ESP32 agreement. Validate all 32 channels at five or more traceable points and independent intermediate points.
- Full source-path evidence, terminology table and test plan: `PRESSURE_CALIBRATION_VOLTAGE_DOMAIN_AUDIT.md`.
- **Hold:** do not change calibration NVS layout, protocol v1.2.0, firmware scaling or schematic until the voltage-domain meaning and final measured analog transfer function are agreed.


### H19. Calibration channel validation and NVS durability — 2026-12-12

- Audited the 34-channel browser settings model, pressure channel mapping, legacy 64-record NVS migration, HTTP validation, interpolation and persistence path.
- Confirmed IDs 1–32 are station-major upper/lower pressure channels; IDs 33/34 are shared upper/lower DS18B20 channels and are not voltage-calibrated. Legacy migration maps only the old pressure slots (P1/P2) for all 16 stations and intentionally drops legacy per-station temperature calibration.
- Confirmed browser and firmware both use 2-point/5-point piecewise-linear conversion with first/last-segment extrapolation inside the valid window. Calibration values are only constrained to finite numbers; no approved pressure output unit/range exists yet.
- Additional hardening gaps: valid_window accepts extra array elements; duplicate channel IDs are last-write-wins; missing/non-array channels can yield a successful no-op; NVS marker is sizeof(CalibrationChannel), not an explicit schema version; save writes multiple keys sequentially and publishes candidate settings to RAM before persistence succeeds.
- PC protocol test T-P08 is explicitly skipped because remote config_set is deferred; firmware currently rejects remote config_set. Do not claim PC-to-ESP32 remote calibration is implemented.
- Required tests: all 32 ID boundaries; 2/5-point knots/interpolation/extrapolation parity; malformed JSON and duplicate IDs; unique-value legacy NVS migration mapping; current-layout reboot persistence; injected NVS write/read failure behavior; PC/ESP32 agreement after H18 voltage-domain decision.
- Full evidence and release test plan: `CALIBRATION_NVS_AND_CHANNEL_MAPPING_AUDIT.md`.
- **Hold:** no NVS schema, protocol, calibration value limits or voltage-coordinate changes until approved engineering units/pressure range and H18 sensor-side-versus-ADC-pin voltage semantics are resolved.


### H20. Firmware calibration regression tests and NVS failure atomicity — 2026-12-12

- Existing `firmware/tests/web_ui_contract.mjs` validates static UI assets, LED pin parity and shared-temperature dashboard markup only; it does not execute calibration conversion, channel mapping, HTTP validation, NVS migration or persistence.
- No dedicated native firmware unit-test target or fake Preferences/NVS adapter was found. PC test T-P08 remains intentionally skipped because remote `config_set` is not implemented.
- Additional migration risk: legacy migration writes the new `cal_blob` and then `cal_ver`, but ignores the return value of the version-marker write. A failed marker write can leave the new blob paired with an old/default marker and cause a later boot to classify it as a layout mismatch.
- `settingsSave()` writes independent NVS keys sequentially without a generation/commit marker or read-back verification. Settings POST and calibration copy publish mutations to live RAM before durable save succeeds. On failure the API returns storage_error, but RAM may remain changed; multi-key NVS state may be mixed after interruption.
- The recursive state mutex is used by nested save paths; this audit did not identify a mutex deadlock in the inspected POST/copy paths.
- Required architecture: portable calibration core + native tests; fault-injectable Preferences adapter; strict HTTP request tests; HIL reboot/power-interruption tests. Define an old-or-new complete-state invariant before introducing a two-slot/journal scheme or schema-versioned blob.
- Full analysis and staged plan: `FIRMWARE_CALIBRATION_TEST_GAP_ANALYSIS.md`.
- **Hold:** no NVS format or save-order modification until migration behavior, power-loss semantics and rollback strategy are covered by tests. No claim of actual flash corruption is made; these are confirmed code paths with unverified hardware failure outcomes.


### H21. Per-channel pressure MUX input protection boundary — 2026-12-12

- Direct review of `hardware/kicad/PRESSURE_INPUTS.kicad_sch` confirms the two 12 kΩ / 10 kΩ dividers are located after the upper/lower MUX common outputs. The current sheet contains no per-channel series impedance or clamp at the 32 sensor-to-MUX input paths.
- Therefore the common-output dividers scale the selected signal for GPIO34/35 but do not protect the MUX channel pins against a connector/sensor overvoltage, miswire, ESD or powered-off fault.
- Keep three boundaries separate: field connector-to-MUX input protection; MUX COM-to-ESP32 ADC scaling/protection; and clamp-current absorption/rail protection on +5V_SYS.
- BAT54S-to-+5V_SYS remains an unapproved candidate: it can inject aggregate fault current into the 5 V rail and may phantom-power the board when rails are off. Do not allocate the 32 stock parts or release a rail clamp/shunt until exact part data, credible fault envelope, eFuse/shunt energy path and power-off tests are complete.
- Evaluate per-channel series impedance plus a datasheet-qualified clamp, dedicated clamp rail, or a justified no-clamp design. Calculate normal signal error, resistor pulse/continuous power, clamp current, simultaneous faults, MUX recommended/absolute limits, leakage, capacitance, settling and all power-sequencing states.
- A 4.7 kΩ / 0.5 W per-channel resistor with a revised common divider has appeared as a candidate only. It is not an approved value or BOM item; verify sensor source impedance, exact MUX, resistor derating, clamp behavior and complete transfer function before capture.
- Full boundary analysis and bench matrix: `PRESSURE_INPUT_PROTECTION_BOUNDARY_AUDIT.md`.
- **Hold:** no PCB release until the 32-channel field-input protection decision and the +5V_SYS injected-energy/powered-off behavior are resolved and measured.


### H22. ESP32 DevKit external 3.3 V source interaction — 2026-12-12

- POWER_MUX_ADDRESS currently shows U2 as a generic LM2596 module generating +3V3_LOGIC and intends to feed the ESP32 DevKit V1 3V3 header directly.
- The exact DevKit manufacturer/revision, onboard 3.3 V regulator, USB VBUS path, USB-UART power path and reverse-current behavior are not identified. “DevKit V1” alone is not an adequate power-interface specification.
- Simultaneous USB and external 3.3 V can cause source contention or back-feed depending on the exact carrier implementation. Do not assume the 3V3 header is reverse-current safe.
- Identify the exact board and characterize USB-only, 5V-header-only and external-3V3 states with a current-limited supply. Measure regulator output current, VBUS back-feed, ESP32 rail droop and Wi-Fi peak load.
- Select one controlled arrangement: onboard 5 V regulation, mutually exclusive source jumper plus verified USB path, reverse-blocking power mux/load switch, or a defined custom ESP32 carrier.
- The LM2596 modules are non-isolated; +5V_SYS and +3V3_LOGIC share the common ground domain. Do not describe these rails as galvanically isolated.
- Full audit and test matrix: `ESP32_DEVKIT_EXTERNAL_3V3_POWER_INTERFACE_AUDIT.md`.
- **Hold:** no external +3V3_LOGIC connection to the DevKit 3V3 pin in the released BOM/PCB until the exact board and power path are verified.


### H23. 24 V input protection compatibility and transient coordination — 2026-12-12

- Audited the documented J1 → F1 → +24V_PROTECTED → F2/F3 → LM2596 topology. The current net name remains post-main-fuse only; reverse-polarity and transient protection are not implemented.
- Derived normal planning envelope remains approximately 23.5–28.3 V from the identified SITOP PSE202U redundancy module; this is not a measured J1 envelope. The ECA LM2596 module item 3011015038 is seller-advertised for 5–35 V input, not a verified transient rating.
- Critical compatibility gate: a TVS must have stand-off above the legitimate maximum continuous input, while its worst-case clamp at the defined surge current must remain below the lowest verified downstream limit. With only 6.7 V between the derived 28.3 V normal high and the advertised 35 V module ceiling, a conventional shunt TVS cannot be assumed to meet both conditions. Exact module capacitor/diode/controller ratings are unknown.
- Do not select a TVS, fuse, reverse-polarity MOSFET or input capacitor by nominal 24 V alone. Obtain upstream PSU model/specifications, measure J1 across startup/load/switchover, characterize the surge waveform/source impedance and inspect both LM2596 modules.
- Compare a coordinated TVS/fuse stage, an overvoltage disconnect/surge-stopper, and replacement with a documented converter whose input/surge ratings cover the actual environment. Calculate fuse clearing, TVS energy, capacitor derating, wiring and PCB loop inductance before schematic capture.
- Detailed requirements and test plan: `24V_INPUT_PROTECTION_COMPATIBILITY_AUDIT.md`. No schematic/BOM/fuse/footprint value was changed or approved.
- **Hold:** no PCB release until the input environment and downstream withstand limits are documented and the protection architecture passes controlled bench validation.


### H24. Physical connector contact mapping and footprint qualification — 2026-12-12

- The hierarchical schematic intentionally uses abstract RJ11 A–D, RJ45 A–H and KF300 A/B identifiers. These are not physical pin numbers; no connector footprint is assigned.
- Clarified that 6P4C means six positions/four installed contacts; the four contacts occupy the four center positions (2–5) in the standard modular arrangement. This alone does not establish logical signal order because mating-face/PCB-side viewing direction, latch orientation and cable straight/reverse wiring must be verified.
- The exact Jahan Electronics right-angle RJ11 listing lacks a verified pin-numbered mechanical drawing in current project evidence. Do not borrow dimensions or numbering from unrelated generic 6P4C jacks.
- RJ45 seller data does not provide a complete verified solder-tail/hole-pattern drawing for the exact delivered part. Confirm exact variant, contact-to-tail continuity, pin numbering, pegs, tail coordinates, insulation and warning visibility before footprint assignment.
- KF300 evidence has a dimensional conflict: listing headline says 5.0 mm pitch while a seller response reports 4.4 mm center spacing. Manufacturer-family references to 5.00 mm do not prove the exact seller-delivered part. Measure the actual sample; do not select a 5.00 mm footprint by family name.
- Required qualification: exact part marking/revision, mating-face and PCB-side photos, continuity map, actual cable end-to-end wiring, caliper measurements, 1:1 fit check, contact heating/current test and review of isolation/creepage. Full procedure: `PHYSICAL_CONNECTOR_PINOUT_AND_FOOTPRINT_AUDIT.md`.
- No schematic pin numbers, footprints, connector BOM ratings or PCB geometry were changed. **Hold:** physical connector release remains blocked pending exact samples/drawings and measurements.

### H25. Pressure-station shared return, harness voltage drop and analog reference offset — 2026-12-12

- The selected station connector architecture uses four conductors for two analog outputs, shared +5V_SYS and shared GND_SENSOR. Both sensors draw from the same station supply/return; preliminary worst-case branch current is 30 mA per station.
- The shared return carries both sensors' supply current. Its voltage drop raises the local sensor ground relative to board GND_SENSOR and can appear as an additive offset on both analog outputs. A board-level +5V_SYS measurement does not observe or correct this station-specific ground offset.
- Added `PRESSURE_STATION_HARNESS_GROUND_AND_VOLTAGE_DROP_AUDIT.md` with parametric equations, illustrative AWG24/26/28 cable-drop calculations at 1/5/10/20 m one-way, shared-return analysis, architecture alternatives and bench qualification matrix.
- Illustrative calculation only: at 30 mA, 20 m one-way AWG28 gives about 255.5 mV pair drop and 4.745 V from a 5.000 V board node, before connector/contact and temperature effects. This is not a claim about the installed harness; actual cable length/gauge are unknown.
- Do not treat a common 5 V rail-sense ADC reading as proof that all station sensor supply voltages or signal reference grounds are equivalent. Measure each connector's +5 V and local GND_SENSOR offset under full load.
- Required evidence: exact cable length/gauge/material, contact and crimp resistance, connector current/thermal rating, actual sensor current, local sensor ground versus board GND_SENSOR, local-vs-board-referenced analog outputs, transient captures and approved pressure error budget.
- **Hold:** no wire gauge, connector current rating, 5 V setpoint increase, additional ground bond, harness pin reassignment, schematic or BOM change is approved. Physical harness measurements and pressure-accuracy allocation remain release gates.

### H26. Analog ground reference, MUX return currents and local decoupling — 2026-12-12

- Schematic review confirms the three MUX banks use +5V_SYS/GND_LOGIC; the two pressure divider bottoms use GND_SENSOR; and one 0 Ω R_GND_SENSOR_BOND is the intentional GND_SENSOR-to-GND_LOGIC reference link. PLC_RETURN_0V remains a separate isolated domain.
- This logical net arrangement does not prove physical star/Kelvin routing, low-impedance return paths, quiet ADC reference, or absence of unintended PCB/USB/instrument ground bonds. No PCB layout exists yet.
- The MUX schematic does not explicitly show per-device local bypass capacitors. Verify whether exact purchased MUX modules include adequate bypassing; add/qualify local decoupling in PCB design based on the exact IC/module datasheet and placement. Do not assume a generic module contains it.
- The shared station GND_SENSOR conductor carries both sensors' supply return currents. Its cable/contact drop and PCB return impedance can shift sensor ground relative to MUX GND_LOGIC and ESP32 ADC reference. A board-level 5 V sense reading cannot correct this offset.
- Added `ANALOG_GROUND_AND_MUX_RETURN_PATH_AUDIT.md` covering the schematic findings, proposed PCB current-return/Kelvin strategy, buck/ESP32 noise separation, instrumentation cautions and static/dynamic bench test matrix.
- Required evidence: exact module decoupling, four-wire bond resistance, all-station return drop under load, sensor-local-vs-MUX input voltage, ADC reference shift during Wi-Fi/MUX activity, crosstalk, settling and a formally approved pressure-error budget.
- **Hold:** retain the single intentional bond as the current logical architecture; do not add a second bond, arbitrarily split ground planes, add/change capacitors or release PCB copper geometry until placement/routing and bench evidence are reviewed.

### H27. Pressure-input protection, rail injection and powered-off fault behavior — 2026-12-12

- The 12 kΩ / 10 kΩ dividers are downstream of the two pressure MUXes and do not protect the 32 field MUX input pins. The MUX /E pins are tied enabled; no isolation may be assumed from an inactive channel state.
- BAT54S upper rail clamps can leave a MUX input above VCC by the diode forward voltage and inject current into +5V_SYS. This must be checked against the MUX recommended operating range, absolute maximum/current limits and actual pin waveform; a Schottky clamp alone is not proof of protection.
- The post-eFuse active shunt must be assessed during powered-off, brownout, startup and sensor-live/board-off conditions. Reverse blocking toward the buck does not absorb load-side injected current and does not by itself prevent phantom powering.
- Added `PRESSURE_INPUT_POWER_SEQUENCE_AND_FAULT_INJECTION_AUDIT.md` with separate field-input, MUX-COM/ADC and 5 V energy boundaries; ESD/cable exposure, normal loading, series-resistor/divider interaction, simultaneous faults, sequencing cases and a controlled fault-injection matrix.
- Existing 4.7 kΩ / 0.5 W per-channel resistor, 7.32 kΩ divider upper leg, BAT54S, TPS25940L-Q1 and active-shunt concepts remain evaluation candidates only. No part/value is approved; the resistor is not a fuse.
- Required evidence: exact sensor output impedance/power-off behavior, exact MUX and ESP32 orderable parts, normal/transient/fault voltage envelopes, clamp current and rail rise, powered-off phantom-power measurements, ADC pin current, ESD/EFT environment, thermal/SOA tests, and full-chain accuracy/settling/crosstalk.
- **Hold:** do not modify the protection schematic/BOM or release fabrication until the fault envelope and bench results close these gates.

### H28. Power-rail load envelope and LM2596 module qualification — 2026-12-12

- The 32 pressure sensors contribute up to 480 mA / 2.40 W at nominal 5.00 V (15 mA each), excluding all three MUX modules, status logic, protection leakage and other +5V_SYS loads. At 5.25 V the sensor-only upper-bound power is 2.52 W.
- The complete +3V3_LOGIC peak load is not quantified; ESP32 Wi-Fi transmit current, DevKit board loads and peripheral currents require measurement at the actual DevKit 3V3 pin.
- ECA LM2596 CV/CC module item 3011015038 is seller-advertised as 5–35 V input and 3 A maximum. This does not establish continuous thermal capability or the ratings of the exact fitted IC, diode, inductor and capacitors. Both purchased module revisions and component markings must be recorded.
- Derived J1 planning high is approximately 28.3 V, leaving approximately 6.7 V to the seller-advertised 35 V ceiling; this is not transient margin or a qualified component withstand limit. Input transient protection remains unresolved.
- TPS25940L-Q1 minimum programmable current limit (0.5 A nominal family lower boundary) is close to the 0.48 A sensor-only maximum; do not set its current limit until the full +5V_SYS load, MUX current, inrush and tolerance are measured.
- Added `POWER_RAIL_LOAD_ENVELOPE_AND_LM2596_QUALIFICATION_AUDIT.md` with load arithmetic, rail ownership, converter identification, input compatibility, dynamic/thermal measurement plan, eFuse coordination and fuse/wiring release gates.
- **Hold:** no regulator rating, fuse value, eFuse setting, shunt value, capacitor, connector rating, copper width or external ESP32 3V3 connection is approved until measurements and exact module/DevKit identification close the gates.


### H29. 24 V input protection selectivity, surge coordination and fault paths — 2026-12-12

- Re-reviewed the active POWER-MUX-Address sheet and confirmed the present path is J1 → F1 → +24V_PROTECTED, then F2/F3 to the two non-isolated LM2596 modules. No reverse-polarity device, TVS, surge-stopper, OVP disconnect or qualified input filter is captured. The net name +24V_PROTECTED means post-F1 only.
- The SITOP PSE202U 6EP1961-3BA21 evidence implies a derived 23.5–28.3 V normal planning envelope at J1, not a measured or transient envelope. ECA LM2596 module item 3011015038 is seller-advertised for 5–35 V; the actual module capacitor, diode, inductor and controller ratings remain unidentified. The 6.7 V difference between 28.3 V and the advertised 35 V ceiling is not a certified surge margin.
- TVS compatibility requires stand-off above maximum legitimate continuous voltage and worst-case clamping below the lowest verified downstream withstand limit. No suitable overlap can be demonstrated with current evidence; do not select a TVS by nominal 24 V or by the LM2596 IC absolute maximum. A series surge-stopper/OVP disconnect or better-rated converter assembly may be required if the TVS window is infeasible.
- F1 does not provide reverse-polarity protection. Evaluate series diode versus MOSFET/ideal-diode architecture independently, including loss, SOA, gate protection and reverse-current/power-down behavior.
- F1/F2/F3 require separate DC voltage and interrupt ratings, time-current curves, inrush compatibility, available fault current, wiring/connector/copper limits and TVS fault-energy coordination. Lower branch fuse nominal ratings do not alone guarantee selectivity.
- Added `24V_INPUT_PROTECTION_SELECTIVITY_AND_SURGE_COORDINATION_AUDIT.md` with topology review, fuse/TVS fault paths, inrush and power-down cases, layout constraints and a controlled qualification sequence.
- **Hold:** no 24 V protection component, fuse value, capacitor, schematic/BOM change or fabrication approval. Required evidence includes exact upstream PSU model, J1 startup/load/switchover measurements, defined surge waveform/source impedance, both LM2596 module component markings, branch load/inrush/efficiency, connector/wire ratings and fuse coordination.


### H30. Traceable field-measurement record for power and protection closure — 2026-12-12

- Added `HARDWARE_FIELD_MEASUREMENT_RECORD.md` as the controlled worksheet for collecting the missing installation and bench evidence. It separates manufacturer limits, catalogue claims, calculated planning values and actual measurements; blank fields remain explicitly TBD.
- The worksheet captures exact upstream PSU/redundancy identification, instrument calibration and measurement uncertainty, J1 startup/steady/load-step/switchover envelope, both LM2596 module component markings, simultaneous input/output power measurements, converter efficiency/loss, startup/inrush, ripple, load-step response and thermal equilibrium.
- Added station-by-station +5 V and local sensor-ground offset recording for all 16 stations. This prevents board-level rail readings from being mistaken for proof of remote sensor-terminal voltage or a common analog reference.
- Added explicit evidence gates for TVS stand-off/clamp compatibility, surge waveform/source impedance, reverse-polarity fault behavior, available DC fault current, fuse interrupt rating, time-current/I²t coordination and power-down fault paths.
- The worksheet intentionally selects no component and assigns no fuse/protection threshold. It does not convert the derived 23.5–28.3 V planning envelope into a measured limit and does not treat the ECA 35 V catalogue claim as a verified module withstand rating.
- **Disposition: HOLD.** The next design decision must be made from completed records and exact component datasheets; no schematic, BOM, footprint or PCB change is authorized by this item.


### H31. PCB layout architecture and verified-footprint gate — 2026-12-12

- Initial physical PCB audit found no `.kicad_pcb`. This was superseded by commit `ea539476`, which adds the placement-only board. The remaining state is unchanged: no complete connector/module footprint set, no board outline, no routed copper and no Gerber/drill package. The active project configuration files are currently minimal empty JSON objects; schematic ERC success is not PCB DRC.
- Added `PCB_LAYOUT_ARCHITECTURE_AND_FOOTPRINT_GATE.md` defining functional placement zones, provisional connector-edge strategy, the three ground-domain copper strategy, candidate four-layer stack-up, net-class policy, placement/routing order and future CI acceptance gates.
- Recorded the physical footprint blockers for 20 RJ11 6P4C jacks, two RJ45 PLC connectors, KF300 terminal(s), ESP32 DevKit V1, three CD74HC4067 modules, two LM2596 modules, PC817C SMD devices and fuse holders. The KF300 pitch conflict (5.0 mm listing headline versus 4.4 mm seller response) must be resolved by measuring the delivered part.
- The layout plan preserves the single intentional GND_SENSOR–GND_LOGIC bond and isolated PLC_RETURN_0V region; it also keeps converter switching loops away from pressure analog acquisition and the ESP32 antenna region.
- No final board dimensions, connector pin numbers, copper widths, isolation distances or protection parts were guessed. The committed placement-only PCB uses only candidate/verified footprints; completion remains gated on physical measurement of the held parts and exact mapping of the hierarchical netlist to their physical pins.
- **Disposition: PCB layout IN PROGRESS; fabrication HOLD.** This is a physical-design planning milestone, not a claim that a PCB file or manufacturing package has been completed.


### H32. Provisional passive footprints and automated footprint-readiness audit — 2026-12-12

- Assigned provisional KiCad 0805 footprints to the four 12.0 kΩ / 10.0 kΩ pressure-divider resistors and the 4.7 kΩ DS18B20 shared pull-up. The pressure-divider values dissipate only a small fraction of a standard 0805 resistor rating at the nominal 5 V MUX output; the final exact resistor MPN, working-voltage limit, tolerance and derating remain subject to BOM verification.
- Updated the BOM to make the provisional nature explicit. These are layout-enabling candidates, not a claim that the exact parts are stocked or approved for assembly.
- Added `.github/scripts/validate_pcb_footprint_readiness.py` and integrated it into the KiCad CI workflow. The validator parses the authoritative hierarchical root netlist, rejects duplicate references and unexplained missing footprints, and reports every intentionally blocked physical part.
- Explicit footprint blockers remain: 21 PC817 SMD placements, fuse holders, input terminal, two LM2596 modules, three MUX modules, ESP32 DevKit, 20 RJ11 jacks, two RJ45 jacks, KF300 terminal and the 0 Ω ground-bond link.
- The validator does not treat a populated footprint field as proof of mechanical fit. Exact part/package matching, pin mapping, 1:1 fit, board DRC and prototype review remain separate release gates.
- **Disposition: PCB preparation advanced; no fabrication-ready board is claimed.** The first physical board placement remains gated by connector/module dimensions and unresolved power/USB safety interfaces.


### H33. First netlist-bound PCB placement prototype — 2026-12-12

- Added `.github/scripts/generate_provisional_pcb_placement.py`. It consumes the root hierarchical KiCad XML netlist, loads standard library footprints, binds every netlist node to the corresponding footprint pad by reference/pin number and saves a native KiCad PCB.
- Initial prototype contains 53 of 108 root-netlist components. These are the assigned LEDs, 1206/0805 resistors, status NPN, status HCT14 and bypass capacitor.
- Explicitly held: 55 components, including every unqualified connector, ESP32 DevKit, three MUX modules, both LM2596 modules, PC817 packages, fuse holders and 24 V terminal.
- Generator checks: **0 missing footprint-library entries; 0 netlist-pin-to-pad mismatches**. The run created a 172 kB native `.kicad_pcb` and placement report as part of workflow run `49009046943` (commit `5acb702426594ff3d51774a313b947ccf150f3eb`).
- The prototype deliberately has no Edge.Cuts outline, no copper routing, no board stack-up, no mounting holes and no manufacturing approval. It is a placement/net-binding review artifact only; the provisional coordinates are not board dimensions.
- CI now also exports SVG from the generated PCB so that the placement can be visually reviewed. This export step is being added in commit `e53bf650fecc54ce0bd4f8adc08c3c2a3533f64c`.
- Next: validate KiCad's PCB parser/render on the generated artifact; refine placement after exact connector/module geometry is available; only then define board outline, mechanical holes, copper classes, planes, route and run PCB DRC.


### H34. PCB placement prototype validated by KiCad CLI — 2026-12-12

- Successful full workflow run: `49009482984`, commit `a352db62ff2f4632664fa99f60aa918e96627943`.
- KiCad 9.0.8 successfully generated a native `.kicad_pcb` from the authoritative root netlist and then parsed/rendered it to SVG using `kicad-cli pcb export svg`.
- Prototype inventory: **108 schematic components; 54 placed; 54 held; 0 missing library footprints; 0 netlist pin-to-pad mismatches.**
- The additional placed component is `R_GND_SENSOR_BOND`, using a provisional 0805 link footprint. It is still one intentional single bond only; the package and assembly option remain to be verified.
- The artifact contains the board, KiCad project settings, placement report and rendered SVG. It is available from workflow run `49009482984` under artifact `kicad-reports`.
- The SVG is a placement inspection drawing, not a board outline. KiCad parser/render success does not equal DRC pass. The prototype still has no Edge.Cuts, mounting holes, connector/module footprints, routed copper, zones, or Gerbers.
- Follow-up commits `e974431a` and `d80e8c46` improve the provisional coordinate grouping, label readability and station-bank labelling; their own CI rerun is pending at the time of this entry.
- KF300 evidence update: a KEFA manufacturer-family datasheet explicitly lists KF300-5.0 / KF300R-5.0 as 5.0 mm pitch, but it does not identify the delivered ECA item. Keep the terminal footprint blocked until the actual sample resolves the seller's 4.4 mm statement.


### H35. Provisional pad-overlap check — 2026-12-12

- Added a geometry check to `.github/scripts/generate_provisional_pcb_placement.py` that compares copper-pad bounding boxes between different placed footprints.
- Successful run: `49009824564`, commit `c6a8e44586d4780b46b963fcbeace523759c89fe`.
- Result: **54 footprints placed; 0 missing library entries; 0 schematic-pin/pad mismatches; 0 cross-footprint pad overlaps; minimum measured pad-to-pad gap 1.050 mm** among the currently placed components.
- This check only catches pad overlap in the partial placement. It does not establish the required design-rule clearance, courtyard spacing, thermal clearance, creepage/clearance, or a PCB DRC pass. The 54 blocked mechanical components are not included in this check.


### H36. Additional connector evidence — ECA RJ45 and KEFA KF300 — 2026-12-12

- ECA item 2171013002 product page provides a support-reply body envelope of 15 × 12.8 × 17.7 mm and lists 2.54 mm pin pitch, 8P8C and seller electrical ratings. It still lacks a complete pin-tail/peg coordinate drawing and exact manufacturer MPN. Keep its PCB footprint blocked until the sample's complete hole pattern and contact mapping are verified.
- KEFA's manufacturer-family datasheet lists KF300-5.0 / KF300R-5.0 at 5.0 mm pitch and M3 screw variant; ECA seller Q&A for item 2171012002 reports 4.4 mm. This family evidence narrows but does not resolve the exact delivered item. Keep the KF300 footprint blocked.
- ECA RJ11/Jahan listing remains inaccessible to the web reader and no exact mechanical drawing has been obtained; do not substitute unrelated 6P4C footprints.


### H37. Historical physical-footprint hold count — superseded

The original 54-item hold list was recorded before the 21 PC817C instances received their provisional Sharp SMT-gullwing footprint candidate. It is historical and must not be presented as the current placement count.

The current generated placement report holds **33** components:
- 24 connector interfaces: 20 RJ11, 2 RJ45, 1 KF300 PLC-return terminal and 1 24 V input terminal;
- 3 CD74HC4067 MUX modules;
- 2 LM2596 converter modules;
- 3 fuse holders;
- 1 ESP32 DevKit V1.

The 21 PC817C devices are included among the 75 provisional placements, but their exact stocked MPN and 1:1 physical fit remain a separate manufacturing qualification hold. No unassigned component is hidden or silently dropped.


### H38. Sharp PC817 SMT gullwing land pattern qualified as provisional candidate — 2026-12-12

- Independently retrieved the official SHARP PC817XxNSZ1B datasheet. It explicitly documents the SMT gullwing lead-form and a recommended land pattern: pad columns 8.2 mm apart, pad rows 2.54 mm apart, rectangular pads 2.2 × 1.7 mm. The package drawing shows the wide optocoupler body and pin functions; this is not the narrow SOP-4 footprint.
- The ECA PC817C SMD listing names Sharp and links a PDF filename matching the SHARP PC817XxNSZ1B series. The SMT rank-C model-lineup candidate is PC817X3NIP1B. However, the exact stock suffix and the delivered sample's body/lead geometry are not yet confirmed.
- Added custom project footprint `Toughening:PC817_Sharp_SMT_Gullwing_8.2x2.54` in `hardware/kicad/footprints/Toughening.pretty`, registered by `hardware/kicad/fp-lib-table`.
- Assigned this provisional candidate to 21 instances: 16 PLC station optocouplers, 4 MUX-address optocouplers and 1 status-output optocoupler. Pin map is 1 Anode, 2 Cathode, 3 Emitter, 4 Collector.
- Successful verification run `49010296074`, commit `4faa45913a3780847d6894f50db05ccb335775fa`: **108 schematic components; 75 placed; 33 held; 0 missing library footprints; 0 pin-to-pad mismatches; 0 cross-footprint pad overlaps; minimum pad gap 1.050 mm.**
- Remaining 33 physical holds: 24 connectors (20 RJ11, 2 RJ45, KF300, 24 V input terminal), 3 MUX modules, 2 LM2596 modules, 3 fuse holders and 1 ESP32 DevKit V1.
- The PC817 footprint is suitable for provisional placement only. Confirm actual stock MPN and 1:1 physical fit before fabrication. The board still has no outline, routing, zones, or DRC release.


### H39. Physical data needed to complete the remaining PCB placement

The remaining 33 held components are now limited to physical items with unresolved dimensions/pin maps: 20 RJ11 jacks, 2 RJ45 jacks, 1 KF300 terminal, 1 24 V input terminal, 3 MUX modules, 2 LM2596 modules, 3 fuse holders and 1 ESP32 DevKit. Their exact measurement requirements are consolidated in `hardware/design/PCB_PHYSICAL_MEASUREMENT_CAPTURE.md`.

The ECA RJ45 listing contributes a partial 15 × 12.8 × 17.7 mm body envelope and 2.54 mm pitch; the KEFA datasheet contributes a 5.0 mm KF300 family variant. Neither is sufficient to freeze the purchased parts' exact hole patterns. The remaining mechanical data cannot be inferred safely from product names or generic footprints.

The PCB work continues in the meantime with the current 75-part native KiCad placement artifact. The next physical milestone is to qualify the 33 held footprints, then import all 108 components, establish the real board outline and mounting holes, and only then route and run full DRC.


### H40. Custom PC817 land-pattern geometry validated in CI — 2026-12-12

- Extended the PCB placement generator to verify the custom PC817 footprint against the manufacturer reference land pattern: exactly pads 1–4, correct pad coordinates (±4.10 mm columns, ±1.27 mm rows), 2.20 × 1.70 mm pad size and correct pad numbering/orientation.
- CI also requires exactly 21 PC817C schematic instances and requires all 21 to use the project-specific Sharp SMT-gullwing candidate footprint.
- Successful run: `49010596202`, commit `7306bd0a3806819d8e703ddbd69bf538a1419fd7`.
- Results: **75 placed; 33 held; 0 missing footprint libraries; 0 schematic pin/pad mismatches; 0 custom footprint geometry errors; 0 cross-footprint pad overlaps; 1.050 mm minimum pad gap.**
- The custom footprint geometry is now machine-checked against the published SHARP reference dimensions. Exact ECA stock MPN and 1:1 physical sample fit remain separate manufacturing holds.


### H41. Native placement-only PCB committed to the repository — 2026-12-12

- After all KiCad export, ERC, connector, pressure, power-path, netlist/pad and custom-footprint geometry checks passed, the workflow committed a native PCB file to the active hardware branch.
- Board file: `hardware/kicad/Toughening-Controller.kicad_pcb`
- Commit: `ea539476e57537fc0ba9c9e818c8e12629f9d94f` — `pcb: update placement-only controller board [skip ci]`
- File size reported by GitHub: 235,340 bytes.
- It contains 75 placed footprint instances and their hierarchical net assignments, including the 21 provisional Sharp PC817 SMT-gullwing footprints.
- The CI workflow now refreshes this file on successful pushes to `hardware/complete-hierarchical-design`; it does not write to `main`.
- **This is a genuine native KiCad PCB document, but still a placement-only prototype.** It deliberately has no Edge.Cuts board outline, mounting holes, connector/module footprints for the 33 held components, copper zones, tracks, or manufacturing outputs. It has not passed full PCB DRC and is not for fabrication.


### H42. Placement-board automation made race-safe — 2026-12-12

- Added a per-branch KiCad workflow concurrency group with cancellation of superseded runs.
- Board auto-commit now runs only when the pushed commit changes a schematic, symbol, project footprint library/table, or the footprint-readiness/placement generator. Documentation-only pushes no longer regenerate the PCB.
- The workflow fetches the parent commit for reliable path filtering and rebases on the current remote branch before pushing a generated board, avoiding blind non-fast-forward updates.
- Verified workflow run `49011305435` completed successfully and correctly skipped board regeneration for a workflow-only change. The committed board remained unchanged.

## Latest KiCad validation — 2026-12-12 (workflow run 639)

- Branch HEAD at validation: `2f310e1b3d5ea50560e872fb99d0b212e536b29a`.
- GitHub Actions workflow `KiCad Export & ERC`: **PASS**. The schematic export/ERC job completed successfully.
- Root hierarchical schematic ERC: **0 errors, 0 warnings**. Legacy hardware sheet ERC: **0 errors, 0 warnings**.
- Native KiCad DRC on the placement-only board: **1 violation** — missing Edge.Cuts outline. The previous 17 F.SilkS reference-text overlaps are no longer reported after reference designators were moved to F.Fab.
- DRC also reports **108 unconnected pads**. This is expected for this explicitly placement-only prototype because it has no tracks or copper zones; it is not a DRC pass and must not be hidden or waived as a fabrication result.
- Placement generator report remains: 108 schematic components, 75 candidate footprints placed, 33 physically unverified components held, 0 missing library footprints, 0 netlist pin/pad mismatches, 0 custom PC817 geometry errors, 0 cross-footprint copper-pad overlaps, minimum placed pad gap 1.050 mm.
- Artifact `kicad-reports` from run 639 contains the native DRC report, placement report, footprint readiness audit, schematic ERC reports, netlists and exports.

**Interpretation:** the text-overlap issue is resolved in the review artifact. The next physical PCB milestone is not merely suppressing DRC findings: obtain the exact 33 held part geometries and pin maps, then produce a dimensioned outline, complete copper/track connectivity and run full DRC. The 108 unconnected pads remain a hard indicator that the current board is not routed and is not suitable for fabrication.

## Latest KiCad validation — 2026-12-12 (workflow run 642)

- Validated branch HEAD: `5dcfd43956ab4a77db913d03dd7cbf0a0301cd84`.
- Workflow `KiCad Export & ERC`: **PASS**, all job steps completed successfully, including the placement-only DRC regression gate.
- Hierarchical controller ERC: **0 errors, 0 warnings**.
- Native KiCad placement-only DRC categories: exactly **1 `invalid_outline`** and **108 `unconnected_items`**; no other DRC categories were found. The outline and unconnected pads are expected because the artifact intentionally has no Edge.Cuts or copper routing. This is not fabrication DRC approval.
- Placement report: 108 netlist components; **75 placed, 33 held**, 0 missing footprint libraries, 0 pin/pad mismatches, 0 PC817 geometry errors, 0 cross-footprint copper-pad overlaps, minimum placed pad gap 1.050 mm.
- The 33 current holds are 24 connector interfaces, 3 MUX modules, 2 LM2596 modules, 3 fuse holders and 1 ESP32 DevKit. The 21 PC817C instances are already provisionally placed; exact stock MPN/sample fit remains to be confirmed.
- Artifact `kicad-reports` from run 642 contains the native board, placement report, footprint readiness audit, DRC report, ERC reports, netlists and exports.

**Interpretation:** CI now prevents regression in the known placement DRC categories and verifies that the DRC report exists. The 108 unconnected pads remain a deliberate hard hold until actual routing and copper zones are designed. Do not describe the placement-only DRC gate as a routed-board or fabrication DRC pass.

## Electrical design hold — pressure ADC transfer function

The candidate 12 kΩ / 10 kΩ divider has an ideal transfer ratio of 0.454545 (ADC pin voltage = 0.454545 × MUX output voltage), while the firmware audit records a reconstruction multiplier of 5.0/3.3 = 1.51515. The inverse divider gain is 2.2, so the firmware multiplier does not reconstruct the sensor-side voltage from this divider. For example, a 4.5 V MUX input produces approximately 2.045 V at the ADC pin; multiplying by 5/3.3 yields approximately 3.10 V, not 4.5 V. The exact firmware source symbol/path must be revalidated at the next firmware/hardware integration pass, but this arithmetic mismatch is already sufficient to block release of the divider/calibration interface.

No resistor values or firmware constants are changed here. The final design must choose and document one measured transfer function, then update the schematic/BOM, ADC reconstruction, calibration labels and telemetry contract together. A nominal divider ratio alone does not qualify the MUX protection, ADC acquisition settling, sensor-source impedance or fault behavior.


## Latest placement prototype update — 2026-12-13

The latest successful `KiCad Export & ERC` run (#657, run ID `49069575328`) generated the current placement-only PCB and pushed commit `e8c54a74c7e54dc988affe9352df1f9b4a4597c6` on this branch. The generator now assigns unique positions to all 16 station resistors `R_ST01`…`R_ST16`; the three provisional MF563 holders are positioned in a dedicated service column at (145,72), (145,90) and (145,108) mm. The holder's `FUSE 5x20` text is on F.Fab rather than F.SilkS. The updated placement audit reports 78 footprints, 30 explicit physical holds, no cross-footprint copper-pad overlaps and a 1.050 mm minimum pad gap. The placement-only DRC gate permits exactly the known incomplete-board conditions: one missing/invalid board outline and 110 unconnected items. No copper tracks/zones or fabrication outputs are released. The 30 held physical interfaces remain intentionally unplaced until exact delivered-part drawings and pinouts are available; do not substitute generic connector/module footprints or infer contact numbering.
