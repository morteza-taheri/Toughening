# ESP32 Hardware Revision — Pressure MUX + PLC Status + DS18B20

**Status:** user-approved architecture direction; pressure/status scan code implemented on the feature branch; electrical implementation and PCB pinout still require bench verification.
**Scope:** hardware/firmware alignment on the dedicated feature branch. This document supersedes the earlier ADS1115/PCF8574T hardware proposal for this revision only. It does not silently amend the v1.1.1 wire protocol or the PC application.

## 1. Confirmed target architecture

- Controller: existing ESP32 DevKit V1, 30-pin board.
- Input power: machine 24 V DC.
- Separate regulated rails: 5 V for pressure sensors / 5 V-side logic, and a dedicated 3.3 V supply for the ESP32 3V3 rail. Do not connect the external 3.3 V supply and the board's 5 V/VIN supply simultaneously. The 3.3 V rail must be within ESP32 limits during Wi-Fi current peaks.
- Pressure sensors: 5 V supply, linear 0.5–4.5 V output for 0–4 bar; expected operating pressure 0.7–2 bar; required display increment/accuracy target stated by the user is 0.1 bar.
- Pressure acquisition: two CD74HC4067 16-channel multiplexers, with their four address inputs shared. Each station contributes two independent analog signals: upper-nozzle pressure and lower-nozzle pressure. Total = 16 × 2 = 32 pressure channels.
- Station status: one CD74HC4067 16-channel multiplexer for the 16 PLC station-active signals.
- MUX address control: four independent PC817 optocouplers, one per shared address line, driven from ESP32 GPIOs through 300-ohm resistors as specified by the user. Firmware currently assumes the PC817 transistor side is open-collector/pulled-up, so energizing an optocoupler pulls its MUX address bit LOW.
- Station status input: 24 V PLC outputs, user-specified 4.7 kΩ series resistor and optocoupler LED input stage; selected status is transferred to an ESP32 digital input through a PC817 interface. Firmware polarity is fixed by the user as active-low with pull-up: LOW = active, HIGH = inactive.
- Temperature: two DS18B20 digital sensors, one for the upper-nozzle group and one for the lower-nozzle group. ADS1115 is removed; use ESP32 ADC1 inputs for pressure.
- The 5 V and 3.3 V domains, and the 24 V PLC domain, must be documented separately in the schematic. MUX/ESP32 pins must never be exposed directly to 24 V.

## 2. Acquisition model

The user approved the nominal ADC scaling assumption: the divider maps 0–5.0 V at each pressure-MUX output to 0–3.3 V at the ESP32 ADC input. Firmware reads ADC1 in millivolts and reconstructs the sensor-side voltage using the nominal factor 5.0/3.3 before applying the existing 0–5 V calibration points. Per-channel calibration can compensate residual gain/offset error within the non-saturated ADC range; it cannot recover clipped readings. No exact resistor values are assumed.

Current proposed ESP32 DevKit V1 pin map in `sensor_acquisition.h`: MUX address optocoupler controls GPIO16–19; upper/lower pressure ADC1 inputs GPIO34/GPIO35; final station-status optocoupler output GPIO27 with pull-up. These are implementation defaults, not a verified PCB pinout. Check the exact DevKit/module variant and optocoupler logic before wiring or flashing production hardware.


The two analog MUX devices share S0–S3 and therefore select the same channel index at the same time. On each scan slot the firmware must:
1. Drive the four isolated address lines.
2. Allow the MUX outputs and divider/ADC input nodes to settle.
3. Read both pressure outputs using two ADC1-capable ESP32 pins.
4. Read the selected station-status output.
5. Associate the values with the same station/channel index and timestamp.
6. Continue scanning without blocking Wi-Fi, WebSocket, HTTP, or watchdog tasks.

Use ADC1-capable pins only for pressure acquisition because ESP32 ADC2 is shared with Wi-Fi. The raw sensor-side voltage reported to the existing pressure-calibration pipeline must be reconstructed from the measured ADC voltage using the actual divider ratio; calibration must not silently change its voltage reference. The divider ratio is a hardware constant and must be validated against measured resistor values.

## 3. Analog input protection and validation

The proposed analog input path is: CD74HC4067 output → divider → 1 kΩ series resistor → ADC node, with Schottky clamps from the protected node to GND and the 3.3 V rail. Final ordering, resistor values, diode part, clamp current, and rail-injection behaviour must be checked against the actual schematic.

Required bench checks before enabling production acquisition:
- Verify the maximum mux output and divider output with sensor supply at its upper tolerance.
- Verify ADC node remains inside the ESP32 absolute maximum range during power-up, power-down, open-wire, and transient conditions.
- Verify clamp current is limited and the 3.3 V rail can safely sink any injected current; do not assume a regulator can sink current.
- Measure ADC linearity/noise with Wi-Fi active and inactive.
- Determine the post-address-change settling delay empirically, including worst-case source impedance.
- Validate 0.1 bar performance across 0.7–2 bar with a calibrated pressure reference.

Use analogReadMilliVolts() / the selected ESP32 ADC calibration facility where supported, and apply per-channel calibration only after reconstructing sensor-side voltage. Never use ADC2 for this acquisition.

## 4. Digital status isolation

The CD74HC4067 must only switch a low-voltage signal on its 5 V side. The 24 V PLC signal must first pass through its own current-limited optocoupler input stage; no 24 V signal may be connected to a CD74HC4067 pin. The selected optocoupler transistor-side signal may then be multiplexed, and the MUX output may pass through the final PC817 interface to the ESP32 input, subject to the final schematic.

The user's 4.7 kΩ value is retained as the stated design value, not independently certified here. Confirm the PLC output type (sourcing/sinking), minimum/maximum output voltage, optocoupler LED forward voltage/current, resistor dissipation, CTR at end-of-life, and logic-side pull-up before PCB release. Firmware polarity remains configurable and must match the actual optocoupler inversion.

## 5. DS18B20

Use a three-wire One-Wire bus (VDD, GND, DATA) rather than parasite power. The DATA pull-up value and bus topology must be selected for the actual cable length and number of probes. Firmware must identify the two probes by ROM address, not discovery order, so upper/lower temperature labels remain stable after replacement or bus enumeration changes. Sensor-disconnected and CRC/read errors must be represented as invalid data, not 0 °C.

## 6. Station cable and connector

The user confirmed that every station has two pressure sensors (upper and lower). Each station cable therefore carries **five electrical conductors** through a **six-position modular connector** (6P6C / RJ12-style); one contact is intentionally spare. Proposed pin assignment, viewed consistently from the mating face and to be frozen against the selected connector datasheet before PCB routing:

| Contact | Signal | Direction / domain | Notes |
|---|---|---|---|
| 1 | +5 V | Motherboard → station | Sensor supply; verify aggregate current and connector/contact rating |
| 2 | GND | Common return | Sensor supply and analog reference return |
| 3 | Upper pressure analog | Station → motherboard | 0.5–4.5 V nominal sensor output |
| 4 | Lower pressure analog | Station → motherboard | 0.5–4.5 V nominal sensor output |
| 5 | PLC station-active | PLC → motherboard | 24 V field signal; must enter the current-limited optocoupler stage before any low-voltage logic/MUX |
| 6 | Spare / NC | — | Leave unconnected at both ends; label clearly |

This is five conductors, not six. A six-position connector is selected to provide one spare contact and reduce the risk of confusing connector position with conductor count. Confirm cable conductor count, pin numbering orientation, connector current rating, strain relief, and 24 V miswire protection before PCB release. Keep analog signal return/reference routing deliberate; do not assume the 24 V PLC return and analog ground can be bonded arbitrarily.

## 7. Important unresolved hardware-to-firmware inputs

These items are deliberately not guessed. The pressure-channel count is resolved; the following electrical and software details remain prerequisites for a safe, complete implementation:
- Exact connector contact orientation and connector/cable part numbers.
- Exact DS18B20 One-Wire DATA pin and stable ROM addresses; temperature acquisition is not yet wired into the legacy PC schema.
- Verify the proposed GPIO16–19, GPIO34/35, GPIO27 mapping against the actual board/PCB and verify the PC817 address-line polarity on the bench.
- Exact PLC optocoupler topology and whether the 16 first-stage optocouplers are located on the motherboard or station interface.
- Exact divider resistor values, Schottky part number/orientation, pull-ups, and grounding/return topology. Firmware currently uses the nominal 5.0/3.3 reconstruction factor.
- DS18B20 cable length, probe power arrangement, and ROM addresses.
- Whether the two global temperatures should remain duplicated into each station's upper/lower nozzle view for backward compatibility, or become two explicit global fields in the protocol and PC GUI. Physical temperature sensor count is two; the current 64-channel calibration/data model is legacy and must not be mistaken for 64 physical sensors.

## 8. Firmware migration rules

- Preserve Wi-Fi AP, web server, authentication, NVS, settings, calibration validation, WebSocket reconnect, watchdog, and existing PC message envelope.
- Do not report placeholder zeros as real measurements.
- Keep sensor acquisition non-blocking and bounded; no long delay() waits in the main loop or network task.
- Keep the existing PC contract v1.1.1 unchanged until the temperature representation and channel-count decision are approved. A protocol/schema/UI migration must be coordinated across docs/PROTOCOL_CONTRACT.md, pc/server.py, pc/static/, simulator/demo feeds, and tests.
- The old ADS1115 + 4× analog MUX + PCF8574T design is superseded for this branch. Do not add those libraries or retain their hardware assumptions in new acquisition code.

## 9. Branch verification

A firmware build and hardware bench test are required. GitHub source edits alone do not establish electrical safety or ADC accuracy. No claim of a successful compile, flash, or physical test may be made until those tests are actually run.


## 10. Amendment after station wiring clarification

The user confirmed the corrected station wiring: two separate analog pressure outputs (upper and lower), +5 V, common GND, and one 24 V PLC active/inactive signal. This resolves the earlier 16-versus-32 pressure-channel ambiguity. The selected connector is six-position with five populated conductors and one reserved NC contact. This amendment does not authorize guessing GPIO numbers, divider ratios, optocoupler polarity, or protocol/UI migration.
