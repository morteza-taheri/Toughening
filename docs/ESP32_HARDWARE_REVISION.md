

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
- GPIO13, GPIO14 and GPIO26 were included in the existing configurable LED allow-list. They must be removed from that allow-list (or otherwise reserved against LED selection) before enabling DO1–DO3 in firmware, to prevent pin ownership conflicts. GPIO23 is not assigned by this selected map.
- This pin allocation records the user's PCB choice; it does not claim that digital I/O firmware, connector protection, output drivers, I²C peripherals or bench tests have been completed.

