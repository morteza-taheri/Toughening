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
- New channels 33 and 34 are left unconfigured and must receive their own calibration points.
- Pressure calibration migration uses old IDs `P1,T1,P2,T2` per station and new pressure IDs 1–32 in station-major upper/lower order.

## Protocol

The firmware advertises protocol **1.2.0** and a 34-channel `hello`. Its current live-state shape contains pressure-only nozzle objects and a top-level `shared_temperatures` object with `upper` and `lower` readings.

## Important implementation limitation

**ADC/MUX acquisition and real sensor sampling are not implemented in this change.** The revised API, dashboard and WebSocket data structures currently use unconfigured placeholder readings. The physical acquisition loop, channel scanner, real conversion pipeline and hardware verification remain future work. Do not interpret the new JSON shape as proof that the hardware is already sampling the 34 inputs.

## Build

Compile only:

```bat
pio run -e esp32dev
```

No upload or flash operation is performed by this guide. Flashing and hardware tests require their own authorization and verification.

## Security and environment

- Wi-Fi and admin credentials must remain out of source control.
- Development password-display builds must never be deployed.
- PlatformIO Core and platform resolution should be checked on the build machine before relying on reproducibility.
- Do not change Windows networking, firewall or scheduled tasks through automated code changes.
