# Firmware — TOUGHENING MACHINE

**Current baseline:** Phase 2D-1 firmware (Wi-Fi AP, authenticated settings web UI, NVS, WebSocket PC client, watchdog and browser UI). The firmware's sensor acquisition layer is being aligned with the user-approved revised hardware architecture on branch `feature/esp32-hardware-firmware-alignment`.

## Revised hardware direction

See [ESP32 Hardware Revision](../docs/ESP32_HARDWARE_REVISION.md) for the current architecture and open electrical items.

- Two CD74HC4067 16-channel analog MUXes for pressure acquisition (32 inputs total: upper + lower pressure at each of 16 stations); four shared address lines.
- One CD74HC4067 16-channel MUX for station PLC status.
- Four PC817-isolated MUX address controls.
- Two DS18B20 One-Wire temperature sensors (upper and lower groups); physical sensor mapping is documented, but firmware/PC temperature mapping remains pending.
- ESP32 ADC1 for the two analog pressure paths; ADS1115 removed. ADC-node millivolts are reconstructed to the nominal 0–5 V sensor-side range (factor 5.0/3.3) before existing calibration.
- Dedicated 3.3 V rail for ESP32 and 5 V rail for sensors / low-voltage MUX domain.
- PLC 24 V inputs are isolated before any signal reaches the MUX logic domain.
- Each station uses a six-position modular connector with five populated conductors: +5 V, GND, upper pressure analog, lower pressure analog, and PLC 24 V active status; contact 6 is spare/NC.
- Firmware scan defaults: MUX address GPIO16–19, pressure ADC1 GPIO34/35, status input GPIO27; station status is active-low (LOW = active).

**Current implementation status:** pressure MUX scanning and active-low station-status acquisition are now implemented in `src/sensor_acquisition.cpp` and connected to browser/PC live-state output. Pressure calibration still needs valid per-channel points in Settings. DS18B20 acquisition and mapping to the legacy per-nozzle temperature fields remain pending. The proposed GPIO map and PC817 polarity must be checked against the actual schematic and bench hardware before production use.

## Compile

Production build (PlatformIO platform is pinned in `platformio.ini` for reproducibility):

    pio run -e esp32dev

The GitHub Actions workflow publishes the production `firmware.bin` and `firmware.elf` as the `toughening-esp32-production-firmware` artifact after both production and development compile checks pass.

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
