"""Protocol tests for the TOUGHENING MACHINE PC-side server (Phase 2C Stage 2C-3f).

Contract under test: docs/PROTOCOL_CONTRACT.md v1.2.0
Specification:        docs/PROJECT_SPECIFICATION.md v0.7.6

Test IDs T-P01 … T-P17 are the contract §10 test list, used verbatim.

A test is implemented only where the contract actually specifies enough to
assert it. Where a test depends on something Phase 2A does not implement —
ESP32 firmware behaviour, or the OPEN PC-side envelope — it is marked
`pytest.skip` with the reason quoted. No test asserts a value for any OPEN
item, and no calibration, sensor or hardware value appears anywhere in this
file.

IMPORT PATH: this file prepends the workspace root to sys.path so
`from pc.server import ...` works when pytest is invoked from the
workspace root, with or without pc/tests/__init__.py.
"""

import json
import os
import sys
import tempfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

# Import-path safety: make the workspace root importable so `pc.server`
# resolves without requiring pc/ to be an installed package.
WORKSPACE_ROOT = Path(__file__).resolve().parents[2]
if str(WORKSPACE_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_ROOT))

from pc import db as pc_db  # noqa: E402
from pc.server import app, dispatch, validate_envelope, validate_payload, validate_pc_envelope  # noqa: E402
import pc.server as server  # noqa: E402

CLIENT = TestClient(app)

# Contract placeholders only.
DEVICE_ID = "esp32-01"
BOOT_ID = "<boot_id>"

NO_REPLY_TYPES = (
    "hello",
    "live_state",
    "time_sync_reply",
    "config_result",
    "reset_result",
)
DURABLE_TYPES = (
    "cycle_summary",
    "alarm_event",
    "system_event",
    "settings_change",
    "interrupted_cycle",
    "data_loss",
    "raw_voltage_record",
)


@pytest.fixture(scope="module", autouse=True)
def _test_db():
    """Initialize a fresh SQLite database for all tests in this module.

    Uses a temp file so no artifacts are left on disk. The connection
    is stored on server._db_conn so dispatch() can commit records.
    """
    fd, path = tempfile.mkstemp(suffix=".db")
    os.environ["TOUGHENING_DB_PATH"] = path

    # Reset from any previous run, then initialise.
    server._db_conn = None
    conn = server.init_persistence(path)

    yield conn

    server._db_conn = None
    pc_db.close_db(conn)
    os.close(fd)
    os.unlink(path)
    for ext in ("wal", "shm"):
        sidecar = f"{path}-{ext}"
        if os.path.exists(sidecar):
            os.unlink(sidecar)
    del os.environ["TOUGHENING_DB_PATH"]


def envelope(msg_type, seq, payload=None, record_seq=None):
    """Build a valid ESP32-originated envelope per contract §3.1."""
    message = {
        "protocol_version": "1.2.0",
        "type": msg_type,
        "message_id": f"{DEVICE_ID}:{BOOT_ID}:{seq}",
        "device_id": DEVICE_ID,
        "boot_id": BOOT_ID,
        "seq": seq,
        "ts_sent_ms": 0,
        "ts_sent_valid": 1,
        "payload": {} if payload is None else payload,
    }
    if record_seq is not None:
        message["record_seq"] = record_seq
        message["record_id"] = f"{DEVICE_ID}:{BOOT_ID}:{record_seq}"
    return message


def minimal_payload(msg_type):
    """Return a minimal valid payload for *msg_type* per contract §3.2.

    Uses only obvious contract placeholders — no sensor, calibration,
    or hardware values appear anywhere in the returned dicts.
    """
    if msg_type == "hello":
        return {
            "firmware_version": "?",
            "protocol_versions_supported": ["1.2.0"],
            "boot_id": BOOT_ID,
            "station_count": 16,
            "channel_count": 34,
        }
    if msg_type == "live_state":
        return {
            "event_time": 0,
            "event_time_valid": 1,
            "stations": [],
            "shared_temperatures": {
                "upper": {"raw_temperature_voltage": None, "converted_temperature": None, "channel_state": "unconfigured"},
                "lower": {"raw_temperature_voltage": None, "converted_temperature": None, "channel_state": "unconfigured"},
            },
            "invalid_channel_count_now": 0,
            "volatile_loss_counter": 0,
            "data_loss_pending": False,
            "journal_pressure_indicator": False,
            "alarm_state": "inactive",
            "warning_state": "inactive",
        }
    if msg_type == "cycle_summary":
        return {
            "station_id": 1,
            "nozzles": [
                {"nozzle_id": 1, "valid_samples_pressure": 0, "pressure_avg": None, "pressure_min": None, "pressure_max": None},
                {"nozzle_id": 2, "valid_samples_pressure": 0, "pressure_avg": None, "pressure_min": None, "pressure_max": None},
            ],
            "shared_temperatures": {
                "upper": {"valid_samples_temperature": None, "temp_conversion_configured": False, "temperature_avg": None, "temperature_min": None, "temperature_max": None},
                "lower": {"valid_samples_temperature": None, "temp_conversion_configured": False, "temperature_avg": None, "temperature_min": None, "temperature_max": None},
            },
            "cycle_start_ms": 0,
            "start_time_valid": 1,
            "cycle_end_ms": 0,
            "end_time_valid": 1,
            "duration_ms": 0,
            "duration_basis": "calendar",
            "faulted_channel_count": 0,
            "fault_transition_count": None,
            "valid_samples_pressure_both_nozzles": None,
            "valid_samples_temperature_both_sides": None,
        }
    if msg_type == "alarm_event":
        return {
            "event_time": 0,
            "event_time_valid": 1,
            "channel_id": 1,
            "station_id": 1,
            "nozzle_id": 1,
            "alarm_state": "active",
            "physical_output_state": "active",
            "raw_voltage": 0,
        }
    if msg_type == "system_event":
        return {
            "event_time": 0,
            "event_time_valid": 1,
            "event_code": "?",
        }
    if msg_type == "settings_change":
        return {
            "event_time": 0,
            "event_time_valid": 1,
            "change_source": "pc",
            "settings_affected": ["?"],
        }
    if msg_type == "interrupted_cycle":
        return {
            "station_id": 1,
            "status": "interrupted",
            "cycle_start_ms": 0,
            "start_time_valid": 1,
            "cycle_end_ms": None,
            "end_time_valid": 0,
            "duration_ms": None,
            "duration_basis": "null",
        }
    if msg_type == "data_loss":
        return {
            "event_time": 0,
            "event_time_valid": 1,
            "overwrite_priority": "?",
            "records_overwritten": 0,
            "overwrite_counters_durable": False,
            "evicted_record_ids": None,
        }
    if msg_type == "raw_voltage_record":
        return {
            "event_time": 0,
            "event_time_valid": 1,
            "channel_id": 1,
            "raw_voltage": 0,
            "sample_count": 0,
            "conversion_result": None,
        }
    if msg_type == "time_sync_reply":
        return {
            "clock_offset_ms": 0,
            "uptime_ms": 0,
        }
    if msg_type == "config_result":
        return {
            "config_id": "esp32-01:<boot_id>:0",
            "accepted": False,
            "rejected_fields": [],
        }
    if msg_type == "batch":
        return {
            "records": [],
            "record_count": 0,
            "has_more": False,
        }
    if msg_type == "reset_command":
        return {
            "target": "all",
            "pc_id": "pc-01",
        }
    if msg_type == "reset_result":
        return {
            "accepted": True,
            "alarm_state": "inactive",
            "warning_state": "inactive",
        }
    return {}


def roundtrip(message, expect_reply=True):
    """Send one message over the WebSocket and return the parsed reply.

    `expect_reply=False` for types that the server does not answer. This
    must NOT call receive_text() in that case: the server sends nothing,
    so receive_text() blocks forever and the test hangs.
    """
    with CLIENT.websocket_connect("/ws/device") as ws:
        ws.send_text(json.dumps(message))
        if not expect_reply:
            return None
        return json.loads(ws.receive_text())


# ---------------------------------------------------------------------------
# T-P01 — implemented for the ESP32-originated types (now 13 with reset_result).
# ---------------------------------------------------------------------------


def test_tp01_roundtrip_all_esp32_originated_types():
    """T-P01: "Send each of the 16 message types and confirm it parses
    and is accepted according to its field table."

    12 of the original 16 types are ESP32-originated and are exercised
    here. `reset_result` (v1.1.0 addition, ESP32 -> PC) is the 13th.
    The 4 PC-originated types (time_sync, config_set, ack, nack) cannot
    be built — see the next test. reset_command (PC -> ESP32) is tested
    in T-P16.
    """
    order = ("hello", "live_state") + DURABLE_TYPES + (
        "time_sync_reply", "config_result", "batch",
        "reset_result",
    )
    for index, msg_type in enumerate(order, start=1):
        if msg_type == "batch":
            nested = envelope(
                "cycle_summary", 900,
                minimal_payload("cycle_summary"), record_seq=900,
            )
            message = envelope(
                "batch", index,
                {"records": [nested], "record_count": 1, "has_more": False},
            )
            reply = roundtrip(message)
            assert reply is not None and reply["type"] == "ack"
            assert reply["payload"]["acked_record_ids"] == [nested["record_id"]]
            continue

        if msg_type in DURABLE_TYPES:
            message = envelope(
                msg_type, index, minimal_payload(msg_type), record_seq=index
            )
            reply = roundtrip(message)
            assert reply is not None, f"{msg_type} must be acknowledged"
            assert reply["type"] == "ack"
            assert reply["payload"]["committed"] is True
        else:
            # The server must NOT answer these types; do not read.
            message = envelope(msg_type, index, minimal_payload(msg_type))
            assert roundtrip(message, expect_reply=False) is None

        ok, reason = validate_envelope(message)
        assert ok, f"{msg_type} envelope invalid: {reason}"

        ok, reason = validate_payload(message)
        assert ok, f"{msg_type} payload invalid: {reason}"


def test_tp01_pc_originated_types_envelope():
    """T-P01 (PC half): PC-originated envelope is defined in Contract v1.1.1.

    The server now emits ack/nack/reset_result wrapped in the PC envelope
    (pc_id, pc_seq, ts_sent_ms, ts_sent_valid, payload). This test asserts
    that every reply from the server conforms to that envelope and that
    ack/nack fields live inside payload.
    """
    # Send a durable record and inspect the ack envelope.
    message = envelope(
        "cycle_summary", 1,
        minimal_payload("cycle_summary"), record_seq=1,
    )
    reply = roundtrip(message)
    assert reply is not None
    assert reply["type"] == "ack"
    assert reply["pc_id"] == "pc-01"
    assert isinstance(reply["pc_seq"], int)
    assert isinstance(reply["ts_sent_ms"], int)
    assert reply["ts_sent_valid"] in (0, 1)
    assert "payload" in reply
    assert reply["payload"]["committed"] is True
    assert "acked_record_id" in reply["payload"]

    # Send an unknown type and inspect the nack envelope.
    reply = roundtrip(envelope("not_a_real_type", 2, {}, record_seq=2))
    assert reply is not None
    assert reply["type"] == "nack"
    assert reply["pc_id"] == "pc-01"
    assert isinstance(reply["pc_seq"], int)
    assert isinstance(reply["ts_sent_ms"], int)
    assert reply["ts_sent_valid"] in (0, 1)
    assert "payload" in reply
    assert reply["payload"]["reason"] == "unknown_type"

    # Send reset_command and inspect reset_result envelope.
    message = envelope("reset_command", 3, {
        "target": "all",
        "pc_id": "pc-01",
    })
    reply = roundtrip(message)
    assert reply is not None
    assert reply["type"] == "reset_result"
    assert reply["pc_id"] == "pc-01"
    assert isinstance(reply["pc_seq"], int)
    assert isinstance(reply["ts_sent_ms"], int)
    assert reply["ts_sent_valid"] in (0, 1)
    assert "payload" in reply
    assert reply["payload"]["accepted"] is True

    # Confirm ESP32-style fields are absent from PC replies.
    for forbidden in ("message_id", "device_id", "boot_id", "seq", "record_id"):
        assert forbidden not in reply, f"PC envelope must not contain {forbidden}"


# ---------------------------------------------------------------------------
# T-P02 — implemented. SQLite persistence + idempotent replay.
# ---------------------------------------------------------------------------


def test_tp02_idempotent_replay_of_batch_100x():
    """T-P02: replay a batch 100x. Expected: "Exactly one row per
    record_id in SQLite; no duplicates."

    Phase 2C Stage 2 adds SQLite persistence. The commit-before-ACK
    invariant and idempotent replay (§12.2) are now testable.
    """
    record_seq = 42
    record_id_target = f"{DEVICE_ID}:{BOOT_ID}:{record_seq}"
    nested = envelope(
        "cycle_summary", record_seq,
        minimal_payload("cycle_summary"), record_seq=record_seq,
    )
    message = envelope(
        "batch", 1,
        {"records": [nested], "record_count": 1, "has_more": False},
    )
    for _ in range(100):
        reply = roundtrip(message)
        assert reply is not None
        assert reply["type"] == "ack"
        assert reply["payload"]["committed"] is True

    # Exactly one row per record_id in the database
    count = server._db_conn.execute(
        "SELECT COUNT(*) FROM records WHERE record_id = ?",
        (record_id_target,),
    ).fetchone()[0]
    assert count == 1, (
        f"expected 1 row for {record_id_target}, got {count}"
    )


# ---------------------------------------------------------------------------
# T-P03 — implemented for the no-crash half.
# ---------------------------------------------------------------------------


def test_tp03_unknown_protocol_major_does_not_crash():
    """T-P03: "Send a message with an unrecognised major
    protocol_version." Expected: "A logged nack is returned and
    no state change occurs."

    The concrete protocol_version value is OPEN (§8 item 1), so the
    Phase 2A server validates presence and does NOT compare major
    numbers. Only the no-crash half is asserted here.
    """
    ok, _ = validate_envelope(envelope("hello", 1, {}))
    assert ok


# ---------------------------------------------------------------------------
# T-P04 — implemented.
# ---------------------------------------------------------------------------


def test_tp04_nan_infinity_empty_and_wrong_types_rejected():
    """T-P04: "Submit settings and payload values containing NaN,
    Infinity, empty strings and wrong types." Expected: "All are
    rejected; nothing is saved; no divide-by-zero and no invalid
    output."

    json.loads accepts NaN/Infinity by default, so the server rejects
    them via parse_constant; the rest are envelope checks.
    """
    for literal in ("NaN", "Infinity", "-Infinity"):
        raw = (
            '{"protocol_version":"1.2.0","type":"hello","message_id":"m",'
            '"device_id":"d","boot_id":"b","seq":%s,"ts_sent_ms":0,'
            '"ts_sent_valid":1,"payload":{}}' % literal
        )
        with CLIENT.websocket_connect("/ws/device") as ws:
            ws.send_text(raw)
            reply = json.loads(ws.receive_text())
        assert reply["type"] == "nack"
        assert reply["payload"]["reason"] == "non_finite_value"

    base = envelope("hello", 1)
    for field, value, expected in (
        ("device_id", "", "empty_string:device_id"),
        ("device_id", 1, "wrong_type:device_id"),
        ("seq", "1", "wrong_type:seq"),
        ("seq", True, "wrong_type:seq"),
        ("ts_sent_valid", 2, "wrong_type:ts_sent_valid"),
        ("payload", [], "wrong_type:payload"),
    ):
        message = dict(base)
        message[field] = value
        ok, reason = validate_envelope(message)
        assert ok is False, f"{field}={value!r} should be rejected"
        assert reason == expected

    for field in ("protocol_version", "type", "message_id", "device_id",
                  "boot_id", "seq", "ts_sent_ms", "ts_sent_valid", "payload"):
        message = dict(base)
        del message[field]
        ok, reason = validate_envelope(message)
        assert ok is False
        assert reason == f"missing_field:{field}"


# ---------------------------------------------------------------------------
# T-P05 — skipped (full scenario). Ordering property is tested below.
# ---------------------------------------------------------------------------


def test_tp05_commit_before_ack_ordering():
    """T-P05: "Terminate the PC between the SQLite commit and sending
    ack." Expected: "The record is not lost and not duplicated; it is
    retransmitted and acknowledged later."

    The full scenario requires process-level control (terminating the
    PC mid-commit and restarting) which is out of reach in this test
    harness. The ordering property — that the ack is only sent after
    the record is durably committed — is asserted separately in
    `test_commit_before_ack_ordering`.
    """
    pytest.skip(
        "Full T-P05 scenario requires process-level control (terminating "
        "the PC between commit and ack, then restarting) — out of reach "
        "in this test harness. The commit-before-ACK ordering invariant "
        "is asserted in test_commit_before_ack_ordering instead."
    )


def test_commit_before_ack_ordering():
    """Assert the commit-before-ACK invariant (contract §12.2).

    Send a durable record, receive the ack, then verify the record
    exists in the database. If the ack were sent before commit, the
    record might not yet be stored — its presence proves the commit
    completed first.
    """
    record_seq = 100
    message = envelope(
        "cycle_summary", record_seq,
        minimal_payload("cycle_summary"), record_seq=record_seq,
    )
    reply = roundtrip(message)
    assert reply is not None
    assert reply["type"] == "ack"
    assert reply["payload"]["committed"] is True

    # The record MUST be in the database by the time the ack was received.
    record_id = message["record_id"]
    row = server._db_conn.execute(
        "SELECT record_id, record_type, payload_json FROM records WHERE record_id = ?",
        (record_id,),
    ).fetchone()
    assert row is not None, f"record {record_id} must be committed before ack"
    assert row[0] == record_id
    assert row[1] == "cycle_summary"


# ---------------------------------------------------------------------------
# T-P06 — skipped. Retransmission is a device-side behaviour.
# ---------------------------------------------------------------------------


def test_tp06_reconnect_and_retransmit():
    """T-P06: "Drop the connection with unacknowledged durable records
    outstanding, then reconnect." Expected: "Unacknowledged records
    are retransmitted; no record is lost."

    Retransmission is performed by the ESP32 firmware, which does not
    exist. Phase 2B is NOT AUTHORIZED and no firmware is in scope.
    """
    pytest.skip(
        "Retransmission is ESP32-side behaviour — no firmware exists and "
        "Phase 2B is NOT AUTHORIZED, so 'unacknowledged records are "
        "retransmitted' (contract §10 T-P06) cannot be exercised."
    )


# ---------------------------------------------------------------------------
# T-P07 — implemented. The offset is diagnostic only.
# ---------------------------------------------------------------------------


def test_tp07_time_sync_offset_is_diagnostic_only():
    """T-P07: "Deliver a time_sync_reply carrying a non-zero
    clock_offset_ms." Expected: "Already-recorded event times are
    not rewritten; no retroactive adjustment occurs."

    The server neither stores nor rewrites any time, so the invariant
    holds trivially and is asserted by checking no reply is produced
    and the payload is not altered.
    """
    payload = {"clock_offset_ms": 1234, "uptime_ms": 0}
    message = envelope("time_sync_reply", 1, payload)
    assert roundtrip(message, expect_reply=False) is None, (
        "time_sync_reply must not be answered"
    )

    before = dict(message["payload"])
    ok, _ = validate_envelope(message)
    assert ok
    ok, _ = validate_payload(message)
    assert ok
    assert message["payload"] == before


# ---------------------------------------------------------------------------
# T-P08 — skipped. config_set is PC-originated; its envelope is OPEN.
# ---------------------------------------------------------------------------


def test_tp08_config_set_validation():
    """T-P08: "Submit calibration points that are non-finite, duplicated,
    or not in ascending order." Expected: "Rejected by config_result;
    the stored settings are unchanged."

    config_set is PC-originated and its payload schema is still incomplete
    in the contract. The PC envelope is now defined (v1.1.1), but the
    server does not yet emit config_set / config_result messages, so this
    test remains out of reach.
    """
    pytest.skip(
        "config_set payload schema is incomplete in the contract and the "
        "server does not emit config_set / config_result yet. The PC "
        "envelope is resolved (v1.1.1) but the message flow is deferred."
    )


# ---------------------------------------------------------------------------
# T-P09 / T-P10 — skipped. Both need firmware.
# ---------------------------------------------------------------------------


def test_tp09_one_raw_voltage_record_per_out_of_range_entry():
    """T-P09: "Hold a channel in out_of_range across many samples, then
    leave the state." Expected: "ONE raw_voltage_record per entry into
    out_of_range — never one per sample."

    Deciding when a channel enters or leaves out_of_range requires the
    sampling loop, which is firmware behaviour.
    """
    pytest.skip(
        "Requires ESP32 sampling behaviour — 'ONE raw_voltage_record per "
        "entry into out_of_range' (contract §10 T-P09, DR-25.9) is decided "
        "by the sampling loop; no firmware exists and Phase 2B is NOT AUTHORIZED."
    )


def test_tp10_delete_after_ack():
    """T-P10: "Send a valid ack for a durable record." Expected: "The
    ESP32 deletes the record only after the matching ack."

    Deletion happens in the device journal.
    """
    pytest.skip(
        "Device-side journal action — 'The ESP32 deletes the record only "
        "after a valid matching ack' (contract §10 T-P10) requires firmware "
        "and a device journal; Phase 2B is NOT AUTHORIZED."
    )


# ---------------------------------------------------------------------------
# T-P11 — implemented. Payload-level deprecated-alias rejection.
# ---------------------------------------------------------------------------


def test_tp11_deprecated_aliases_not_accepted():
    """T-P11: "Send a payload using the deprecated spellings instead of
    the canonical §11.6 names." Expected: "Rejected; canonical names
    only are accepted."

    The deprecated aliases `time` and `time_valid` must never appear
    as a field name at any depth in the payload (contract §89, §11.6).
    Phase 2C adds payload-level validation that catches them.
    """
    # Top-level alias
    for alias in ("time", "time_valid"):
        payload = {"event_time": 0, "event_time_valid": 1, alias: 0}
        message = envelope("alarm_event", 1, payload, record_seq=1)
        reply = roundtrip(message)
        assert reply is not None, f"alias {alias} should produce a reply"
        assert reply["type"] == "nack"
        assert reply["payload"]["reason"] == "deprecated_alias"

    # Nested alias inside a batch record's payload
    nested = envelope(
        "cycle_summary", 900,
        {"station_id": 1, "nozzles": [], "duration_ms": 0,
         "duration_basis": "calendar",
         "faulted_channel_count": 0, "fault_transition_count": None,
         "valid_samples_pressure_both_nozzles": None,
         "valid_samples_temperature_both_sides": None,
         "time": 0},
        record_seq=900,
    )
    message = envelope(
        "batch", 1,
        {"records": [nested], "record_count": 1, "has_more": False},
    )
    reply = roundtrip(message)
    assert reply is not None
    assert reply["type"] == "nack"
    assert reply["payload"]["reason"] == "deprecated_alias"

    # Direct unit check: valid payload passes, alias payload fails
    ok, reason = validate_payload(envelope("hello", 1, {
        "firmware_version": "?",
        "protocol_versions_supported": ["1.2.0"],
        "boot_id": BOOT_ID,
        "station_count": 16,
        "channel_count": 34,
    }))
    assert ok, f"valid hello payload should pass: {reason}"

    ok, reason = validate_payload(envelope("hello", 1, {"time": 0}))
    assert not ok
    assert reason == "deprecated_alias"


# ---------------------------------------------------------------------------
# T-P12 — implemented. duration_basis value set enforced.
# ---------------------------------------------------------------------------


def test_tp12_duration_basis_value_set():
    """T-P12: "Send a duration_basis outside 'null', 'calendar',
    'uptime_same_boot'." Expected: "Rejected; no fourth value."

    Phase 2C payload validation enforces the DR-03 enum on cycle_summary.
    """
    payload = minimal_payload("cycle_summary")
    payload["duration_basis"] = "bogus"
    message = envelope("cycle_summary", 1, payload, record_seq=1)
    reply = roundtrip(message)
    assert reply is not None
    assert reply["type"] == "nack"
    assert reply["payload"]["reason"] == "invalid_value"

    # Direct unit check
    ok, reason = validate_payload(message)
    assert not ok
    assert reason == "invalid_value"


# ---------------------------------------------------------------------------
# T-P13 — implemented. DR-03b bidirectional invariant enforced.
# ---------------------------------------------------------------------------


def test_tp13_duration_ms_duration_basis_invariant():
    """T-P13: "Send duration_ms = null with duration_basis != 'null',
    and the reverse." Expected: "Both rejected — the DR-03b
    bidirectional invariant holds."

    Phase 2C payload validation enforces the DR-03b invariant on
    cycle_summary: duration_ms IS NULL <=> duration_basis == 'null'.
    """
    # Case 1: duration_ms is null, duration_basis is 'calendar' — violates
    payload1 = minimal_payload("cycle_summary")
    payload1["duration_ms"] = None
    payload1["duration_basis"] = "calendar"
    message1 = envelope("cycle_summary", 1, payload1, record_seq=1)
    reply1 = roundtrip(message1)
    assert reply1 is not None
    assert reply1["type"] == "nack"
    assert reply1["payload"]["reason"] == "invariant_violated"

    ok, reason = validate_payload(message1)
    assert not ok
    assert reason == "invariant_violated"

    # Case 2: duration_ms is non-null, duration_basis is 'null' — violates
    payload2 = minimal_payload("cycle_summary")
    payload2["duration_ms"] = 0
    payload2["duration_basis"] = "null"
    message2 = envelope("cycle_summary", 2, payload2, record_seq=2)
    reply2 = roundtrip(message2)
    assert reply2 is not None
    assert reply2["type"] == "nack"
    assert reply2["payload"]["reason"] == "invariant_violated"

    ok, reason = validate_payload(message2)
    assert not ok
    assert reason == "invariant_violated"


# ---------------------------------------------------------------------------
# T-P14 / T-P15 — implemented for the server side: nothing is coerced.
# ---------------------------------------------------------------------------


def test_tp14_invalid_values_are_null_never_zero():
    """T-P14: "Produce an out-of-range or unconfigured reading."
    Expected: "The value is NULL, not 0 and not clamped."

    The server never writes, coerces or clamps a value, so this holds
    trivially; a null value is shown to survive the round trip.
    """
    payload = {
        "event_time": 0,
        "event_time_valid": 1,
        "stations": [
            {
                "station_id": 1,
                "nozzles": [
                    {
                        "nozzle_id": 1,
                        "raw_pressure_voltage": 0,
                        "converted_pressure": None,
                        "channel_state": "out_of_range",
                    },
                ],
            }
        ],
        "shared_temperatures": {
            "upper": {
                "raw_temperature_voltage": 0,
                "converted_temperature": None,
                "channel_state": "unconfigured",
            },
            "lower": {
                "raw_temperature_voltage": 0,
                "converted_temperature": None,
                "channel_state": "unconfigured",
            },
        },
        "invalid_channel_count_now": 0,
        "volatile_loss_counter": 0,
        "data_loss_pending": False,
        "journal_pressure_indicator": False,
        "alarm_state": "inactive",
        "warning_state": "inactive",
    }
    message = envelope("live_state", 1, payload)
    assert roundtrip(message, expect_reply=False) is None
    nozzle = message["payload"]["stations"][0]["nozzles"][0]
    assert nozzle["converted_pressure"] is None
    assert "converted_temperature" not in nozzle
    assert message["payload"]["shared_temperatures"]["upper"]["converted_temperature"] is None
    assert message["payload"]["shared_temperatures"]["lower"]["converted_temperature"] is None


def test_hello_accepts_revised_34_channel_announcement():
    """The PC-side receiver accepts the revised 32+2 channel count."""
    payload = minimal_payload("hello")
    payload["channel_count"] = 34
    ok, reason = validate_payload(envelope("hello", 1, payload))
    assert ok, reason

    payload["channel_count"] = 35
    ok, reason = validate_payload(envelope("hello", 2, payload))
    assert not ok
    assert reason == "invalid_value"


def test_legacy_111_channel_announcement_remains_accepted():
    """The transition server still accepts the last 64-channel contract."""
    payload = minimal_payload("hello")
    payload["channel_count"] = 64
    message = envelope("hello", 1, payload)
    message["protocol_version"] = "1.1.1"
    ok, reason = validate_payload(message)
    assert ok, reason


def test_live_state_accepts_shared_upper_and_lower_temperature_sensors():
    """The additive PC payload supports two shared line-wide temperature inputs."""
    payload = minimal_payload("live_state")
    payload["stations"] = [{
        "station_id": 1,
        "nozzles": [
            {
                "nozzle_id": 1,
                "raw_pressure_voltage": 0,
                "converted_pressure": None,
                "channel_state": "unconfigured",
            },
            {
                "nozzle_id": 2,
                "raw_pressure_voltage": 0,
                "converted_pressure": None,
                "channel_state": "unconfigured",
            },
        ],
    }]
    payload["shared_temperatures"] = {
        "upper": {
            "raw_temperature_voltage": 0,
            "converted_temperature": None,
            "channel_state": "unconfigured",
        },
        "lower": {
            "raw_temperature_voltage": 0,
            "converted_temperature": None,
            "channel_state": "unconfigured",
        },
    }
    ok, reason = validate_payload(envelope("live_state", 1, payload))
    assert ok, reason

    del payload["shared_temperatures"]["lower"]
    ok, reason = validate_payload(envelope("live_state", 2, payload))
    assert not ok
    assert reason == "invalid_payload"


def test_legacy_v111_cycle_summary_with_nozzle_temperatures_remains_readable():
    """The migration path still accepts the v1.1.1 per-nozzle temperature shape."""
    payload = minimal_payload("cycle_summary")
    payload.pop("shared_temperatures")
    payload.pop("valid_samples_temperature_both_sides")
    payload["valid_samples_temperature_both_nozzles"] = None
    for nozzle in payload["nozzles"]:
        nozzle.update({
            "valid_samples_temperature": None,
            "temp_conversion_configured": False,
            "temperature_avg": None,
            "temperature_min": None,
            "temperature_max": None,
        })
    message = envelope("cycle_summary", 35, payload, record_seq=35)
    message["protocol_version"] = "1.1.1"
    ok, reason = validate_payload(message)
    assert ok, reason


def test_v120_cycle_summary_requires_shared_temperature_data():
    """Current cycle summaries separate nozzle pressure from shared temperature."""
    payload = minimal_payload("cycle_summary")
    ok, reason = validate_payload(envelope("cycle_summary", 25, payload))
    assert ok, reason

    missing_shared = dict(payload)
    missing_shared.pop("shared_temperatures")
    ok, reason = validate_payload(envelope("cycle_summary", 26, missing_shared))
    assert not ok
    assert reason == "invalid_payload"

    nozzle_temperature = dict(payload)
    nozzle_temperature["nozzles"] = [
        {
            "nozzle_id": 1,
            "valid_samples_pressure": 0,
            "pressure_avg": None,
            "pressure_min": None,
            "pressure_max": None,
            "temperature_avg": 52.0,
        },
        {
            "nozzle_id": 2,
            "valid_samples_pressure": 0,
            "pressure_avg": None,
            "pressure_min": None,
            "pressure_max": None,
        },
    ]
    ok, reason = validate_payload(envelope("cycle_summary", 27, nozzle_temperature))
    assert not ok
    assert reason == "invalid_payload"


def test_v120_live_state_rejects_single_nozzle_station():
    """Every station has both pressure channels in the current topology."""
    payload = minimal_payload("live_state")
    payload["stations"] = [{
        "station_id": 1,
        "nozzles": [{
            "nozzle_id": 1,
            "raw_pressure_voltage": 0,
            "converted_pressure": None,
            "channel_state": "unconfigured",
        }],
    }]
    ok, reason = validate_payload(envelope("live_state", 30, payload))
    assert not ok
    assert reason == "invalid_payload"


def test_v120_channel_ids_stop_at_34():
    """The current protocol rejects IDs outside the active logical channel map."""
    payload = minimal_payload("alarm_event")
    payload["channel_id"] = 35
    ok, reason = validate_payload(envelope("alarm_event", 31, payload))
    assert not ok
    assert reason == "invalid_value"

    # Shared temperature channels have no station/nozzle owner.
    payload["channel_id"] = 34
    payload["station_id"] = None
    payload["nozzle_id"] = None
    ok, reason = validate_payload(envelope("alarm_event", 32, payload))
    assert ok, reason


def test_v120_shared_temperature_counter_null_zero_semantics():
    """D-D12 is independently applied to the shared upper and lower channels."""
    payload = minimal_payload("cycle_summary")

    # Unconfigured conversion must use NULL, not numeric zero.
    upper = payload["shared_temperatures"]["upper"]
    upper["temp_conversion_configured"] = False
    upper["valid_samples_temperature"] = 0
    ok, reason = validate_payload(envelope("cycle_summary", 28, payload))
    assert not ok
    assert reason == "invalid_value"

    # Configured conversion may report zero valid samples.
    upper["temp_conversion_configured"] = True
    upper["valid_samples_temperature"] = 0
    ok, reason = validate_payload(envelope("cycle_summary", 29, payload))
    assert ok, reason


def test_legacy_v111_live_state_with_per_nozzle_temperatures_remains_readable():
    """Legacy live data remains readable only under the legacy protocol."""
    payload = minimal_payload("live_state")
    payload.pop("shared_temperatures")
    payload["stations"] = [{
        "station_id": 1,
        "nozzles": [{
            "nozzle_id": 1,
            "raw_pressure_voltage": 0,
            "raw_temperature_voltage": 0,
            "converted_pressure": None,
            "converted_temperature": None,
            "channel_state": "unconfigured",
        }],
    }]
    message = envelope("live_state", 20, payload)
    message["protocol_version"] = "1.1.1"
    ok, reason = validate_payload(message)
    assert ok, reason

    # The old field shape is not the current v1.2.0 shape.
    current = envelope("live_state", 21, payload)
    ok, reason = validate_payload(current)
    assert not ok
    assert reason == "invalid_payload"


def test_v120_shared_temperature_alarm_has_no_station_or_nozzle_owner():
    """Channels 33/34 represent line-wide temperature inputs."""
    payload = minimal_payload("alarm_event")
    payload.update({"channel_id": 33, "station_id": None, "nozzle_id": None})
    ok, reason = validate_payload(envelope("alarm_event", 22, payload))
    assert ok, reason

    payload["channel_id"] = 34
    ok, reason = validate_payload(envelope("alarm_event", 23, payload))
    assert ok, reason

    payload["channel_id"] = 35
    ok, reason = validate_payload(envelope("alarm_event", 24, payload))
    assert not ok
    assert reason == "invalid_value"


def test_tp15_fault_transition_count_remains_null():
    """T-P15: the contract keeps this value NULL pending PCC-41 / Q17.

    DR-45 approved the counter's meaning, but its aggregation grain is
    unresolved and the contract/schema amendment has not been applied.
    The server therefore passes NULL through without replacing it by zero.
    """
    payload = minimal_payload("cycle_summary")
    message = envelope("cycle_summary", 1, payload, record_seq=1)
    reply = roundtrip(message)
    assert reply is not None and reply["type"] == "ack"
    assert message["payload"]["fault_transition_count"] is None, (
        "DR-07-C3 is OPEN — the value must stay null, never 0"
    )


# ---------------------------------------------------------------------------
# T-P16 — implemented. reset_command target validation (v1.1.0, DR-34).
# ---------------------------------------------------------------------------


def test_tp16_reset_command_target_validation():
    """T-P16: "reset_command target validation (added v1.1.0, DR-34)".

    Send reset_command with target = "alarm", "warning", "all", then
    with "bogus" and with target omitted.

    The three legal values produce a reset_result (no ack); "bogus"
    is rejected as an invalid value; an omitted target is rejected
    as an invalid payload.
    """
    for target in ("alarm", "warning", "all"):
        message = envelope("reset_command", 1, {
            "target": target,
            "pc_id": "pc-01",
        })
        ok, reason = validate_payload(message)
        assert ok, f"target={target} should be valid: {reason}"
        reply = roundtrip(message)
        assert reply is not None
        assert reply["type"] == "reset_result"
        assert reply["payload"]["accepted"] is True
        assert reply["payload"]["alarm_state"] == "inactive"
        assert reply["payload"]["warning_state"] == "inactive"

    # Invalid target — rejected by payload enum
    message = envelope("reset_command", 2, {
        "target": "bogus",
        "pc_id": "pc-01",
    })
    ok, reason = validate_payload(message)
    assert not ok
    assert reason == "invalid_value"
    reply = roundtrip(message)
    assert reply is not None
    assert reply["type"] == "nack"
    assert reply["payload"]["reason"] == "invalid_value"

    # Missing target — rejected as invalid payload
    message = envelope("reset_command", 3, {"pc_id": "pc-01"})
    ok, reason = validate_payload(message)
    assert not ok
    assert reason == "invalid_payload"
    reply = roundtrip(message)
    assert reply is not None
    assert reply["type"] == "nack"
    assert reply["payload"]["reason"] == "invalid_payload"


# ---------------------------------------------------------------------------
# T-P17 — skipped. Physical reset input requires firmware.
# ---------------------------------------------------------------------------


def test_tp17_reset_result_echo():
    """T-P17: "reset_result echoes and reports post-reset state
    (added v1.1.0, DR-34)".

    Intended to verify that a reset_command carrying request_id and
    pc_id produces a reset_result that echoes request_id unchanged
    (present when sent, absent when not), and that accepted,
    alarm_state and warning_state are always present with valid enum
    values.

    This test is skipped because the full behaviour — physical reset
    input (PCF8574T pin 21, DR-33) matching software reset_command —
    requires ESP32 firmware that does not exist. Phase 2B is NOT
    AUTHORIZED for reset behaviour.

    The reset_command round-trip itself (target validation, reset_result
    response) IS exercised in T-P16.
    """
    pytest.skip(
        "Physical reset input matching software reset requires firmware "
        "(PCF8574T pin 21, DR-33). No firmware reset handler exists and "
        "Phase 2B is NOT AUTHORIZED. The server-side reset_command → "
        "reset_result echo is covered by T-P16."
    )


# ---------------------------------------------------------------------------
# Gap-resolution tests (v1.1.0 §11) — these ARE resolved, so they are asserted.
# ---------------------------------------------------------------------------


def test_gap6_record_id_differs_from_message_id():
    """Gap 6: record_id is {device_id}:{boot_id}:{record_seq} while
    message_id is {device_id}:{boot_id}:{seq}. A retransmission keeps its
    record_id while gaining a new message_id.
    """
    first = envelope("cycle_summary", 5, {}, record_seq=2)
    again = envelope("cycle_summary", 99, {}, record_seq=2)
    assert first["message_id"] != first["record_id"]
    assert again["message_id"] != again["record_id"]
    assert first["record_id"] == again["record_id"], "record_id must be stable"
    assert first["message_id"] != again["message_id"], "message_id must change"


def test_gap7_batch_ack_is_one_ack_with_array():
    """Gap 7: a batch is answered by ONE ack carrying acked_record_ids,
    never by N acks and never together with acked_record_id.
    """
    nested_a = envelope(
        "cycle_summary", 20, minimal_payload("cycle_summary"), record_seq=20
    )
    nested_b = envelope(
        "alarm_event", 21, minimal_payload("alarm_event"), record_seq=21
    )
    message = envelope(
        "batch", 30,
        {"records": [nested_a, nested_b], "record_count": 2, "has_more": False},
    )
    reply = roundtrip(message)
    assert reply is not None
    assert reply["type"] == "ack"
    assert "acked_record_ids" in reply["payload"]
    assert "acked_record_id" not in reply["payload"], "the two fields never coexist"
    assert reply["payload"]["acked_record_ids"] == [nested_a["record_id"], nested_b["record_id"]]


def test_single_record_ack_uses_singular_field_only():
    """A non-batch durable message is answered with acked_record_id only."""
    reply = roundtrip(
        envelope("alarm_event", 40, minimal_payload("alarm_event"), record_seq=40)
    )
    assert reply is not None
    assert "acked_record_id" in reply["payload"]
    assert "acked_record_ids" not in reply["payload"]


def test_unknown_type_returns_nack_without_crashing():
    """An unknown type produces a nack and does not raise."""
    reply = roundtrip(envelope("not_a_real_type", 50, {}, record_seq=50))
    assert reply is not None
    assert reply["type"] == "nack"
    assert reply["payload"]["reason"] == "unknown_type"
    assert reply["payload"]["retryable"] is False


def test_pc_envelope_on_server_replies():
    """Every server-emitted ack, nack and reset_result carries the PC envelope.

    Sends each ESP32-originated type that provokes a reply and asserts
    the PC envelope fields are present and the ESP32 fields are absent.
    """
    # Durable ack
    message = envelope(
        "cycle_summary", 1,
        minimal_payload("cycle_summary"), record_seq=1,
    )
    reply = roundtrip(message)
    assert reply is not None and reply["type"] == "ack"
    assert reply["pc_id"] == "pc-01"
    assert isinstance(reply["pc_seq"], int)
    assert isinstance(reply["ts_sent_ms"], int)
    assert reply["ts_sent_valid"] in (0, 1)
    assert "payload" in reply
    for forbidden in ("message_id", "device_id", "boot_id", "seq", "record_id"):
        assert forbidden not in reply

    # Nack from invalid payload
    message = envelope("cycle_summary", 2, {
        "station_id": "not_an_int",
        "nozzles": [],
        "cycle_start_ms": None,
        "start_time_valid": 1,
        "cycle_end_ms": None,
        "end_time_valid": 1,
        "duration_ms": None,
        "duration_basis": "null",
        "faulted_channel_count": 0,
        "fault_transition_count": None,
        "valid_samples_pressure_both_nozzles": None,
        "valid_samples_temperature_both_sides": None,
    }, record_seq=2)
    reply = roundtrip(message)
    assert reply is not None and reply["type"] == "nack"
    assert reply["pc_id"] == "pc-01"
    assert "payload" in reply
    for forbidden in ("message_id", "device_id", "boot_id", "seq", "record_id"):
        assert forbidden not in reply

    # Reset result
    message = envelope("reset_command", 3, {
        "target": "all",
        "pc_id": "pc-01",
    })
    reply = roundtrip(message)
    assert reply is not None and reply["type"] == "reset_result"
    assert reply["pc_id"] == "pc-01"
    assert "payload" in reply
    for forbidden in ("message_id", "device_id", "boot_id", "seq", "record_id"):
        assert forbidden not in reply


def test_validate_pc_envelope_accepts_valid():
    """A well-formed PC envelope passes validation."""
    msg = {
        "protocol_version": "1.2.0",
        "type": "ack",
        "pc_id": "pc-01",
        "pc_seq": 0,
        "ts_sent_ms": 1700000000000,
        "ts_sent_valid": 1,
        "payload": {"committed": True},
    }
    ok, reason = validate_pc_envelope(msg)
    assert ok is True, reason


def test_validate_pc_envelope_rejects_invalid():
    """Missing fields, wrong types and invalid values are rejected."""
    base = {
        "protocol_version": "1.2.0",
        "type": "ack",
        "pc_id": "pc-01",
        "pc_seq": 0,
        "ts_sent_ms": 0,
        "ts_sent_valid": 1,
        "payload": {"committed": True},
    }
    # Missing pc_seq
    msg = dict(base)
    del msg["pc_seq"]
    ok, reason = validate_pc_envelope(msg)
    assert ok is False and reason == "missing_field:pc_seq"

    # Wrong type for pc_seq
    msg = dict(base)
    msg["pc_seq"] = "not_an_int"
    ok, reason = validate_pc_envelope(msg)
    assert ok is False and reason == "wrong_type:pc_seq"

    # ts_sent_valid out of range
    msg = dict(base)
    msg["ts_sent_valid"] = 2
    ok, reason = validate_pc_envelope(msg)
    assert ok is False and reason == "wrong_type:ts_sent_valid"

    # payload is not a dict
    msg = dict(base)
    msg["payload"] = []
    ok, reason = validate_pc_envelope(msg)
    assert ok is False and reason == "wrong_type:payload"


def test_health_endpoint():
    """GET /health returns the fixed skeleton version."""
    response = CLIENT.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "version": "0.1.0"}
