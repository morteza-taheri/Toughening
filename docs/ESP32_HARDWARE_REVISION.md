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
- PLC 24 V status is isolated before it reaches the low-voltage MUX/ESP32 domain. Firmware uses pull-up / active-low semantics: LOW = active, HIGH = inactive.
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

## 5. Station cable and connector

Each station uses five populated conductors on a six-position connector (6P6C / RJ12-style):

| Contact | Signal | Notes |
|---|---|---|
| 1 | +5 V | Pressure sensor supply; verify aggregate current and contact rating |
| 2 | GND | Common analog/sensor return |
| 3 | Upper pressure analog | 0.5–4.5 V nominal |
| 4 | Lower pressure analog | 0.5–4.5 V nominal |
| 5 | PLC station-active | 24 V field signal; isolate before low-voltage logic/MUX |
| 6 | Spare / NC | Leave unconnected at both ends |

Freeze contact orientation and connector/cable part numbers against the selected connector datasheet before PCB routing. Five conductors are populated; the sixth position is intentionally spare.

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
