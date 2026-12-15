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
- [Final ESP32 pin assignment](hardware/design/ESP32_PIN_ASSIGNMENT.md) — user-selected PCB pin map including pressure, MUX, DS18B20, DI/DO and I²C
- [Project Specification](docs/PROJECT_SPECIFICATION.md) — v0.9.0, DR-51 topology
- [Protocol Contract](docs/PROTOCOL_CONTRACT.md) — v1.2.0
- [Quick start](docs/START-HERE.md)
- [PC application guide](pc/README.md)
- [Firmware guide](firmware/README.md)
- [AI standing rules](.clinerules/00-toughening-machine.md)

## Implementation status

- The PC operator console, server, simulator, history API, and demo feed are in `pc/`.
- The firmware source in this branch uses protocol v1.2.0: 34 active logical channels, shared upper/lower temperature objects, a revised calibration UI, and a legacy NVS migration path.
- Firmware sensor acquisition is implemented: it scans 32 pressure channels through the ADC/MUX and reads the two shared temperature channels using DS18B20 sensors. The user-selected board pin map is recorded in [ESP32_PIN_ASSIGNMENT.md](hardware/design/ESP32_PIN_ASSIGNMENT.md). The DI/DO and I²C pin reservations are documented but their application firmware features are not yet implemented; sensor ROM configuration and physical validation remain separate tasks.
- The firmware migration copies only the 32 legacy pressure calibrations into channels 1–32. Shared temperature channels 33 and 34 start unconfigured. This migration has not been verified against a deployed legacy NVS image.
- DR-51 defines no physical PCB, wiring, or electrical-value changes.

## Protocol compatibility

Protocol v1.2.0 uses 34 active channels and a top-level `shared_temperatures` object. The PC migration receiver can also read legacy v1.1.1 / 64-channel messages and historical cycle records that stored temperature statistics per nozzle. See the [protocol contract](docs/PROTOCOL_CONTRACT.md) for the complete message definitions.

## Windows PC application

The PC application is distributed as a self-contained Windows x64 ZIP package. It includes its own Python runtime and all required runtime libraries. The factory PC does not need Python installed.

1. Download Toughening-PC-Windows-x64.zip from the PC Windows portable package GitHub Actions artifact.
2. Extract the complete ZIP to a normal folder.
3. Double-click START-TOUGHENING.bat.
4. Open http://127.0.0.1:8000/.

The portable launcher keeps the SQLite database, admin credentials, settings, audit log, and default backups under `%LOCALAPPDATA%\\Toughening`, separate from the extracted program files. Replacing or re-extracting the program does not replace those files. If the old `pc` data files are beside the extracted application, the first start copies them into the user-data folder using a SQLite online backup; it also migrates relative backup folders, and leaves the old files in place. Absolute custom backup paths are retained. If the previous application is in a different folder, stop it and copy its `toughening.db`, `config.json`, `admin.config.json`, and `admin_actions.log` into the new application's `pc` folder before the first start. Copy any relative custom backup folder to the same relative location too. Keep a separate backup.
The portable launcher's `TOUGHENING_DATA_DIR` environment variable can override the default user-data location.

Do not copy a pc/venv directory between computers. Virtual environments contain absolute interpreter paths and are development tools, not portable application packages. See the PC application guide.

## Development

PC tests:

```bat
py -3.13 -m venv pc\\venv
pc\\venv\\Scripts\\python.exe -m pip install -r pc\\requirements.txt
pc\\venv\\Scripts\\python.exe -m pytest pc\\tests\\ -v
```

Firmware compile (compile only; do not upload or flash without a separate authorization):

```bat
pio run -e esp32dev
```

## Language

Documentation and identifiers: English. Operator-facing interfaces: Persian and English (RTL/LTR).
