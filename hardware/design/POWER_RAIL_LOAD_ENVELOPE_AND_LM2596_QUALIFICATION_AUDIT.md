# Power-rail load envelope and regulator qualification — design review

Date: 2026-12-12  
Status: **measurement-gated; no regulator, fuse, current limit, capacitor or PCB copper value is released.**  
Scope: +24V input branches, two ECA LM2596 CV/CC modules, +5V_SYS, +3V3_LOGIC, ESP32 DevKit power interface and dynamic loads.

## 1. Evidence and known load envelope

The current architecture uses two non-isolated adjustable LM2596 CV/CC modules from a shared nominal 24 V input:
- U1 generates +5V_SYS for 32 pressure sensors, three 16:1 MUX modules and associated 5 V circuitry.
- U2 generates +3V3_LOGIC for the ESP32 DevKit, address optocoupler LED circuits, two DS18B20 probes and associated logic.

The selected ECA catalogue item 3011015038 is advertised as 5–35 V input and 3 A maximum output, with cooling required for the full-current claim. These are seller-level module claims, not a verified continuous thermal rating or transient withstand rating for the actual purchased PCB revision.

The upstream Siemens SITOP PSE202U redundancy module 6EP1961-3BA21 gives a preliminary calculated J1 planning envelope of approximately 23.5–28.3 V (output approximately Vin−0.5 V from a 24–28.8 V input). This is not a measured cabinet envelope or a surge specification.

## 2. +5V_SYS sensor load arithmetic

The user-supplied preliminary pressure sensor specification is 5 V nominal, allowed sensor-terminal range 4.75–5.25 V, 6–10 mA typical and 15 mA maximum per sensor.

For 32 sensors:
- Typical total: 192–320 mA.
- Preliminary maximum: 32 × 15 mA = 480 mA.
- Sensor-only power at 5.00 V: 2.40 W.
- Sensor-only power at 5.25 V: 2.52 W.

This excludes the three MUX modules, protection-network leakage, status logic/buffer, output optocoupler LED and any indicators. Thus 480 mA is a lower bound on the rail's specified sensor contribution, not a complete +5V_SYS rating and not an eFuse current-limit setting.

The station connector carries two sensors per station on a shared +5V_SYS and GND_SENSOR pair. The preliminary maximum per station is 30 mA. Harness voltage drop and local ground offset remain separate constraints: a regulator setpoint increase cannot be chosen until the sensor-terminal voltage is measured at the farthest/highest-resistance station under load.

## 3. +3V3_LOGIC load remains unquantified

The 3.3 V rail powers the ESP32 DevKit during Wi-Fi transmission and scanning, four address optocoupler LED branches, two DS18B20 probes, MUX/status pull-ups and the ESP32-side output optocoupler transistor load.

No measured ESP32 Wi-Fi peak current, exact DevKit regulator topology, address LED current or actual peripheral load is present in the evidence reviewed. Therefore:
- Do not size U2 or its branch fuse from a generic ESP32 current estimate.
- Capture peak current and minimum rail voltage at the DevKit 3V3 pin during repeated Wi-Fi transmit bursts and simultaneous sensor scanning.
- Measure average current separately for thermal and input-power calculations.
- Include the DevKit's onboard loads and USB-UART interface; do not count only the ESP32 module.
- Do not externally drive the DevKit 3V3 header until the exact board revision and USB back-feed path are verified.

## 4. Why the LM2596 IC headline rating is insufficient

The ECA assembly listing's 3 A headline does not establish that the exact module can continuously deliver the required current at the enclosure ambient and actual input voltage. Its fitted controller, inductor, catch diode, capacitors, PCB copper and thermal path remain unidentified.

For each module, record front/back photographs and exact markings for:
- PCB revision and terminal pinout;
- controller IC manufacturer/part marking;
- inductor marking and saturation/current rating;
- catch diode part number and current/thermal rating;
- input/output capacitor capacitance, voltage rating, temperature rating and ESR;
- trim potentiometer and CV/CC adjustment arrangement.

Do not infer these from visually similar modules or the generic LM2596 IC datasheet. The generic controller's rating cannot certify the complete assembly.

## 5. Input-voltage compatibility and thermal concern

At the derived planning high of approximately 28.3 V, the module listing's 35 V input ceiling leaves only about 6.7 V of nominal headroom. This arithmetic does not include input transients, cable inductance, switching overshoot, PSU switchover, component derating or measurement uncertainty.

The 24 V input audit correctly leaves reverse-polarity and transient protection unresolved. Adding a TVS without a coordinated clamp-voltage calculation could either conduct during legitimate high-line operation or fail to hold the actual module input below its weakest component limit.

At the other end, a buck converter's dissipation is load- and efficiency-dependent. For each branch measure input voltage/current and output voltage/current simultaneously. Calculate efficiency from measured power:
`η = (Vout × Iout) / (Vin × Iin)`.
Do not estimate thermal performance from the controller's headline rating.

## 6. Required electrical measurements

Use a current-limited bench supply and electronic load. Begin with converter modules disconnected from the ESP32 and sensors. Use properly rated differential measurement where needed; do not inadvertently bond isolated PLC or sensor domains through grounded oscilloscope probes.

For each LM2596 module:
1. Verify input polarity and terminal order with continuity and visual inspection.
2. Set output voltage unloaded and confirm CV mode; document CC control position and behavior.
3. Sweep input through the measured J1 low/nominal/high envelope.
4. Measure output min/max, ripple and startup overshoot with the actual output capacitance.
5. Apply controlled load steps from light load to the measured worst-case rail load; capture droop, recovery and oscillation.
6. Test the actual maximum continuous load at maximum intended enclosure ambient until thermal equilibrium; record IC, diode, inductor, capacitors and PCB temperatures.
7. Test current-limit and short-circuit response only with a reviewed current-limited fixture and safe energy limits.
8. Repeat after the input protection stage is defined; its voltage drop and thermal dissipation change the converter input/load conditions.

For +5V_SYS:
- Measure aggregate current with all 32 sensors connected and all three MUX modules powered.
- Measure every station connector's +5 V and local GND_SENSOR voltage under load, especially the farthest station.
- Capture rail ripple and transients during MUX address changes, sensor hot-plug and pressure-channel fault tests.
- Confirm every sensor terminal remains within its specified 4.75–5.25 V range.

For +3V3_LOGIC:
- Measure ESP32 DevKit average and peak current during Wi-Fi idle, association, transmit bursts and simultaneous scanning.
- Capture voltage at both U2 output and DevKit 3V3 pin.
- Observe brownout/reset behavior, startup, reset, shutdown and USB connected/disconnected cases.
- Verify external regulator and DevKit do not back-feed each other.

## 7. eFuse coordination

TPS25940L-Q1 remains a candidate after the 5 V buck, not on the 24 V input. Its 0.5 A minimum programmable current-limit boundary is significant because the sensor-only load can already reach 0.48 A before MUX and logic current are added.

Consequently, do not assume the selected eFuse can be set just above the 480 mA sensor contribution and still support the complete rail. First measure the full normal peak and inrush. Then determine whether:
- the eFuse's minimum current-limit setting and tolerance provide adequate separation from legitimate peaks;
- the 5 V module, wiring, connectors and PCB copper can safely supply the required current;
- the active shunt and pressure clamp injection do not cause nuisance trips or unsafe rail excursions;
- the eFuse thermal loss and latch-off reset behavior are acceptable.

If the complete legitimate load cannot be supported with margin while retaining protection of the weakest downstream element, change the power architecture rather than weakening protection by guesswork.

## 8. Fuse and wiring selection

No fuse rating is selected. Determine each fuse from the actual branch's steady current, startup/inrush waveform, wire ampacity, connector rating, available fault current, DC interrupt rating, time-current curve and ambient derating.

The two LM2596 input branches must be evaluated separately. A 5 V or 3.3 V output current cannot be copied directly as the 24 V input fuse current. Measure each converter's input power and efficiency at the actual operating point.

The existing 5×20 fuse holders are inventory/planning only. Their voltage/current ratings and fuse characteristics must be checked against the final DC system and fault current.

## 9. Required release gates

- Exact two LM2596 module revisions and fitted power components identified.
- J1 normal input range measured, including startup and redundancy switchover.
- Input transient envelope defined and front-end protection coordinated to the weakest module component.
- Full +5V_SYS current measured with all 32 sensors and all MUX/logic loads.
- Full +3V3_LOGIC average/peak current measured during ESP32 Wi-Fi operation.
- Both rails pass ripple, startup overshoot, load-step droop and brownout tests.
- Both converters pass continuous thermal testing at maximum intended ambient.
- Every pressure sensor terminal remains within 4.75–5.25 V under worst-case load and harness drop.
- ESP32 USB/external-3V3 back-feed and source-selection behavior resolved on the exact DevKit.
- eFuse current limit, OVP and active-shunt settings calculated from measured load and fault envelopes.
- Fuse, connector, wire and PCB copper ratings verified with derating.
- PLC_RETURN_0V isolation and the intentional GND_SENSOR/GND_LOGIC bond remain verified after final wiring.

## 10. Disposition

**HOLD — power architecture is not ready for PCB fabrication or BOM release.** The sensor-only 5 V load is already 480 mA maximum (2.40 W at nominal 5 V), while all other 5 V loads and the ESP32 3.3 V peak remain unmeasured. The ECA module's 3 A advertisement is not a verified continuous rating. The 23.5–28.3 V planning input range is not a transient qualification.

No regulator, fuse, eFuse setting, shunt value, capacitor, connector rating, copper width or external DevKit power connection is approved by this review.
