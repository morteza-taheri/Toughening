# ESP32 firmware — TOUGHENING MACHINE

The firmware currently contains the ESP32 web interface, persisted settings/calibration structures, an AP/web server, PC WebSocket message scaffolding and the v1.2.0 shared-temperature payload model.

## Active measurement topology

| Logical channel | Measurement | Scope |
|---:|---|---|
| 1–32 | Pressure | Station-major; upper nozzle then lower nozzle for each station |
| 33 | Shared upper temperature | All upper nozzles |
| 34 | Shared lower temperature | All lower nozzles |

There are 34 active logical sensor channels. The DR-31 ADC/MUX design has 64 physical paths of capacity; 30 paths are not assigned by DR-51. This documentation does not define a new pin map, wiring plan, PCB layout or electrical rating.

## Calibration and migration

- Calibration settings are stored per active logical channel.
- When the previous 64-entry calibration blob is found in NVS, migration copies only the 32 old nozzle-pressure calibration entries into their new channel IDs.
- The 32 legacy per-nozzle temperature calibrations are not copied to the shared sensors.
- Pressure channels 1–32 use the existing 0–5 V pressure calibration.
- Channels 33 and 34 are digital DS18B20 readings in °C and bypass voltage calibration; the legacy voltage calibration slots for these channels are not applied.
- Pressure calibration migration uses old IDs `P1,T1,P2,T2` per station and new pressure IDs 1–32 in station-major upper/lower order.

## Protocol

The firmware advertises protocol **1.2.0** and a 34-channel `hello`. Live-state contains 32 calibrated pressure readings and two direct DS18B20 temperature readings in the top-level `shared_temperatures.upper/lower` objects. Since DS18B20 is digital, `raw_temperature_voltage` is sent as `null`; the actual reading is `converted_temperature` in °C.

## Acquisition implementation and hardware configuration

- Pressure acquisition scans 16 stations through the two pressure MUX paths and the active-low PLC status MUX. ADC1-only inputs are used so Wi-Fi does not conflict with ADC2.
- DS18B20 uses one shared three-wire OneWire bus for both sensors. Conversion is asynchronous (12-bit, up to 750 ms) so the main loop and watchdog are not blocked.
- The proposed DATA pin is GPIO25. Verify this against the actual wiring before connecting the sensors. Use a 4.7 kΩ pull-up from DATA to 3.3 V and power both sensors in normal three-wire mode (VDD, GND, DATA); do not use parasite power.
- At boot, the firmware prints every discovered 8-byte ROM address. Copy the correct upper and lower ROMs into the constants TM_DS18B20_UPPER_ROM and TM_DS18B20_LOWER_ROM in src/sensor_acquisition.h. The firmware deliberately does not assign roles by discovery order. Until both fixed ROMs are configured, temperature readings remain null/unconfigured.
- A disconnected sensor, failed scratchpad/CRC read or out-of-range reading is reported as null/out_of_range, never as 0 °C.
- The currently built firmware still reconstructs pressure using the legacy nominal 5.0/3.3 front-end ratio. The active hardware design branch is evaluating two 12.0 kΩ / 10.0 kΩ common-output dividers (ratio 0.4545); **these are not yet electrically released**. If adopted, firmware scaling/calibration must be updated to the measured ratio before flashing or connecting the ESP32. Do not treat the current firmware build as compatible with that candidate divider. ADC clipping cannot be corrected by calibration.

**CI verifies compilation only.** No physical ESP32, MUX, pressure sensor, PLC optocoupler or DS18B20 bench test has been performed. GPIO25 and the OneWire pull-up arrangement must be confirmed against the final wiring before deployment.

## Build

Build the firmware and the web filesystem separately:

```bat
pio run -e esp32dev
pio run -e esp32dev -t buildfs
```

The first command produces `firmware.bin`; the second produces `spiffs.bin` from `firmware/data`. **When the web UI changes, both images must be deployed**: upload the firmware image and upload the SPIFFS image (`pio run -e esp32dev -t uploadfs`). Updating only `firmware.bin` does not replace the web files already stored in SPIFFS.

No upload or flash operation is performed by CI or by this guide. Flashing and hardware tests require their own authorization and verification.

## Security and environment

- Wi-Fi and admin credentials must remain out of source control.
- Development password-display builds must never be deployed.
- The ESP32 platform is pinned to espressif32@6.12.0; DS18B20 support uses DallasTemperature and OneWire libraries.
- Do not change Windows networking, firewall or scheduled tasks through automated code changes.
