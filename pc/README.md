# PC side — TOUGHENING MACHINE

Phase 2C PC-side server for the Toughening Machine monitoring system. It
hosts the WebSocket endpoint, validates device messages, persists durable
records to SQLite, and serves the operator and local admin interfaces.

## Run on Windows without installing Python

Use the self-contained Windows package named Toughening-PC-Windows-x64.zip.
Extract the complete ZIP to a normal folder, then double-click:

    START-TOUGHENING.bat

The package contains its own official Python runtime and all pinned runtime
dependencies. No system Python installation, Python PATH entry, virtual
environment, pip, or internet connection is required at runtime.

Keep the launcher console window open while the application is in use.

- Operator interface: http://127.0.0.1:8000/
- Admin interface: http://127.0.0.1:8000/admin

Do not copy a venv directory between computers or Windows installations.
A Python virtual environment stores absolute paths to the interpreter used
when it was created and is not a portable application runtime. A venv
created by another application (for example, WorkBuddy's bundled Python)
will fail if that application's Python runtime is moved or removed.

## Development only

For source development, create a fresh environment using separately
installed Python 3.13:

    py -3.13 -m venv pc\venv
    pc\venv\Scripts\python.exe -m pip install -r pc\requirements.txt
    pc\venv\Scripts\python.exe -m pc.server

This development setup is separate from the self-contained Windows package.

## Run the simulator (development)

    pc\venv\Scripts\python.exe pc\simulator.py

## Run the tests (development)

    pc\venv\Scripts\python.exe -m pytest pc/tests/ -v

## Runtime dependencies

requirements-runtime.txt contains only pinned packages needed by the server.
requirements.txt additionally includes test tools and is used for development
and CI.

## Files

| File | Purpose |
|---|---|
| requirements.txt | Pinned development and test dependencies. |
| requirements-runtime.txt | Pinned runtime-only dependencies for the portable package. |
| START-TOUGHENING.bat | Portable Windows launcher. |
| server.py | FastAPI app and WebSocket server. |
| db.py | SQLite persistence and schema migration. |
| config.py | Configuration loader. |
| backup.py | Daily WAL-safe SQLite backup service. |
| reports.py | CSV and JSON export helpers. |
| simulator.py | ESP32-role WebSocket test client. |
| tests/ | PC-side automated tests. |
| static/ | Local operator and admin web interfaces. |

## Data, configuration, and upgrades

The portable launcher stores its SQLite database, settings, admin password
hash, audit log, and default backups under:

    %LOCALAPPDATA%\Toughening

This is separate from the extracted program folder, so extracting a program
update does not overwrite the data. Set `TOUGHENING_DATA_DIR` before starting
to use a different persistent data directory. `TOUGHENING_DB_PATH` and
`TOUGHENING_BACKUP_DIR` can also override the database and backup paths.

On first start, if the previous `pc` data files are beside the extracted
application, the program copies `toughening.db`, `config.json`,
`admin.config.json`, and `admin_actions.log` into the user-data directory.
The database is migrated through SQLite's online backup API (including WAL
committed data); relative backup folders configured in `config.json` are
copied into the new `backups` folder. Source files are never deleted or
overwritten, and absolute custom backup locations remain configured. If the
old application is elsewhere, stop its server first, make a separate backup,
then copy those four files into the new package's `pc` folder before launching
it. Also copy any relative custom backup folder to the same relative location.
The launcher will migrate the files and retain the originals.

The ZIP contains no local database, admin credentials, audit log, venv, or
tests. Keep independent backups before upgrades and do not delete the old
application or data until the new installation has been verified.

Admin configuration, settings, and audit logs are local runtime files and
must not be committed to source control.

## Implementation status and architecture

The PC side is the Phase 2C software server and operator console. The server
accepts device messages over WebSocket, validates the protocol envelope and
payload, commits durable records to SQLite before acknowledging them, and
serves the local operator and admin interfaces. Phase 2C is a software-only
continuation; hardware phases remain outside this PC application.

Recorded project gate: Phase 2C Stage 2C-3i is APPROVED as a software-only
continuation of Phase 2A. Hardware phases (3+) are NOT AUTHORIZED by that
approval.

The database intentionally keeps the minimal `records` and `schema_version`
tables. The proposed per-message-type schema is not approved or implemented.
`commit_record()` uses `record_id` uniqueness for idempotent replay, and the
server commits records before sending their ACK. The PC uses a single logical
writer and processes device messages sequentially.

Configuration precedence is environment variable, then `config.json`, then
defaults. `TOUGHENING_DB_PATH` overrides `db_path`; similarly,
`TOUGHENING_BACKUP_DIR` and `TOUGHENING_BACKUP_RETENTION` override their
configuration values. The server, exports, admin panel, and backup service use
the same active database path.

## Protocol compatibility and message handling

The current protocol is v1.2.0 and uses 34 active logical channels: pressure
channels 1–32 and shared upper/lower temperature channels 33 and 34. Current
`live_state` and `cycle_summary` messages place shared temperatures in
`shared_temperatures.upper` and `.lower`; station nozzle objects contain
pressure data only. The receiver remains able to read legacy v1.1.1
64-channel `hello` messages and historical cycle records with per-nozzle
temperature statistics. Legacy temperature values are presented through the
upper/lower display fallback and are not emitted in current v1.2.0 messages.

Server replies use the PC envelope from protocol v1.2.0 §3.1:
`protocol_version`, `type`, `pc_id`, monotonic per-process `pc_seq`,
`ts_sent_ms`, `ts_sent_valid`, and `payload`. ACK/NACK fields such as
`acked_record_id`, `committed`, `reason`, and `retryable` are inside
`payload`. Payload validation also enforces deprecated-alias rejection,
field types, `duration_basis`, the DR-03b invariant, and the relevant
`reset_command` / `live_state` enums.

`reset_command` currently validates and logs the request and returns an
accepted `reset_result` with inactive states; it does not operate physical
hardware. `reset_result` received from a device is logged without a reply.
The `config_set` / `config_result` exchange is not implemented.

## HTTP and WebSocket API

| Route | Purpose |
|---|---|
| `GET /health` | Server health check. |
| `GET /` | Operator console. |
| `WS /ws/device` | Device protocol messages and PC-envelope replies. |
| `WS /ws/gui` | Read-only live-state broadcast to connected browser clients. |
| `GET /api/stations/overview` | Station overview for the operator console. |
| `GET /api/stations/{id}/history` | Selected-station history. |
| `GET /api/events` and `GET /api/summary` | Event list and summary data. |
| `GET /api/export/csv` | CSV records; optional inclusive `since` / `until` UTC milliseconds. |
| `GET /api/export/json` | JSON records with parsed payloads; supports the same time bounds. |
| `GET /api/device/status` | Read-only ESP32 link status. |
| `/api/admin/*` | Local authenticated admin operations described below. |

The GUI WebSocket broadcasts device `live_state` updates; browser clients are
read-only and reconnect with client-side exponential backoff. Empty exports
return a header-only CSV or an empty JSON array. PDF and Excel exports are
deferred.

## PC application architecture

- `server.py` owns the FastAPI application, WebSocket endpoints, protocol
  validation/dispatch, and HTTP routes.
- `db.py` provides SQLite persistence, WAL mode, schema versioning, and
  idempotent durable-record commits.
- `config.py` loads environment, JSON-file, and default configuration.
- `backup.py` provides the daily WAL-safe backup scheduler.
- `reports.py` exports CSV and JSON from the records table.
- `history.py` provides the operator console's read APIs.
- `admin.py` implements local admin authentication and audit logging.
- `static/` contains the operator and admin web interfaces; browser assets are
  served locally, without a CDN or external web fonts.

The operator console includes Dashboard, Station, Events, Reports, and
Settings views. The dashboard shows 16 stations and selected-station history
(default window: 12 hours). Settings include display preferences such as
theme, language, calendar, units, and station names.

`simulator.py` plays the ESP32 role and sends protocol sample messages with
placeholder values; use `--loop` to stream `live_state`. `demo_feed.py`
generates realistic-looking synthetic data for console training. They serve
different purposes: use the simulator for protocol validation and the demo
feed for UI operation. Do not run both at once because the console expects
device data or demo data, not both.

## Admin panel

The admin panel is served at `http://127.0.0.1:8000/admin` and is restricted
to loopback clients (`127.0.0.1`, `::1`, and `localhost`). It uses HTTP Basic
Auth; non-loopback requests receive 403. The first-run password is set using
`TOUGHENING_ADMIN_DEFAULT_PASS`, or generated randomly if that variable is
unset. Only a PBKDF2-HMAC-SHA256 hash is stored (600,000 iterations, 16-byte
salt, 32-byte derived key) in the admin config. If generated, the one-time
random password is written to the local audit log; a supplied password is not
stored in plain text. In portable mode the config and audit log live in
`%LOCALAPPDATA%\Toughening`; in a development run they live in the configured
data directory.

| Route | Method | Behavior |
|---|---|---|
| `/admin` | GET | Authenticated admin page; no-store response. |
| `/api/admin/status` | GET | Database, backup, configuration, and log status. |
| `/api/admin/db` | GET | Active database details. |
| `/api/admin/db/check` | GET | Database integrity check. |
| `/api/admin/records` | GET | Browse persisted records. |
| `/api/admin/backups` | GET | List available backups. |
| `/api/admin/backups/{name}` | GET | Download a backup. |
| `/api/admin/backup` | POST | Trigger a backup. |
| `/api/admin/audit` | GET | Read the local audit log. |
| `/api/admin/device` | GET | Read device-link status. |
| `/api/admin/logout` | POST | Returns 401 to clear cached browser credentials. |

Admin actions are written to the local audit log with UTC timestamps and the
username. There is no password-change UI; update the local admin config using
the password-hash helper when necessary. From a developer environment, generate
a replacement hash with:

```bat
pc\venv\Scripts\python.exe -c "from pc.admin import make_password_hash, password_hash_to_base64; s,h = make_password_hash('newpass'); print(password_hash_to_base64(s,h))"
```

Update the `username_hash` value in the local admin config with the output.
HTTP Basic Auth has no TLS in this MVP, which is why the endpoint is
loopback-only.

Admin → Settings can change the database folder while preserving the database
filename. The live switch is protected by the record-commit lock and uses
SQLite's online backup API (including a consistent WAL snapshot); the source
is retained and a non-empty destination is not overwritten. If
`TOUGHENING_DB_PATH` is set, it remains authoritative and the database path
control is read-only. Schema v2 adds indexes for record-type/time and history
queries; the per-type schema remains unapproved.

The admin panel does not implement demo-data purge, record deletion, backup
restore, database-record retention controls, or multiple users. Backup-file
retention is configurable.

## Backup and reporting behavior

Daily backups use SQLite's online backup API for a WAL-safe snapshot and are
written atomically as `backup_YYYYMMDD_HHMMSS.sqlite`. The scheduler can catch
up on startup if no recent backup exists; retention defaults to 30 files and
orders them by filename. The backup hour is configurable (0–23, local time).
If the backup directory is missing or unwritable, a warning is logged and the
server continues without starting the scheduler. Backup restore is deferred.

CSV exports contain `record_id`, `record_type`, `pc_received_ms`, and
`payload_json`. JSON exports contain those fields plus a parsed `payload`
object. Report templates and PDF/Excel formats are not implemented.

## Known limitations and deferred decisions

- Firmware acquisition is implemented for the 32 pressure channels via the
  ADC/MUX and the two shared DS18B20 temperature channels. Final pin and
  sensor-ROM configuration, wiring checks, and physical bench validation
  remain outstanding; temperature readings remain unconfigured until the ROMs
  are set.
- The legacy NVS migration copies only pressure calibrations. Shared
  temperature channels start unconfigured, and migration has not been checked
  against a deployed legacy NVS image.
- SQLite is used as a single-writer store. If concurrent writers are added,
  use per-request connections or protect the shared connection with a lock.
- Physical reset behavior, configuration exchange, PDF/Excel reporting,
  backup restore, and database-record retention management are not
  implemented.
- Retry/timeout/backoff policy, NACK reason vocabulary, transport encryption,
  credential storage, config authentication, and journal-pressure threshold
  remain open design items.
