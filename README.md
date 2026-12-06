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

## Windows PC application

The PC application is distributed as a self-contained Windows x64 ZIP package.
It includes its own Python runtime and all required runtime libraries. The
factory PC does not need Python installed.

1. Download Toughening-PC-Windows-x64.zip from the PC Windows portable
   package GitHub Actions artifact.
2. Extract the complete ZIP to a normal folder.
3. Double-click START-TOUGHENING.bat.
4. Open http://127.0.0.1:8000/.

Do not copy a pc/venv directory between computers. Virtual environments
contain absolute interpreter paths and are development tools, not portable
application packages. See the PC application guide.

## Development

PC tests:

```bat
py -3.13 -m venv pc\venv
pc\venv\Scripts\python.exe -m pip install -r pc\requirements.txt
pc\venv\Scripts\python.exe -m pytest pc\tests\ -v
```

Firmware compile (compile only; do not upload or flash without a separate authorization):

```bat
pio run -e esp32dev
```

## Language

Documentation and identifiers: English. Operator-facing interfaces: Persian and English (RTL/LTR).
