> **Current ProtoFlow implementation addendum — 2026-12-16.** This addendum supersedes older proposed pin/polarity/ADC statements below where they conflict. The current PCB allocation is: GPIO27 station status (HIGH=active), GPIO25 shared DS18B20, GPIO34/35 pressure ADC, GPIO16–19 MUX address, DI1–DI3 GPIO32/33/36, DO1–DO3 GPIO13/14/26, I²C SDA/SCL GPIO21/22. GPIO36 has an external 10 kΩ pull-up. DO1–DO3 are IRLML6344 low-side relay drivers with 10 kΩ gate pull-downs and US1M flyback diodes. The I²C header order is +3V3, GND, SCL, SDA.
>
> The current pressure front end uses 12 kΩ / 10 kΩ dividers, 1 kΩ channel series resistance and nominal 70 Ω MUX RON. Firmware nominal reconstruction gain is 2.307. The current status output stage uses U4 and has active-HIGH semantics at GPIO27; the 5 V MUX-side DO_COM net must remain isolated from GPIO27 by the optocoupler transistor stage.
>
> Firmware constants now record the selected DI/DO/I²C GPIO assignments, but DI/DO runtime/API support and I²C peripheral integration remain incomplete. The station jack footprint mismatch (4P4C on PCB versus selected 6P4C) is a fabrication hold. The board is unrouted and not ready for fabrication. Regulator selection is intentionally unchanged.

---

# ESP32 Sheet Capture Specification

Status: **logical ESP32 signal block is captured in the hierarchy; physical 30-pin header mapping, board-revision and electrical-interface verification remain open**.

## Controller
- Controller module: ESP32 DevKit V1, 30-pin variant.
- Firmware target currently uses PlatformIO `board = esp32dev` with Arduino-ESP32.
- Capture the DevKit as a module/connector symbol only after the exact board vendor/revision, pin-1 orientation, header pitch and USB connector location are confirmed. Do not assume every 30-pin DevKit has identical header order or regulator circuitry.

## Proposed signal assignment from `firmware/src/sensor_acquisition.h`

| Function | GPIO | Electrical direction at ESP32 | Notes |
|---|---:|---|---|
| Upper pressure MUX common output | 34 | Analog input | ADC1 input-only pin; conditioned signal only |
| Lower pressure MUX common output | 35 | Analog input | ADC1 input-only pin; conditioned signal only |
| MUX address S0 | 16 | Digital output | Through address optocoupler stage |
| MUX address S1 | 17 | Digital output | Through address optocoupler stage |
| MUX address S2 | 18 | Digital output | Through address optocoupler stage |
| MUX address S3 | 19 | Digital output | Through address optocoupler stage |
| Station-status MUX common output | 27 | Digital input | External 4.7 kΩ pull-up to +3V3_LOGIC; active LOW |
| DS18B20 OneWire data | 25 | Bidirectional digital | Shared bus for two probes; external pull-up required |

All GPIO assignments above are copied from the current firmware proposal, not a validated PCB pinout. Check the actual ESP32 module variant for strapping pins, flash/PSRAM use, boot behavior and board header availability before freezing the schematic.

## Power and ground
- Power the ESP32 from the external regulated +3V3_LOGIC rail only after the exact DevKit's 3V3 input arrangement is confirmed.
- Never connect two regulator outputs together. Document the USB programming/service procedure to prevent USB 5 V or onboard regulator back-feed.
- ESP32 ground is GND_LOGIC.
- Provide local decoupling at the DevKit power entry and test points for 3V3 and GND_LOGIC. Exact capacitor values/placements follow the selected board and regulator datasheets.
- GPIO34/GPIO35 must receive only the conditioned MUX outputs. No 5 V signal may reach an ESP32 GPIO.

## Interface requirements
- Address interface: four optocoupler stages, one per address bit. Confirm output polarity and voltage at the MUX pins; firmware currently declares `TM_MUX_OPTO_INVERTED=true`. Address GPIOs must have defined reset states so no mux address input floats during boot.
- Pressure ADC: use ADC1 pins GPIO34/35 to avoid Wi-Fi/ADC2 contention. The preferred hardware candidate is a 12.0 kΩ / 10.0 kΩ divider (ratio 0.4545) on each MUX common output; this is not released until measured. The current firmware 5.0/3.3 reconstruction factor is incompatible with that candidate and must be updated after the actual divider/ADC transfer is characterized.
- Station status: GPIO27 is a digital input and the current firmware constant is `TM_STATION_STATUS_GPIO`; do not label it as an ADC input in the schematic.
- OneWire: GPIO25 connects to the shared upper/lower DS18B20 bus. Add the pull-up to +3V3_LOGIC at the bus root; select its value after cable length, topology and probe capacitance are known. Avoid star wiring and long unshielded stubs where possible.

## Required schematic labels and test points
- `ESP32_GPIO16` through `ESP32_GPIO19` for address controls.
- `PRESSURE_UPPER_ADC`, `PRESSURE_LOWER_ADC`.
- `STATION_STATUS_SIG`.
- `DS18B20_DATA`.
- Test points: +3V3_LOGIC, GND_LOGIC, both pressure ADC inputs, station-status signal and OneWire data.

## Validation gates
1. Verify the exact DevKit header pinout against the board in hand.
2. Confirm GPIO16/17 availability on the installed module variant.
3. Check boot/reset behavior and ensure mux address inputs remain deterministic before firmware initialization.
4. Verify GPIO34/35 ADC attenuation and calibrated transfer function with a precision source.
5. Verify GPIO27 active-LOW status logic across all 16 channels.
6. Verify OneWire pull-up, both ROM addresses, cable behavior and temperature conversion.
7. Test Wi-Fi transmit peaks while scanning all sensors; confirm no 3.3 V brownout or ADC instability.

No board footprint or PCB release is approved by this specification.


## Current KiCad capture

A logical-only symbol `U_ESP32` is now on the ESP32 child sheet. Its pin numbers 1–10 are schematic interface identifiers only; they are deliberately NOT the physical DevKit header numbers. The symbol has no footprint. It exposes GPIO16–19, GPIO25, GPIO27, GPIO34/35, +3V3_LOGIC and GND_LOGIC. This prevents the existing partial GPIO symbol from being mistaken for a complete physical module pinout.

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
