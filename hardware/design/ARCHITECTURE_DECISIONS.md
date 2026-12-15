

## 12. User-selected ESP32 auxiliary GPIO and I²C header — 2026-12-15

The user has selected the following ESP32 DevKit V1 pins and reports that the PCB design has been updated accordingly. These assignments are now the hardware pin-allocation baseline; they do not imply that firmware support or electrical validation is complete.

| Interface | Signal | GPIO | Direction |
|---|---|---:|---|
| Digital input 1 | DI1 | 32 | Input |
| Digital input 2 | DI2 | 33 | Input |
| Digital input 3 | DI3 | 36 | Input-only; external bias required as needed |
| Digital output 1 | DO1 | 13 | Output |
| Digital output 2 | DO2 | 14 | Output |
| Digital output 3 | DO3 | 26 | Output |
| I²C data | SDA | 21 | Bidirectional/open-drain |
| I²C clock | SCL | 22 | Bidirectional/open-drain |

The selected four-pin I²C header order is **+3V3_LOGIC, GND_LOGIC, SCL (GPIO22), SDA (GPIO21)**. This pin order is part of the user-selected PCB interface and must remain consistent across the schematic, silkscreen, connector/harness documentation and firmware configuration.

Constraints and follow-up:
- GPIO36 is input-only and has no internal pull-up/pull-down; provide external bias or a push-pull upstream signal with defined inactive state.
- DI pins are 3.3 V logic only. Any 24 V PLC/industrial signal needs a separately rated input-conditioning/isolation circuit.
- DO pins are logic outputs, not load drivers. Use rated transistor/MOSFET/relay-driver circuitry and define safe reset states; do not drive coils or field loads directly from ESP32 pins.
- I²C pull-ups must terminate at +3V3_LOGIC, never +5V_SYS. Validate aggregate pull-up resistance, bus capacitance and cable length for the intended peripherals.
- Existing firmware LED choices include GPIO13, GPIO14 and GPIO26. These pins must be removed from the LED allow-list or protected by an exclusive pin-ownership mechanism before DO1–DO3 are enabled in firmware.
- Firmware DI/DO/I²C support, schematic-to-PCB netlist correspondence, GPIO boot behavior and physical bench validation remain separate implementation/release gates.

