# Firmware — TOUGHENING MACHINE

**Current baseline:** Phase 2D-1 firmware (Wi-Fi AP, authenticated settings web UI, NVS, WebSocket PC client, watchdog and browser UI). The firmware's sensor acquisition layer is being aligned with the user-approved revised hardware architecture on branch `feature/esp32-hardware-firmware-alignment`.

## Revised hardware direction

See [ESP32 Hardware Revision](../docs/ESP32_HARDWARE_REVISION.md) for the current architecture and open electrical items.

- Two CD74HC4067 16-channel analog MUXes for pressure acquisition (32 inputs total: upper + lower pressure at each of 16 stations); four shared address lines.
- One CD74HC4067 16-channel MUX for station PLC status.
- Four PC817-isolated MUX address controls.
- Two DS18B20 One-Wire temperature sensors (upper and lower groups).
- ESP32 ADC1 for the two analog pressure paths; ADS1115 removed.
- Dedicated 3.3 V rail for ESP32 and 5 V rail for sensors / low-voltage MUX domain.
- PLC 24 V inputs are isolated before any signal reaches the MUX logic domain.
- Each station uses a six-position modular connector with five populated conductors: +5 V, GND, upper pressure analog, lower pressure analog, and PLC 24 V active status; contact 6 is spare/NC.

**Important:** the current `src/main.cpp` still contains placeholder live sensor values. Do not treat the current firmware as measuring real pressure or temperature until the acquisition implementation is completed and bench-verified. The 32-pressure-channel vs 16-cable-analog-wire discrepancy and exact GPIO/electrical mapping must be resolved before PCB release.

## Compile

Production build:

    pio run -e esp32dev

Development-only password build:

    pio run -e esp32dev_devpw

Do not flash a development-password build onto a deployed machine. The web UI is stored in SPIFFS and is uploaded separately:

    pio run -e esp32dev -t uploadfs

## Files

| File | Purpose |
|---|---|
| `platformio.ini` | PlatformIO ESP32 DevKit V1 environments and dependencies. |
| `src/main.cpp` | Wi-Fi AP, authenticated web server, NVS settings, WebSocket PC client, watchdog and current live-state placeholder. |
| `data/` | Embedded settings/dashboard/calibration web UI. |

## Compatibility and safety

- Existing authentication, NVS settings, calibration validation, Wi-Fi and PC WebSocket behaviour must be preserved during hardware integration.
- Use ADC1 pins for analog measurements while Wi-Fi is active; do not use ADC2.
- Never connect 24 V PLC signals or a 5 V analog MUX output directly to an ESP32 GPIO/ADC pin.
- Reconstruct sensor-side voltage from the measured ADC voltage using the verified divider ratio before applying pressure calibration.
- Identify DS18B20 devices by ROM address, not bus enumeration order.
- A successful PlatformIO compile is not proof of electrical safety or measurement accuracy. Bench validation is mandatory.
