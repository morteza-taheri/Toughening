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
