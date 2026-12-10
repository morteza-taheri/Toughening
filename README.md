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

- [Hardware design workspace](hardware/README.md) — electrical baseline, BOM, KiCad design status and verification plan

- [Project Specification](docs/PROJECT_SPECIFICATION.md) — v0.9.0, DR-51 topology
- [Protocol Contract](docs/PROTOCOL_CONTRACT.md) — v1.2.0
- [Quick start](docs/START-HERE.md)
- [PC application guide](pc/README.md)
- [Firmware guide](firmware/README.md)
- [AI standing rules](.clinerules/00-toughening-machine.md)

## Implementation status

- The PC operator console, server, simulator, history API and demo feed are in `pc/`.
- The firmware source in this branch is updated for protocol v1.2.0: it uses 34 active logical channels, shared upper/lower temperature objects, a revised calibration UI, and a legacy NVS migration path.
- The current firmware source does **not** yet implement ADC/MUX scanning or real sensor acquisition. The new live readings remain placeholders until that work is implemented and verified.
- The firmware migration code copies only the 32 legacy pressure calibrations into channels 1–32. It deliberately does not copy the 32 old per-nozzle temperature calibrations; shared temperature channels 33 and 34 start unconfigured and need separate calibration. This migration path has not been verified against an actual deployed legacy NVS image.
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
