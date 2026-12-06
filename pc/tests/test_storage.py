import json

from pc import db, storage


def test_migrates_user_data_without_removing_legacy_files(tmp_path):
    legacy = tmp_path / "legacy" / "pc"
    legacy.mkdir(parents=True)
    data = tmp_path / "AppData" / "Toughening"

    legacy_db = legacy / "toughening.db"
    connection = db.open_db(str(legacy_db))
    db.init_db(connection)
    assert db.commit_record(
        connection,
        {
            "record_id": "legacy-record",
            "type": "cycle_summary",
            "payload": {"source": "legacy"},
        },
    ) == "inserted"
    db.close_db(connection)

    (legacy / "config.json").write_text(
        json.dumps({"db_path": "pc/toughening.db"}), encoding="utf-8"
    )
    (legacy / "admin.config.json").write_text(
        '{"username":"admin","username_hash":"legacy-hash","created":"now"}',
        encoding="utf-8",
    )
    (legacy / "admin_actions.log").write_text("legacy audit entry\n", encoding="utf-8")

    assert storage.initialize_user_data(data, legacy) == data

    migrated = db.open_db(str(data / "toughening.db"))
    row = migrated.execute(
        "SELECT record_id, payload_json FROM records WHERE record_id = ?",
        ("legacy-record",),
    ).fetchone()
    db.close_db(migrated)
    assert row is not None
    assert row[0] == "legacy-record"
    assert json.loads(row[1]) == {"source": "legacy"}
    assert legacy_db.exists()
    assert (legacy / "admin.config.json").exists()
    assert (legacy / "admin_actions.log").read_text(encoding="utf-8") == "legacy audit entry\n"
    assert json.loads((data / "config.json").read_text(encoding="utf-8"))["db_path"] == str(
        data / "toughening.db"
    )
    assert (data / "admin.config.json").exists()
    assert (data / "admin_actions.log").exists()
    assert (data / "backups").is_dir()


def test_existing_user_database_is_never_overwritten(tmp_path):
    legacy = tmp_path / "legacy"
    legacy.mkdir()
    data = tmp_path / "user-data"
    data.mkdir()
    legacy_db = db.open_db(str(legacy / "toughening.db"))
    db.init_db(legacy_db)
    db.commit_record(
        legacy_db,
        {"record_id": "legacy", "type": "event", "payload": {}},
    )
    db.close_db(legacy_db)

    current_db = db.open_db(str(data / "toughening.db"))
    db.init_db(current_db)
    db.commit_record(
        current_db,
        {"record_id": "current", "type": "event", "payload": {}},
    )
    db.close_db(current_db)

    storage.initialize_user_data(data, legacy)

    result = db.open_db(str(data / "toughening.db"))
    records = {row[0] for row in result.execute("SELECT record_id FROM records")}
    db.close_db(result)
    assert records == {"current"}
    assert (legacy / "toughening.db").exists()
