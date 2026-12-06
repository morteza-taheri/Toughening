"""Persistent user-data paths and non-destructive migration from older builds."""

import json
import os
import shutil
import sqlite3
import tempfile
from pathlib import Path


_DATA_ENV = "TOUGHENING_DATA_DIR"
_LEGACY_FILES = ("config.json", "admin.config.json", "admin_actions.log")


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


def _remap_legacy_database_setting(config_path: Path, database_path: Path) -> None:
    if not config_path.is_file():
        return
    try:
        with config_path.open("r", encoding="utf-8") as handle:
            config = json.load(handle)
    except (OSError, ValueError):
        return
    if not isinstance(config, dict):
        return
    configured_path = config.get("db_path")
    if not isinstance(configured_path, str):
        return
    if configured_path.replace("\\", "/").casefold() != "pc/toughening.db":
        return

    config["db_path"] = str(database_path)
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

    for filename in _LEGACY_FILES:
        _copy_file_if_missing(legacy / filename, destination / filename)

    legacy_database = legacy / "toughening.db"
    user_database = destination / "toughening.db"
    _copy_database_if_missing(legacy_database, user_database)
    _remap_legacy_database_setting(destination / "config.json", user_database)
    return destination
