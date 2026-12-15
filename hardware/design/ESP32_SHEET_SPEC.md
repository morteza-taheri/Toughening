

## User-selected auxiliary GPIO and I²C allocation — 2026-12-15

The user has selected the following pins and reports that this allocation has been implemented in the PCB design. Treat this as the selected hardware pin map, while keeping firmware implementation and electrical qualification as separate completion gates.

| Function | GPIO | ESP32 direction | Schematic/net label | Notes |
|---|---:|---|---|---|
| Digital input 1 | 32 | Input | DI1 | 3.3 V logic only |
| Digital input 2 | 33 | Input | DI2 | 3.3 V logic only |
| Digital input 3 | 36 | Input-only | DI3 | No internal pull-up/down; external bias required when source is not actively driven |
| Digital output 1 | 13 | Output | DO1 | Logic output; external load driver required |
| Digital output 2 | 14 | Output | DO2 | Logic output; external load driver required |
| Digital output 3 | 26 | Output | DO3 | Logic output; external load driver required |
| I²C SDA | 21 | Bidirectional/open-drain | I2C_SDA | Pull up to +3V3_LOGIC |
| I²C SCL | 22 | Bidirectional/open-drain | I2C_SCL | Pull up to +3V3_LOGIC |

Four-pin I²C header pin order on the PCB: **+3V3_LOGIC, GND_LOGIC, SCL/GPIO22, SDA/GPIO21**. Preserve this order in connector documentation, schematic labels and harness drawings; verify the pin-1 orientation from the actual PCB before building the cable.

### Electrical and firmware requirements
- GPIO36 is input-only and has no internal pull-up or pull-down. Add an external resistor or ensure the upstream interface drives a valid logic level in every state.
- No auxiliary GPIO is 5 V or 24 V tolerant. Industrial inputs require a designed conditioning/isolation stage. Outputs must drive only suitable logic inputs or a properly rated transistor/MOSFET/relay-driver stage; never drive coils or field loads directly.
- I²C pull-ups belong to +3V3_LOGIC. Do not allow a breakout board to pull SDA/SCL up to 5 V. Check aggregate pull-up resistance and bus capacitance across all connected modules/cables.
- The existing firmware LED allow-list includes GPIO13, GPIO14 and GPIO26. Remove these three pins from LED choices or enforce exclusive pin ownership before implementing DO1–DO3. Otherwise runtime LED configuration can conflict with the selected digital outputs.
- The present firmware pin map does not by itself prove that DI1–DI3, DO1–DO3 or I²C peripheral functionality has been implemented. Add explicit initialization, safe startup states, configuration/API handling and tests before declaring firmware support complete.

