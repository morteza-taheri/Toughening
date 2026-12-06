"""Persistent user-data paths and non-destructive migration from older builds."""

import json
import os
import shutil
import sqlite3
import tempfile
from pathlib import Path


_DATA_ENV = "TOUGHENING_DATA_DIR"


def _copy_file_if_missing(source: Path, destination: Path) -> bool:
    if not source.is_file() or destination.exists():
        return False
    fd, temporary = tempfile.mkstemp(
        prefix=f".{destination.name}.", suffix=".tmp", dir=str(destination.parent)
    )
    os.close(fd)
    try:
        shutil.copy2(source, temporary)
        os.replace(temporary, destination)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
    return True


def _copy_database_if_missing(source: Path, destination: Path) -> bool:
    if not source.is_file() or destination.exists():
        return False

    fd, temporary = tempfile.mkstemp(
        prefix=f".{destination.name}.", suffix=".tmp", dir=str(destination.parent)
    )
    os.close(fd)
    source_db = None
    destination_db = None
    try:
        source_db = sqlite3.connect(str(source), timeout=10)
        destination_db = sqlite3.connect(temporary, timeout=10)
        source_db.backup(destination_db)
        destination_db.close()
        destination_db = None
        source_db.close()
        source_db = None
        os.replace(temporary, destination)
    except Exception as exc:
        raise RuntimeError(
            f"Could not safely migrate database {source} to {destination}: {exc}"
        ) from exc
    finally:
        if destination_db is not None:
            destination_db.close()
        if source_db is not None:
            source_db.close()
        if os.path.exists(temporary):
            os.unlink(temporary)
    return True


def _migrate_legacy_config(
    config_path: Path,
    database_path: Path,
    backup_dir: Path,
    legacy_dir: Path,
) -> None:
    if not config_path.is_file():
        return
    try:
        with config_path.open("r", encoding="utf-8") as handle:
            config = json.load(handle)
    except (OSError, ValueError):
        return
    if not isinstance(config, dict):
        return
    changed = False
    configured_path = config.get("db_path")
    if (
        isinstance(configured_path, str)
        and configured_path.replace("\\", "/").casefold() == "pc/toughening.db"
    ):
        config["db_path"] = str(database_path)
        changed = True

    configured_backup_dir = config.get("backup_dir")
    if isinstance(configured_backup_dir, str) and configured_backup_dir:
        relative_backup_dir = Path(configured_backup_dir).expanduser()
        if not relative_backup_dir.is_absolute():
            resolved_backup_dir = (legacy_dir.parent / relative_backup_dir).resolve()
            legacy_root = legacy_dir.parent.resolve()
            try:
                resolved_backup_dir.relative_to(legacy_root)
                is_local_legacy_backup = True
            except ValueError:
                is_local_legacy_backup = False

            if is_local_legacy_backup:
                if resolved_backup_dir.is_dir():
                    for backup in resolved_backup_dir.glob("backup_*.sqlite"):
                        _copy_file_if_missing(backup, backup_dir / backup.name)
                config["backup_dir"] = str(backup_dir)
            else:
                config["backup_dir"] = str(resolved_backup_dir)
            changed = True

    if not changed:
        return

    fd, temporary = tempfile.mkstemp(
        prefix=".config.", suffix=".tmp", dir=str(config_path.parent)
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(config, handle, indent=2, ensure_ascii=False)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, config_path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def initialize_user_data(
    data_dir: str | os.PathLike | None = None,
    legacy_dir: str | os.PathLike | None = None,
) -> Path | None:
    """Create the user-data directory and copy legacy files without deleting them."""
    data_value = data_dir or os.environ.get(_DATA_ENV)
    if not data_value:
        return None

    destination = Path(data_value).expanduser()
    legacy = Path(legacy_dir) if legacy_dir else Path(__file__).resolve().parent
    destination.mkdir(parents=True, exist_ok=True)
    (destination / "backups").mkdir(parents=True, exist_ok=True)

    _copy_file_if_missing(legacy / "config.json", destination / "config.json")
    for filename in ("admin.config.json", "admin_actions.log"):
        _copy_file_if_missing(legacy / filename, destination / filename)

    legacy_database = legacy / "toughening.db"
    user_database = destination / "toughening.db"
    _copy_database_if_missing(legacy_database, user_database)
    _migrate_legacy_config(
        destination / "config.json",
        user_database,
        destination / "backups",
        legacy,
    )
    return destination
