Status: **logical hierarchical schematic is integrated and passes KiCad root ERC/netlist validation; physical component/connector verification, calculations and bench tests remain open.** Active branch: `hardware/complete-hierarchical-design`. The root contains POWER_MUX_ADDRESS, MUX, PRESSURE_INPUTS, TEMPERATURE, logical ESP32, both PLC input banks and four logical connector pages. Integrated KiCad CI run #358 exported all 12 pages and reported **0 ERC errors, 0 ERC warnings**; the root-netlist contract checked all 48 MUX inputs, pressure dividers, OneWire pull-up, ESP32 GPIOs, the single sensor-ground link and all abstract connector contacts. This is schematic-level validation only, not PCB DRC, physical pinout verification, bench validation or fabrication approval.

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
12. **Connector architecture (user-selected and recorded; physical pinout/footprints open):** replace the former 6P6C station harness with 16 right-angle RJ11 6P4C jacks carrying upper pressure, lower pressure, +5V_SYS and GND_SENSOR only. Use two further RJ11 6P4C jacks for the upper/lower DS18B20 probes (3V3, GND, OneWire, NC) and two spare RJ11 6P4C jacks for I²C (3V3, GND, SDA, SCL): 20 RJ11 jacks total. Use two RJ45 connectors for PLC_ST01…16 active signals (eight per connector), with PLC_RETURN_0V on a separate KF300-2Pin screw-terminal arrangement. Exact KF300 quantity remains TBD. The four connector pages now use abstract A–H logical contact identifiers only; verify physical contact numbering, footprints, cable ratings and voltage/current limits against delivered parts. Mark RJ45 ports **PLC 24 V — NOT ETHERNET**. Keep PLC_RETURN_0V isolated from GND_SENSOR and GND_LOGIC.
13. **24 V input protection:** complete `24V_INPUT_PROTECTION_REQUIREMENTS.md`. The current +24V_PROTECTED node is only post-F1; reverse-polarity and transient suppression are not implemented. Define the real supply range/surge environment, choose and calculate the reverse-polarity topology and TVS (or document why omitted), coordinate F1 with TVS/wiring/fault current, and verify downstream voltage limits before PCB release.
14. **Fuse ratings:** choose main and rail fuse ratings from measured load current, wire gauge, inrush, available fault current and module limits; do not assign nominal values by guess.
15. **PCB creepage/clearance:** determine based on actual installation environment, pollution degree, overvoltage category and required isolation rating. PC817 presence alone does not establish a certified isolation barrier.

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
- Select and verify analog input protection; the 32 BAT54S stock parts may form one rail-clamp pair per channel (pin 1=GND_SENSOR, pin 3=signal, pin 2=+5V_SYS), but current limiting and +5V rail back-feed are unresolved. See PRESSURE_INPUT_PROTECTION_ANALYSIS.md. RJ11 ports are sensor/I-O only; never connect a telephone line. Optional ADC filter capacitor remains unresolved.
- Verify LM2596 continuous/thermal margins, fuse ratings, input protection and external 3.3 V / USB back-feed behavior.
- Inspect delivered RJ11/RJ45/KF300 parts and probe harnesses; confirm physical contact numbers, mating-face orientation, footprints, solder tails and ratings. Do not treat A–H logical identifiers as physical pin numbers.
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
