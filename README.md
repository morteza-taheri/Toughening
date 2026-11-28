# Toughening Machine

Monitoring and control software for a 16-station toughening machine.

## Current measurement topology

Each station has an upper and a lower nozzle. Each nozzle has its own pressure sensor. Temperature is measured by two shared line-wide sensors: one for all upper nozzles and one for all lower nozzles.

| Measurement | Count | Logical channels |
|---|---:|---:|
| Nozzle pressure | 32 | 1–32 |
| Shared upper temperature | 1 | 33 |
| Shared lower temperature | 1 | 34 |
| **Active total** | **34** | **1–34** |

The DR-31 ADC/MUX assembly has 64 physical input paths of capacity. Under DR-51, 34 are assigned to active logical measurements and 30 are unassigned. This does not change the physical PCB or electrical design.

## Documentation

- [Project Specification](docs/PROJECT_SPECIFICATION.md) — v0.9.0, DR-51 topology
- [Protocol Contract](docs/PROTOCOL_CONTRACT.md) — v1.2.0
- [Quick start](docs/START-HERE.md)
- [PC application guide](pc/README.md)
- [Firmware guide](firmware/README.md)
- [AI standing rules](.clinerules/00-toughening-machine.md)

## Implementation status

- The PC operator console, server, simulator, history API and demo feed are in `pc/`.
- The existing firmware source contains the device web UI, settings/calibration representation, NVS logic and ESP32↔PC message scaffolding. This branch does not alter firmware code.
- The current firmware source does **not** yet implement ADC/MUX sampling or physical sensor acquisition. The new live readings remain placeholders until that work is implemented and verified.
- Legacy NVS calibration migration to the new 34-channel map has not been changed or verified in this PC-side branch. Do not assume the old 64-channel temperature entries map automatically; channels 33 and 34 need a separately reviewed firmware migration and calibration.
- No physical PCB layout, wiring change or new electrical value is defined by DR-51.

## Compatibility

Protocol v1.2.0 uses 34 active channels and a top-level `shared_temperatures` object. The PC migration receiver can also read legacy v1.1.1 / 64-channel messages and historical cycle records that stored temperature statistics per nozzle.

## Development

PC tests:

```bat
pc\venv\Scripts\python.exe -m pytest pc\tests\ -v
```

Firmware compile (compile only; do not upload or flash without a separate authorization):

```bat
pio run -e esp32dev
```

## Language

Documentation and identifiers: English. Operator-facing interfaces: Persian and English (RTL/LTR).
