# ESP32 Hardware Revision — Pressure MUX + PLC Status + Shared DS18B20

**Status:** firmware acquisition compiles in CI; electrical and bench verification remain open.
**Scope:** implementation reference for the DR-74/DR-75 architecture on the existing ESP32 DevKit V1. This document does not certify the PCB, resistor network, optocoupler CTR, or electrical safety.

## 1. Confirmed architecture

- Controller: ESP32 DevKit V1.
- Input supply: machine 24 V DC, converted to separate regulated rails.
- Dedicated regulated 3.3 V rail for ESP32 3V3; 5 V rail for pressure sensors and low-voltage MUX-side logic. Do not connect external 3.3 V and board 5 V/VIN simultaneously.
- Pressure sensors: 5 V, nominal 0.5–4.5 V output for 0–4 bar; expected operating region 0.7–2 bar; display target 0.1 bar.
- Two CD74HC4067 16:1 analog MUXes acquire 16 upper and 16 lower pressure outputs. Their S0–S3 address inputs are shared.
- A third CD74HC4067 16:1 MUX selects the 16 PLC station-active signals.
- Four PC817 optocouplers control the shared MUX address lines, each driven through the user-specified 300 Ω resistor. Firmware assumes an open-collector/pull-up interface and inverted logic; verify against the actual circuit.
- PLC 24 V status is isolated by one PC817 per station before it reaches the low-voltage status MUX domain. The third CD74HC4067 selects one of these 16 optocoupler transistor outputs.
- **Mandatory second isolation stage after U3:** the common output of the status MUX must pass through a separate buffer/driver stage and then the LED side of a separate output PC817. The output PC817's transistor side alone connects to the ESP32 digital input GPIO27, with a 3.3 V-side pull-up. There must be no direct conductive connection from U3 COM to GPIO27 and no 5 V path to the ESP32 pin.
- Do not drive the output-PC817 LED directly from U3 COM. CD74HC4067 is an analog switch; its absolute-maximum output-current rating is not a valid design-current target. The buffer must present a low-current load to U3 and supply the calculated PC817 LED current from the MUX-side rail.
- Current candidate: U3 COM (3.3 V pull-up HIGH / active LOW) → one SN74HCT14 Schmitt inverter powered from +5V_SYS → 2.2 kΩ base resistor → MMBT3904 NPN low-side driver → 560 Ω series resistor and output-PC817 LED. Add 100 kΩ base-emitter default-OFF resistor and 100 nF local HCT14 bypass. The HCT14 restores a full 5 V logic output and inverts the active-low U3 signal; the NPN provides LED current without loading U3. The previous PNP high-side proposal is withdrawn because a 3.3 V U3 HIGH cannot reliably turn off a PNP whose emitter is at +5 V.
- The output PC817 transistor is on the ESP32 side: collector to GPIO27, emitter to GND_LOGIC, and a separate 4.7 kΩ pull-up from GPIO27 to +3V3_LOGIC. The U3 COM pull-up remains on the MUX-side net; it is not the GPIO pull-up. This yields LOW at GPIO27 when the output optocoupler LED is on. Confirm this truth table in firmware and test startup, disconnected cable, unpowered PLC and unpowered MUX cases.
- **Isolation-domain caveat:** an optocoupler transfers the signal optically, but it does not provide galvanic isolation if its LED-side return (for example GND_SENSOR) is bonded to ESP32-side GND_LOGIC through R_GND_SENSOR_BOND or another conductive path. If true galvanic isolation is required at this final stage, the two sides need separate, non-bonded supplies/returns and no other conductive bridge. Do not claim a galvanic isolation barrier until the complete ground topology proves it.
- Preserve the intended active-low firmware semantics (LOW = active, HIGH = inactive). The exact component grades, resistor tolerances, LED current, CTR margin, logic thresholds and startup/open-wire behavior remain schematic/bench release gates; do not treat the candidate topology as approved for fabrication.
- Two shared DS18B20 digital probes measure upper- and lower-nozzle group temperatures.

## 2. Firmware pin mapping

| Function | GPIO | Status |
|---|---:|---|
| MUX address S0–S3 | 16, 17, 18, 19 | Proposed implementation mapping |
| Upper pressure ADC1 | 34 | Proposed implementation mapping |
| Lower pressure ADC1 | 35 | Proposed implementation mapping |
| Selected PLC status | 27 | Proposed implementation mapping |
| Shared DS18B20 DATA | 25 | **Proposed only; user must confirm before wiring** |

LED GPIO allow-list excludes the assigned MUX, ADC/status and proposed OneWire pins to prevent runtime pin conflicts.

## 3. Pressure signal path

The nominal firmware model is 0–5.0 V at the MUX output mapped to 0–3.3 V at the ESP32 ADC input. Firmware reads ADC1 in millivolts, reconstructs sensor-side voltage using 5.0/3.3, then applies the existing per-pressure-channel calibration.

ADC1-only inputs avoid the ESP32 ADC2/Wi-Fi conflict. Calibration can compensate residual gain/offset error only while the ADC remains in range; it cannot recover clipped readings. The exact divider ratio is not assumed to be electrically verified.

The proposed protection path is MUX output → divider → 1 kΩ series resistor → ADC node, with Schottky clamps to GND and 3.3 V. Exact resistor values, diode part/orientation, clamp current, rail-injection behaviour, source impedance and settling time require schematic review and bench measurement.

## 4. Shared DS18B20 bus

- Both probes use one shared three-wire OneWire bus (VDD, GND, DATA); parasite power is not used.
- Firmware uses non-blocking 12-bit conversion scheduling. The up-to-750 ms conversion interval does not block the main loop or watchdog.
- The proposed DATA pin is GPIO25. Confirm the actual pin before connecting hardware.
- A 4.7 kΩ pull-up to 3.3 V is the initial wiring proposal; validate it for the actual cable length, bus capacitance and probe count.
- At boot, firmware prints discovered ROM addresses. Set the upper and lower 8-byte ROM constants in `firmware/src/sensor_acquisition.h`. Enumeration order is never used to assign roles.
- Until both ROMs are configured, temperature channels remain unconfigured/null. Disconnect, CRC/scratchpad error and out-of-range values remain null/invalid; firmware never substitutes 0 °C.
- DS18B20 readings are direct °C values. They bypass voltage calibration. Protocol field `raw_temperature_voltage` is null because there is no analog temperature voltage.

## 5. Station cable and connector — superseding user decision

The former 6P6C/RJ12 six-position station connector is **superseded** by the user's selected connector inventory:

| Connector | Qty | Assignment |
|---|---:|---|
| Right-angle PCB RJ11 6P4C female | 16 | One per station: upper pressure, lower pressure, +5V_SYS, GND_SENSOR |
| Right-angle PCB RJ11 6P4C female | 2 | Upper and lower DS18B20 probe ports: +3V3_LOGIC, GND_LOGIC, DS18B20_DATA, NC |
| Right-angle PCB RJ11 6P4C female | 2 | Spare I²C ports: +3V3_LOGIC, GND_LOGIC, SDA, SCL |
| Plastic RJ45 | 2 | PLC_ST01…08_ACTIVE and PLC_ST09…16_ACTIVE, eight active signals per connector |
| KF300-2Pin screw terminal | TBD | Shared isolated PLC_RETURN_0V field return |

Total RJ11 quantity: 20. The station pressure RJ11 carries only the two analog outputs and sensor 5 V / return. PLC active signals are separated onto the two RJ45 connectors; their common field return uses the KF300 terminal arrangement. Do not connect PLC_RETURN_0V to GND_SENSOR or GND_LOGIC.

For each DS18B20 RJ11 port, use +3V3_LOGIC, GND_LOGIC and the shared DS18B20_DATA bus; the fourth contact is NC. Pull OneWire DATA up to +3V3_LOGIC, never +5 V. For each spare I²C port, allocate +3V3_LOGIC, GND_LOGIC, SDA and SCL. Define pull-up aggregation before connecting multiple devices/cables.

The RJ45 connectors carry PLC signals up to the reported 28–30 V range; mark them **PLC 24 V — NOT ETHERNET** and verify connector/cable voltage ratings, insulation and contact ratings. Never connect these ports to Ethernet equipment. Exact KF300 quantity, all connector footprints, contact numbering, mating-face/PCB-side orientation and harness continuity remain open until the actual parts are received and inspected. This new physical connector arrangement does not change the isolated PC817 input topology or the separate PLC_RETURN_0V isolation domain.

## 6. Required bench checks

1. Verify the exact DevKit pinout and GPIO25 availability against the final wiring.
2. Verify PC817 transistor-side polarity and MUX address truth table.
3. Measure the actual divider ratio and ADC-node voltage at maximum sensor output.
4. Verify ADC absolute maximum, clamp current and 3.3 V rail injection behaviour during power-up/down and open-wire conditions.
5. Measure ADC noise/linearity with Wi-Fi active and inactive.
6. Determine MUX settling time empirically with the actual source impedance.
7. Validate 0.1 bar target across 0.7–2 bar against a calibrated pressure reference.
8. Discover both DS18B20 ROMs, assign upper/lower roles, then test disconnect and CRC-error handling.
9. Verify the 24 V PLC isolation path, resistor dissipation, optocoupler LED current/CTR and fail-safe logic.

**CI status:** production and development firmware builds are compile-verified. No physical ESP32, MUX, sensor, PLC interface or PCB bench test has been performed.


The current KiCad draft still has the old direct U3 COM-to-GPIO27 net and is not compliant with this architecture. The schematic and exported netlist must be updated to separate `STATUS_MUX_COM` from `STATION_STATUS_GPIO` before fabrication. See `hardware/design/STATUS_OUTPUT_INTERFACE.md`.

## 7. User-selected auxiliary GPIO and I²C header — 2026-12-15

The following auxiliary pin assignments are **selected by the user and reported as already implemented in the PCB design**. They are recorded as the hardware design baseline; firmware support and electrical validation are tracked separately.

| Interface | Signal | ESP32 GPIO | Direction / electrical notes |
|---|---|---:|---|
| Digital input 1 | DI1 | 32 | Input-capable GPIO; 3.3 V logic only |
| Digital input 2 | DI2 | 33 | Input-capable GPIO; 3.3 V logic only |
| Digital input 3 | DI3 | 36 | Input-only; no internal pull-up/pull-down; provide external bias as required by the input circuit |
| Digital output 1 | DO1 | 13 | 3.3 V logic output; external driver required for inductive or higher-current loads |
| Digital output 2 | DO2 | 14 | 3.3 V logic output; external driver required for inductive or higher-current loads |
| Digital output 3 | DO3 | 26 | 3.3 V logic output; external driver required for inductive or higher-current loads |
| I²C SDA | SDA | 21 | Bidirectional open-drain bus; 3.3 V pull-up domain |
| I²C SCL | SCL | 22 | Bidirectional open-drain bus; 3.3 V pull-up domain |

The four-pin I²C header order selected on the PCB is: **+3V3_LOGIC, GND_LOGIC, SCL (GPIO22), SDA (GPIO21)**. Confirm the physical pin-1 orientation against the PCB silkscreen before harness manufacture.

Electrical/interface constraints:
- DI1–DI3 are ESP32 logic inputs, not 24 V tolerant inputs. Any PLC/industrial signal must pass through a properly rated divider/protection or optocoupler interface before reaching the GPIO. GPIO36 requires an external pull-up or pull-down if the external source does not actively define both logic states.
- DO1–DO3 are logic-level outputs only. Do not connect relays, solenoids, valves or other loads directly; use suitably rated transistor/MOSFET/driver stages, flyback protection where applicable, and a defined reset/default state.
- I²C must remain in the 3.3 V logic domain. Pull-ups should connect to +3V3_LOGIC, not +5V_SYS. Account for pull-ups already fitted to attached modules and total bus capacitance, especially when using cable-connected peripherals.
- GPIO13, GPIO14 and GPIO26 were included in the existing configurable LED allow-list. They must be removed from that allow-list (or otherwise reserved against LED selection) before enabling DO1–DO3 in firmware, to prevent pin ownership conflicts.
- This pin allocation records the user's PCB choice; it does not claim that digital I/O firmware, connector protection, output drivers, I²C peripherals or bench tests have been completed.
