# ESP32 DevKit V1 — Final User-Selected Pin Assignment

| Field | Value |
|---|---|
| Controller | ESP32 DevKit V1, 30-pin |
| Assignment status | **Selected and implemented in the user's PCB design** |
| Firmware status | Pressure/MUX/DS18B20 pins are present in the acquisition firmware; DI/DO and I²C application support are not yet implemented |
| Validation status | Pin assignment is recorded from the user's completed design. This document does not claim independent PCB continuity, electrical bench, or field validation. |

## 1. Complete pin map

| Function | Signal / label | ESP32 GPIO | Direction at ESP32 | Notes |
|---|---|---:|---|---|
| Upper nozzle pressure ADC | PRESSURE_UPPER_ADC | 34 | Input only | ADC1 |
| Lower nozzle pressure ADC | PRESSURE_LOWER_ADC | 35 | Input only | ADC1 |
| Pressure/status MUX address bit 0 | MUX_A0 | 16 | Output | Shared address bus |
| Pressure/status MUX address bit 1 | MUX_A1 | 17 | Output | Shared address bus |
| Pressure/status MUX address bit 2 | MUX_A2 | 18 | Output | Shared address bus |
| Pressure/status MUX address bit 3 | MUX_A3 | 19 | Output | Shared address bus |
| Station-status MUX common output | MUX_STATUS | 27 | Input | Active-low logic |
| Shared DS18B20 OneWire bus | DS18B20_DATA | 25 | Bidirectional | Both temperature sensors share this bus |
| Digital input 1 | DI1 | 32 | Input | General-purpose digital input |
| Digital input 2 | DI2 | 33 | Input | General-purpose digital input |
| Digital input 3 | DI3 | 36 | Input only | No internal pull-up/pull-down; provide external bias as required |
| Digital output 1 | DO1 | 13 | Output | Reserved for external driver/interface |
| Digital output 2 | DO2 | 14 | Output | Reserved for external driver/interface |
| Digital output 3 | DO3 | 26 | Output | Reserved for external driver/interface |
| I²C data | SDA | 21 | Bidirectional | 3.3 V logic |
| I²C clock | SCL | 22 | Output | 3.3 V logic |
| Default onboard/status LED | LED | 2 | Output | Existing firmware default; GPIO2 is a boot-strapping pin |

## 2. I²C expansion header

The four-pin header order selected for the board is:

| Header signal | Connection |
|---|---|
| +3.3 V | +3V3_LOGIC |
| GND | GND_LOGIC |
| SCL | GPIO22 |
| SDA | GPIO21 |

The I²C bus is 3.3 V logic. Any attached module must not pull SDA or SCL up to 5 V. Provide suitable pull-ups to +3V3_LOGIC if the connected devices do not already provide them; check the total parallel pull-up resistance when multiple modules are connected.

## 3. Electrical and firmware integration notes

- GPIO34 and GPIO35 are input-only ADC1 pins and are suitable for analog acquisition while Wi-Fi is active. Their input voltage must remain within the ESP32 ADC pin limits; the MUX common outputs must be conditioned before reaching these pins.
- GPIO36 is input-only and has no internal pull-up or pull-down. Add an external bias resistor or a properly conditioned external digital-input stage as required by the actual interface.
- GPIO13, GPIO14 and GPIO26 are assigned to DO1–DO3. They must be removed from the firmware's configurable LED GPIO allow-list before digital-output support is enabled; otherwise the LED setting can claim a pin assigned to a digital output.
- The current firmware LED allow-list contains GPIO13, GPIO14 and GPIO26. This is a documented firmware follow-up; this pin-map documentation change does not alter firmware behavior.
- The three digital inputs and three digital outputs are board-level assignments only. They are not represented as implemented application I/O until firmware drivers, configuration, safe startup states and tests are added.
- Do not drive relays, solenoids or other inductive/industrial loads directly from ESP32 GPIOs. Use appropriately rated transistor/MOSFET or isolated driver stages and protection.
- Industrial field inputs must be conditioned/protected for their actual voltage and polarity; do not apply 24 V directly to ESP32 GPIOs.
- GPIO2 is a strapping pin. The LED circuit must not force an incompatible level during reset/boot.
- The DS18B20 bus uses a 4.7 kΩ pull-up to 3.3 V and normal three-wire sensor power, subject to confirmation against the final assembled circuit.
- MUX address drive and MUX common-output conditioning must follow the approved electrical schematic. Never connect a 5 V MUX output directly to an ESP32 GPIO.

## 4. Scope and change control

This document records the pin assignment selected and implemented by the user in the PCB design. It does not approve changes to the wider MUX, power, isolation, protection, connector, or analog-front-end design. Any future pin reassignment must update this document, the schematic/PCB labels, firmware pin constants, LED allow-list, and verification records together.
