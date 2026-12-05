# TOUGHENING MACHINE — PROTOCOL / MESSAGE CONTRACT

> ## STATUS: **APPROVED — amended v1.2.0, 2026-11-28 (DR-51)**
>
> This document was originally approved as the message contract on 2026-10-05 and is amended to v1.2.0 under DR-51. The PC server and current firmware WebSocket/telemetry scaffolding use the revised 34-channel message shape. The firmware's ADC/MUX scan and real sensor-sampling pipeline are not implemented by this amendment.
> Per `docs/PROJECT_SPECIFICATION.md` §12.1 and §21, **explicit user approval of this document is required before Phase 2A may begin**, and Phase 2A additionally requires the user's **explicit statement that Phase 2A is authorized**.
> **This contract is revisable by an explicit decision round; nothing in it is frozen against future amendment.**
> **Phase 2A complete. Phase 2B complete. Phase 3 and later phases remain NOT AUTHORIZED.**

| Field | Value |
|---|---|
| Document | `docs/PROTOCOL_CONTRACT.md` |
| Status | **APPROVED — amended v1.2.0, 2026-11-28 (DR-51)** |
| Version | 1.2.0 |
| Date | 2026-11-28 |
| Companion | `docs/PROJECT_SPECIFICATION.md` v0.9.0 |
| Supersedes | v1.1.1 (2026-10-06, Decision Round E: PC envelope defined). v1.2.0 amends the v1.1.1 sensor payload topology under DR-51 while retaining the PC envelope and message catalogue. Earlier: v1.1.0 (DR-34 reset messages and alarm/warning states), v1.0.0 (2026-10-05, final approval), and v0.2.4 and earlier (withdrawn drafts). |
| Implementation status | **The PC server persists records in SQLite and the PC/firmware code contains the v1.2.0 payload structure. Real ADC/MUX acquisition and physical sensor wiring are not implemented or verified by this contract.** |

---

## 0. How to read this document

Every field in every table carries **exactly one** status label, shown at the end of its Notes cell:

| Label | Meaning |
|---|---|
| *(spec-derived)* | The field exists in `PROJECT_SPECIFICATION.md` v0.6.2 with an approved name and meaning. Its **wire placement** is proposed here, not approved. |
| *(PROPOSED: …)* | Not in the specification. This draft proposes a concrete value or format for review. |
| *(OPEN)* | Not derivable from the specification and **not** decided here. **A default must not be invented.** |

Message rows in §3.2 carry a **Status** column: `[spec §12.1]` (the message type is named in specification §12.1) or `[proposed addition]` (it is **not** in §12.1; this draft proposes it).

**No calibration point, measured sensor value or new electrical hardware value is approved by this contract.** Protocol identifiers and counts (including the 34 active channels) are explicit; measurement examples use placeholders.

---

## 1. Scope

This contract defines the v1.2.0 wire format between the **ESP32** and the **Windows PC** described in specification sections 2, 12 and 15. It includes the DR-51 active channel map: 32 per-nozzle pressure channels and two shared temperature channels.

**This document deliberately does NOT decide:**

* any database schema or column;
* any journal layout, partition size or endurance figure;
* any numeric retry, timeout or backoff value;
* authentication or credential handling for the PC→ESP32 configuration channel;
* any hardware detail.

Where the specification leaves a value open, this contract marks it **OPEN** rather than choosing one.

---

## 2. Transport (PROPOSED — NOT APPROVED)

| Property | Value | Source / status |
|---|---|---|
| ESP32 → PC direction | WebSocket **client** | ARC-03 (**established requirement**) |
| PC → ESP32 direction | same WebSocket connection | **PROPOSED** |
| URL | `ws://192.168.4.2:8000/ws/device` | §12.1 — address plan **D-B2 OPEN** |
| ESP32 AP address | `192.168.4.1` | ARC-01 — **proposed default** |
| Port | TCP 8000 | ARC-12 (**established requirement**) |
| Internet dependency | **none** | ARC-17 (**established requirement**) |
| Reconnect | with backoff | ARC-05 (**established requirement**); backoff parameters **OPEN** |

**No transport is implemented. D-B2 (address plan / DHCP) and D-B3 (Windows configuration and firewall) remain OPEN — NOT APPROVED.**

---
## 3. Message catalogue

### 3.1 Common envelope

Every ESP32-originated message carries the following envelope. Envelope fields are **orthogonal** to the payload described in each message section.

| Field | Type | Required | Notes |
|---|---|---|---|
| `protocol_version` | string | Yes | Semantic version of this contract, string form `"MAJOR.MINOR.PATCH"`. Current value: `"1.2.0"` (DR-51). |
| `type` | string | Yes | One of the message types listed in §3.2. *(spec-derived / proposed additions)* |
| `message_id` | string | Yes | Unique per **message transmission**, for logging and transport-level duplicate detection. *(PROPOSED: `"{device_id}:{boot_id}:{seq}"`)* |
| `device_id` | string | Yes | Fixed identifier of the single ESP32; not a network address, never changes. *(PROPOSED: `"esp32-01"`)* |
| `boot_id` | string | Yes | Identifies one boot session; scopes all uptime reasoning. *(spec-derived)* |
| `seq` | integer | Yes | Monotonic per boot, incremented **per message sent**. Reset to zero on reboot; `boot_id` disambiguates. *(PROPOSED: non-negative integer)* |
| `record_seq` | integer | Durable records only | Monotonic per boot, incremented **once per durable record created**, and **not** incremented when that record is retransmitted. This is the stable identity component of `record_id`. Absent from `live_state`, `hello`, `time_sync`, `time_sync_reply`, `config_set`, `config_result`, `ack`, `nack`. *(PROPOSED: non-negative integer)* |
| `record_id` | string | Durable records only | Stable identity of a durable record; the deduplication key. Formatted **`{device_id}:{boot_id}:{record_seq}`** — deliberately **not** `{seq}`, so a retransmission gets a fresh `message_id` while keeping the same `record_id`. Absent from `live_state`, `hello`, `time_sync`, `time_sync_reply`, `config_set`, `config_result`, `batch`, `ack`, `nack`. *(PROPOSED: `"{device_id}:{boot_id}:{record_seq}"`)* |
| `ts_sent_ms` | integer | Yes | UTC milliseconds at which the ESP32 emitted the message. *(PROPOSED: UTC epoch ms, same domain as `event_time`)* |
| `ts_sent_valid` | integer | Yes | `0` or `1`; `0` when the ESP32 clock is not trustworthy. *(PROPOSED: `0` or `1`)* |
| `payload` | object | Yes | Message-type specific; see §3.2. *(spec-derived)* |

**Deprecated aliases are not used.** The canonical names of specification §11.6 — `event_time`, `event_time_valid`, `cycle_start_ms`, `start_time_valid`, `cycle_end_ms`, `end_time_valid`, `duration_ms`, `duration_basis`, `boot_id` — are the **only** timestamp and duration names permitted on the wire. The deprecated spellings `time` and `time_valid` must never appear as a field name. *(spec-derived, §11.6)*

**`ts_sent_ms` is an envelope field, not `event_time`.** Payload-level event times use `event_time` / `event_time_valid`. The two are distinct and must not be conflated. *(spec-derived, §11.6)*

**PC-originated messages** (`time_sync`, `config_set`, `ack`, `nack`, `reset_command`) carry the PC envelope defined in §3.17, §3.18, and §3.19. The PC has no `boot_id`, `device_id`, `message_id`, `seq`, or `record_id`; correlation uses `pc_id` + `pc_seq`. `ts_sent_valid` is 1 by default per DR-17 (PC clock accuracy is sufficient without NTP). It is 0 only when the PC clock is known to be invalid.

**`protocol_version` mirrors this document's version number.** This document is currently **v1.2.0**, so every example below carries `"protocol_version": "1.2.0"`.

Every example in this contract carries the current protocol version. When a future firmware or server speaks a different version, version negotiation will be defined in a future contract revision.

---

### 3.2 Message index

| # | Message | Direction | Durable? | ACK? | Status |
|---|---|---|---|---|---|
| 1 | `hello` | ESP32 → PC | No | No | `[proposed addition]` |
| 2 | `live_state` | ESP32 → PC | No | No | `[spec §12.1]` |
| 3 | `cycle_summary` | ESP32 → PC | Yes | Yes | `[spec §12.1]` |
| 4 | `alarm_event` | ESP32 → PC | Yes | Yes | `[spec §12.1]` |
| 5 | `system_event` | ESP32 → PC | Yes | Yes | `[spec §12.1]` |
| 6 | `settings_change` | either → other | Yes (history) | Yes | `[spec §12.1]` |
| 7 | `interrupted_cycle` | ESP32 → PC | Yes | Yes | `[proposed addition]` |
| 8 | `data_loss` | ESP32 → PC | Yes | Yes | `[proposed addition]` |
| 9 | `raw_voltage_record` | ESP32 → PC | Yes | Yes | `[proposed addition]` |
| 10 | `time_sync` | PC → ESP32 | No | No | `[proposed addition]` |
| 11 | `time_sync_reply` | ESP32 → PC | No | No | `[proposed addition]` |
| 12 | `config_set` | PC → ESP32 | No | Yes (`config_result`) | `[proposed addition]` |
| 13 | `config_result` | ESP32 → PC | No | No | `[proposed addition]` |
| 14 | `batch` | ESP32 → PC | wrapper | Yes | `[proposed addition]` |
| 15 | `ack` | PC → ESP32 | — | — | `[spec §12.1]` |
| 16 | `nack` | PC → ESP32 | — | — | `[spec §12.1]` |
| 17 | `reset_command` | PC → ESP32 | No | No | `[spec §12.1]` |
| 18 | `reset_result` | ESP32 → PC | No | No | `[spec §12.1]` |

Seven of these are named in specification §12.1. **Eleven** are **proposed additions** and are not in §12.1.

---

### 3.3 `hello` — ESP32 → PC, capability handshake

Sent once after the connection opens, before any other message.

| Field | Type | Required | Notes |
|---|---|---|---|
| `firmware_version` | string | Yes | Identifies the running firmware build. |
| `protocol_versions_supported` | array of string | Yes | Versions the device firmware supports. A device implementing this amended contract advertises `1.2.0`; this PC-side branch does not update firmware acquisition code. |
| `boot_id` | string | Yes | Duplicated in the payload for convenience; the envelope value is authoritative. |
| `station_count` | integer | Yes | `16`. |
| `channel_count` | integer | Yes | **34 active logical measurement channels**: pressure 1–32, shared upper temperature 33, shared lower temperature 34 (DR-51). The previous v1.1.1 topology used 64 logical channels. |

The physical ADC/MUX assembly retains 64 input paths of capacity (DR-31); `channel_count` reports the active logical measurement channels in the revised topology, not the MUX capacity.

```json
{
  "protocol_version": "1.2.0",
  "type": "hello",
  "message_id": "esp32-01:<boot_id>:1",
  "device_id": "esp32-01",
  "boot_id": "<boot_id>",
  "seq": 1,
  "ts_sent_ms": 0,
  "ts_sent_valid": 1,
  "payload": {
    "firmware_version": "<string>",
    "protocol_versions_supported": ["1.2.0"],
    "boot_id": "<boot_id>",
    "station_count": 16,
    "channel_count": 34
  }
}
```

**Migration compatibility:** the PC receiver may accept a legacy v1.1.1 `hello` with `channel_count: 64` while an older device is being replaced. A v1.2.0 `hello` must declare `channel_count: 34`. The legacy 64-channel per-nozzle-temperature payload shape is not the v1.2.0 shape.

### 3.4 `live_state` — ESP32 → PC, 1 Hz, non-durable

**Not stored. Not acknowledged.** No `record_id`. No historical row is created (§12.3: no per-second historical records).

| Field | Type | Required | Notes |
|---|---|---|---|
| `event_time` | integer | Yes | UTC epoch ms; the canonical name (§11.6). |
| `event_time_valid` | integer | Yes | `0` or `1`; invariant `event_time IS NULL ⇔ event_time_valid = 0` (§11.3). |
| `stations` | array | Yes | One entry per station; each carries `station_id` and a `nozzles` array. |
| `stations[].station_id` | integer | Yes | Station number 1–16. |
| `stations[].nozzles` | array | Yes | Two nozzle-pressure entries per station. |
| `stations[].nozzles[].nozzle_id` | integer | Yes | Nozzle index: `1` = upper, `2` = lower. |
| `stations[].nozzles[].raw_pressure_voltage` | number | Yes | Raw nozzle-pressure voltage, never modified. |
| `stations[].nozzles[].converted_pressure` | number or null | Yes | Pressure in bar; `null` when unconfigured, out-of-range or invalid. Never substitute zero for an invalid value. |
| `stations[].nozzles[].channel_state` | string | Yes | Pressure-channel state: `unconfigured`, `valid`, or `out_of_range`. |
| `shared_temperatures` | object | Yes | Exactly two line-wide temperature readings: `upper` and `lower`. |
| `shared_temperatures.upper`, `shared_temperatures.lower` | object | Yes | One object per shared temperature channel (33 and 34 respectively). |
| `shared_temperatures.*.raw_temperature_voltage` | number or null | Yes | Legacy analog field; `null` for DS18B20 because the digital sensor has no analog output voltage. |
| `shared_temperatures.*.converted_temperature` | number or null | Yes | Converted temperature in °C; `null` when unconfigured, out-of-range or invalid. |
| `shared_temperatures.*.channel_state` | string | Yes | State of that shared sensor: `unconfigured`, `valid`, or `out_of_range`. |
| `invalid_channel_count_now` | integer | Yes | Instantaneous, live-only, non-durable count of active logical channels (34 total) currently out of range (DR-07-C1). |
| `volatile_loss_counter` | integer | Yes | Temporary overwrite counter per DR-25.8; volatile under D-D9 Option C. |
| `data_loss_pending` | boolean | Yes | Flag that unsurfaced loss exists and has not yet been reported as `data_loss`. |
| `journal_pressure_indicator` | boolean | Yes | Whether the record store is nearing capacity; threshold remains OPEN (D-D6). |
| `alarm_state` | string | Yes | Exactly `"inactive"` or `"active"` (DR-34). |
| `warning_state` | string | Yes | Exactly `"inactive"`, `"active"` or `"acknowledged"` (DR-34). |

The per-nozzle object contains **pressure only**. Temperature is not duplicated across stations or nozzles; the two shared sensor objects appear once at the top level. For the selected DS18B20 implementation, `converted_temperature` is the direct digital reading in °C; it is not passed through the pressure-voltage calibration path. `raw_temperature_voltage` remains present for schema compatibility and is `null`.

```json
{
  "protocol_version": "1.2.0",
  "type": "live_state",
  "message_id": "esp32-01:<boot_id>:2",
  "device_id": "esp32-01",
  "boot_id": "<boot_id>",
  "seq": 2,
  "ts_sent_ms": 0,
  "ts_sent_valid": 1,
  "payload": {
    "event_time": 0,
    "event_time_valid": 1,
    "stations": [
      {
        "station_id": 1,
        "nozzles": [
          {
            "nozzle_id": 1,
            "raw_pressure_voltage": 0,
            "converted_pressure": null,
            "channel_state": "unconfigured"
          },
          {
            "nozzle_id": 2,
            "raw_pressure_voltage": 0,
            "converted_pressure": null,
            "channel_state": "unconfigured"
          }
        ]
      }
    ],
    "shared_temperatures": {
      "upper": {
        "raw_temperature_voltage": null,
        "converted_temperature": null,
        "channel_state": "unconfigured"
      },
      "lower": {
        "raw_temperature_voltage": 0,
        "converted_temperature": null,
        "channel_state": "unconfigured"
      }
    },
    "invalid_channel_count_now": 0,
    "volatile_loss_counter": 0,
    "data_loss_pending": false,
    "journal_pressure_indicator": false,
    "alarm_state": "inactive",
    "warning_state": "inactive"
  }
}
```

**Migration compatibility:** v1.1.1 legacy live-state records placed temperature fields inside each nozzle object. The v1.2.0 schema uses the required top-level `shared_temperatures` object and pressure-only nozzle entries.

### 3.5 `cycle_summary` — ESP32 → PC, durable

One record per completed cycle. Aggregation principle: **one counter value per cycle, never one record per sample** (§7.3).

**Per-nozzle pressure fields** (two pressure channels per station):

| Field | Type | Required | Notes |
|---|---|---|---|
| `nozzle_id` | integer | Yes | `1` = upper nozzle; `2` = lower nozzle. |
| `valid_samples_pressure` | integer | Yes | Non-negative count of valid pressure samples; never `NULL` (DR-44). |
| `pressure_avg`, `pressure_min`, `pressure_max` | number or null | Yes | Statistics over valid pressure samples only; `null` when none exist. |

**Shared temperature fields** (one pair of sensor statistics per station cycle, representing the line-wide sensors):

| Field | Type | Required | Notes |
|---|---|---|---|
| `shared_temperatures` | object | Yes | Contains exactly `upper` (channel 33) and `lower` (channel 34). |
| `shared_temperatures.*.valid_samples_temperature` | integer or null | Yes | Three-state counter: `null` = conversion unconfigured; `0` = configured, no valid samples; `n ≥ 1` = valid samples. D-D12. |
| `shared_temperatures.*.temp_conversion_configured` | boolean | Yes | `false` if that shared sensor calibration is unconfigured/invalid; `true` when configured and valid. |
| `shared_temperatures.*.temperature_avg`, `temperature_min`, `temperature_max` | number or null | Yes | Statistics over valid samples only; `null` when none exist. |

The D-D12 `NULL` versus numeric-zero distinction applies independently to upper and lower shared temperature channels. Temperature calibration flags and aggregates do **not** belong to the per-nozzle pressure entries.

**Cycle-level fields:**

| Field | Type | Required | Notes |
|---|---|---|---|
| `station_id` | integer | Yes | Station 1–16 that owns this cycle. |
| `cycle_start_ms` | integer or null | Yes | Canonical cycle-start name (DR-02). |
| `start_time_valid` | integer | Yes | Validity flag for `cycle_start_ms`. |
| `cycle_end_ms` | integer or null | Yes | `null` when the cycle did not end normally. |
| `end_time_valid` | integer | Yes | `0` or `1`; `end_time_valid = 0` ⇔ `cycle_end_ms IS NULL`. |
| `duration_ms` | integer or null | Yes | `null` when not derivable. |
| `duration_basis` | string or null | Yes | Only `'null'`, `'calendar'`, `'uptime_same_boot'` (DR-03); bidirectional invariant DR-03b. |
| `faulted_channel_count` | integer | Yes | Cumulative count of distinct active logical channels (of 34) with at least one `out_of_range` condition during the cycle (DR-07-C2). |
| `fault_transition_count` | null | Yes | `null` in this contract until PCC-41 and Q17 are resolved. |
| `valid_samples_pressure_both_nozzles` | integer or null | Yes | Same-pass count for both nozzle-pressure channels of this station; `null` in this contract until the device defines and validates the acquisition-pass boundary and can substantiate the count. Sequential scanning is established by DR-40. |
| `valid_samples_temperature_both_sides` | integer or null | Yes | If computed, means same-pass validity of both line-wide shared temperature channels (upper and lower); `null` in this contract until the device defines and validates the acquisition-pass boundary and can substantiate the count. |

**`record_id` is the cycle's stable identifier.** It is assigned once when the cycle record is created and is the deduplication key on replay (§12.2).

```json
{
  "protocol_version": "1.2.0",
  "type": "cycle_summary",
  "message_id": "esp32-01:<boot_id>:3",
  "device_id": "esp32-01",
  "boot_id": "<boot_id>",
  "seq": 3,
  "record_seq": 1,
  "record_id": "esp32-01:<boot_id>:1",
  "ts_sent_ms": 0,
  "ts_sent_valid": 1,
  "payload": {
    "station_id": 1,
    "nozzles": [
      {
        "nozzle_id": 1,
        "valid_samples_pressure": 0,
        "pressure_avg": null,
        "pressure_min": null,
        "pressure_max": null
      },
      {
        "nozzle_id": 2,
        "valid_samples_pressure": 0,
        "pressure_avg": null,
        "pressure_min": null,
        "pressure_max": null
      }
    ],
    "shared_temperatures": {
      "upper": {
        "valid_samples_temperature": null,
        "temp_conversion_configured": false,
        "temperature_avg": null,
        "temperature_min": null,
        "temperature_max": null
      },
      "lower": {
        "valid_samples_temperature": null,
        "temp_conversion_configured": false,
        "temperature_avg": null,
        "temperature_min": null,
        "temperature_max": null
      }
    },
    "cycle_start_ms": 0,
    "start_time_valid": 1,
    "cycle_end_ms": 0,
    "end_time_valid": 1,
    "duration_ms": 0,
    "duration_basis": "calendar",
    "faulted_channel_count": 0,
    "fault_transition_count": null,
    "valid_samples_pressure_both_nozzles": null,
    "valid_samples_temperature_both_sides": null
  }
}
```

**Pressure counter invariant:** `valid_samples_pressure` is a non-negative integer and never `NULL` (DR-44). **Temperature counter invariant:** for each shared side, `NULL` means unconfigured and `0` means configured but no valid sample (D-D12).

### 3.6 `alarm_event` — ESP32 → PC, durable

**Alarms are recorded only and never stop or abort a cycle (DR-25.3, D-C3).**

| Field | Type | Required | Notes |
|---|---|---|---|
| `event_time` | integer | Yes | UTC epoch ms. *(spec-derived)* |
| `event_time_valid` | integer | Yes | `0` or `1`. *(spec-derived)* |
| `channel_id` | integer | Yes | Channel that raised the condition. *(spec-derived, §5)* |
| `station_id` | integer or null | Yes | For channels 1–32, station derived from the station-major pressure mapping. For shared temperature channels 33/34, `null`. |
| `nozzle_id` | integer or null | Yes | For channels 1–32, `1` = upper and `2` = lower. For shared temperature channels 33/34, `null`. |
| `alarm_state` | string | Yes | Alarm transition vocabulary resolved by **D-C1** — Alarm-to-Warning transitions return the software state and are logged as events. *(spec-derived, DR-25.1)* |
| `physical_output_state` | string | Yes | Stays energized until the shared reset input is used; software states follow measured values independently (**D-C2 / DR-25.2**). *(spec-derived)* |
| `raw_voltage` | number | Yes | Raw voltage of the reading. **Never modified.** *(spec-derived, §4.2)* |

**Logical channel ownership:** channels 1–32 are nozzle-pressure channels ordered station-major (upper then lower for each station). For channel `c` in that range, `station_id = floor((c-1)/2)+1` and `nozzle_id = ((c-1) mod 2)+1`. Channel 33 is the line-wide shared upper-temperature sensor and channel 34 is the line-wide shared lower-temperature sensor; both use `station_id: null` and `nozzle_id: null`. These are logical channel identifiers, not physical PCB pin numbers.

Out-of-range / invalid sensor data is a **data-validity condition plus a system event** — no physical alarm, no escalation (**D-C5 / DR-25.5**).

```json
{
  "protocol_version": "1.2.0",
  "type": "alarm_event",
  "message_id": "esp32-01:<boot_id>:4",
  "device_id": "esp32-01",
  "boot_id": "<boot_id>",
  "seq": 4,
  "record_seq": 2,
  "record_id": "esp32-01:<boot_id>:2",
  "ts_sent_ms": 0,
  "ts_sent_valid": 1,
  "payload": {
    "event_time": 0,
    "event_time_valid": 1,
    "channel_id": 1,
    "station_id": 1,
    "nozzle_id": 1,
    "alarm_state": "<string>",
    "physical_output_state": "<string>",
    "raw_voltage": 0
  }
}
```

---

### 3.7 `system_event` — ESP32 → PC, durable

Device-level events. The **event vocabulary is OPEN** and is not invented here.

| Field | Type | Required | Notes |
|---|---|---|---|
| `event_time` | integer | Yes | UTC epoch ms. *(spec-derived)* |
| `event_time_valid` | integer | Yes | `0` or `1`. *(spec-derived)* |
| `event_code` | string | Yes | Identifies the event. **The complete code list is not defined in the specification and is not invented here.** *(OPEN)* |
| `detail` | object | No | Event-specific context. *(OPEN)* |

`clock_step_detected` is one such event: it carries pre-step values plus monotonic uptime (§11.4).

```json
{
  "protocol_version": "1.2.0",
  "type": "system_event",
  "message_id": "esp32-01:<boot_id>:5",
  "device_id": "esp32-01",
  "boot_id": "<boot_id>",
  "seq": 5,
  "record_seq": 3,
  "record_id": "esp32-01:<boot_id>:3",
  "ts_sent_ms": 0,
  "ts_sent_valid": 1,
  "payload": {
    "event_time": 0,
    "event_time_valid": 1,
    "event_code": "<string>",
    "detail": "..."
  }
}
```

---


### 3.8 `settings_change` — either → other, durable (history)

Settings are persisted in NVS and survive reboot; changes are recorded in settings history (§15.3).

| Field | Type | Required | Notes |
|---|---|---|---|
| `event_time` | integer | Yes | UTC epoch ms of the change. *(spec-derived)* |
| `event_time_valid` | integer | Yes | `0` or `1`. *(spec-derived)* |
| `change_source` | string | Yes | Whether the change arrived over the config channel or from the ESP32 settings page. *(PROPOSED: `"pc"` or `"device"`)* |
| `settings_affected` | array of string | Yes | Which settings changed. *(OPEN)* |
| `old_value`, `new_value` | object | No | Before/after values. Passwords and credentials are **never** transmitted or logged. *(OPEN)* |

Validation happens **on the ESP32 before saving**: rejection of empty, non-numeric, `NaN`, `Infinity`, and a range whose two points are equal (§15.3).

```json
{
  "protocol_version": "1.2.0",
  "type": "settings_change",
  "message_id": "esp32-01:<boot_id>:6",
  "device_id": "esp32-01",
  "boot_id": "<boot_id>",
  "seq": 6,
  "record_seq": 4,
  "record_id": "esp32-01:<boot_id>:4",
  "ts_sent_ms": 0,
  "ts_sent_valid": 1,
  "payload": {
    "event_time": 0,
    "event_time_valid": 1,
    "change_source": "pc",
    "settings_affected": ["..."],
    "old_value": "...",
    "new_value": "..."
  }
}
```

---

### 3.9 `interrupted_cycle` — ESP32 → PC, durable

**The representation rule is established; the detection rule is blocked.** Per §9.5(a), if and when an interruption has been established: `status = 'interrupted'`, `cycle_end_ms = NULL`, `end_time_valid = 0`, `duration_ms = NULL`, `duration_basis = 'null'`. **No fabricated end time or duration. No completed record is ever synthesised from an interrupted cycle.**

Per §9.5(b), **D-D2 is OPEN — NOT APPROVED**: no detection mechanism may be implemented and this representation cannot yet be exercised. D-D2 has a *direction only* (marker at cycle start and cycle end) per **DR-25.7**; marker-clear timing, completion ordering and all detection details remain **OPEN**.

| Field | Type | Required | Notes |
|---|---|---|---|
| `station_id` | integer | Yes | Station 1–16 that owns the interrupted cycle. *(spec-derived, §9.7)* |
| `status` | string | Yes | Always `"interrupted"` for this message (§9.5a). *(spec-derived)* |
| `cycle_start_ms` | integer or null | Yes | Canonical start name (**DR-02**). *(spec-derived)* |
| `start_time_valid` | integer | Yes | **No start-side NULL invariant exists** — **OPEN** (§11.6). *(spec-derived)* |
| `cycle_end_ms` | null | Yes | **Always `NULL`** for an interrupted cycle. *(spec-derived, §9.5a)* |
| `end_time_valid` | integer | Yes | **Always `0`**, matching `cycle_end_ms IS NULL` (§11.6). *(spec-derived)* |
| `duration_ms` | null | Yes | **Always `NULL`**. *(spec-derived, §9.5a)* |
| `duration_basis` | string | Yes | **Always `'null'`**, satisfying the DR-03b pairing. *(spec-derived, DR-03b)* |
| `detection_basis` | string | No | **Not decided.** Detection is blocked by D-D2; no value may be asserted. *(OPEN — D-D2)* |

```json
{
  "protocol_version": "1.2.0",
  "type": "interrupted_cycle",
  "message_id": "esp32-01:<boot_id>:7",
  "device_id": "esp32-01",
  "boot_id": "<boot_id>",
  "seq": 7,
  "record_seq": 5,
  "record_id": "esp32-01:<boot_id>:5",
  "ts_sent_ms": 0,
  "ts_sent_valid": 1,
  "payload": {
    "station_id": 1,
    "status": "interrupted",
    "cycle_start_ms": 0,
    "start_time_valid": 1,
    "cycle_end_ms": null,
    "end_time_valid": 0,
    "duration_ms": null,
    "duration_basis": "null",
    "detection_basis": "<string>"
  }
}
```

---


### 3.10 `data_loss` — ESP32 → PC, durable

Emitted so that **loss is never silent** (§13.2 PER-05).

| Field | Type | Required | Notes |
|---|---|---|---|
| `event_time` | integer | Yes | UTC epoch ms. *(spec-derived)* |
| `event_time_valid` | integer | Yes | `0` or `1`. *(spec-derived)* |
| `overwrite_priority` | string | Yes | **DR-25.8 priority order: `system_event` records are overwritten FIRST; `cycle_summary` and `alarm_event` records are overwritten LAST.** *(spec-derived, DR-25.8)* |
| `records_overwritten` | integer | Yes | How many durable records were evicted. *(PROPOSED: non-negative integer)* |
| `overwrite_counters_durable` | boolean | Yes | **In this draft the overwrite counters are VOLATILE (D-D9 Option C).** Whether they become durable is **OPEN**. *(OPEN — D-D9 Option C)* |
| `evicted_record_ids` | null | Yes | **No evicted `record_id`s are included in this draft.** Whether to include them is **OPEN**. *(OPEN)* |

Durable journal capacity is "whatever internal flash allows (no time target)"; when full, new records overwrite the oldest (**DR-25.8**). This is a direction only and does **not** approve any size, threshold, or D-D6 / D-D8 / HW-13 figure.

```json
{
  "protocol_version": "1.2.0",
  "type": "data_loss",
  "message_id": "esp32-01:<boot_id>:8",
  "device_id": "esp32-01",
  "boot_id": "<boot_id>",
  "seq": 8,
  "record_seq": 6,
  "record_id": "esp32-01:<boot_id>:6",
  "ts_sent_ms": 0,
  "ts_sent_valid": 1,
  "payload": {
    "event_time": 0,
    "event_time_valid": 1,
    "overwrite_priority": "<string>",
    "records_overwritten": 0,
    "overwrite_counters_durable": false,
    "evicted_record_ids": null
  }
}
```

---

### 3.11 `raw_voltage_record` — ESP32 → PC, durable

**DR-25.9:** for each entry of a channel into `out_of_range`, **ONE** durable raw-voltage record (the first sample) plus the sample count is kept — **never one record per sample.**

| Field | Type | Required | Notes |
|---|---|---|---|
| `event_time` | integer | Yes | UTC epoch ms of the **first** sample of the occurrence. *(spec-derived)* |
| `event_time_valid` | integer | Yes | `0` or `1`. *(spec-derived)* |
| `channel_id` | integer | Yes | Active logical channel 1–34 that entered `out_of_range`: 1–32 pressure, 33 shared upper temperature, 34 shared lower temperature (DR-51). |
| `raw_voltage` | number | Yes | **Never modified.** *(spec-derived, §4.2, DR-04A)* |
| `sample_count` | integer | Yes | Number of samples in the occurrence. **Count finalization is OPEN** — DR-25.9 leaves it unresolved. *(OPEN — DR-25.9)* |
| `conversion_result` | null | Yes | **`NULL`**, never `0`, for an out-of-range reading. *(spec-derived, §6.3, D-D12)* |

```json
{
  "protocol_version": "1.2.0",
  "type": "raw_voltage_record",
  "message_id": "esp32-01:<boot_id>:9",
  "device_id": "esp32-01",
  "boot_id": "<boot_id>",
  "seq": 9,
  "record_seq": 7,
  "record_id": "esp32-01:<boot_id>:7",
  "ts_sent_ms": 0,
  "ts_sent_valid": 1,
  "payload": {
    "event_time": 0,
    "event_time_valid": 1,
    "channel_id": 1,
    "raw_voltage": 0,
    "sample_count": 0,
    "conversion_result": null
  }
}
```

---


### 3.12 `time_sync` — PC → ESP32

The **PC is the sole time reference** (**DR-17**, D-D7 approved). There is no hardware RTC.

PC-originated: this message carries no `boot_id`, `seq` or `ts_sent_*`, because those describe an ESP32 boot session. The applicable envelope fields for a PC-originated message are **OPEN** (see §8); the example below shows only `protocol_version`, `type` and `payload`.

| Field | Type | Required | Notes |
|---|---|---|---|
| `pc_time_ms` | integer | Yes | The PC's current UTC epoch ms, offered as the time reference. *(spec-derived, DR-17)* |
| `pc_time_valid` | integer | Yes | `0` or `1`. *(PROPOSED: `0` or `1`)* |

```json
{
  "protocol_version": "1.2.0",
  "type": "time_sync",
  "payload": {
    "pc_time_ms": 0,
    "pc_time_valid": 1
  }
}
```

---

### 3.13 `time_sync_reply` — ESP32 → PC

| Field | Type | Required | Notes |
|---|---|---|---|
| `clock_offset_ms` | integer | Yes | Offset against the PC clock. **DIAGNOSTIC ONLY — never applied retroactively to already-recorded times** (§11.4). *(spec-derived)* |
| `uptime_ms` | integer | Yes | Monotonic uptime, used as the durable basis for same-boot duration. *(spec-derived, §9.4)* |

**The clock offset is diagnostic only and is never used to rewrite stored event times.** Stored event times are **not** rewritten on a clock step (§11.4).

```json
{
  "protocol_version": "1.2.0",
  "type": "time_sync_reply",
  "message_id": "esp32-01:<boot_id>:10",
  "device_id": "esp32-01",
  "boot_id": "<boot_id>",
  "seq": 10,
  "ts_sent_ms": 0,
  "ts_sent_valid": 1,
  "payload": {
    "clock_offset_ms": 0,
    "uptime_ms": 0
  }
}
```

---

### 3.14 `config_set` — PC → ESP32

Carries calibration, polarity and hysteresis/debounce settings. **Authentication is not decided** and is listed in §8.

| Field | Type | Required | Notes |
|---|---|---|---|
| `config_kind` | string | Yes | Which configuration group is being set. *(PROPOSED: `"calibration"`, `"polarity"`, `"debounce"`)* |
| `request_id` | string | No | Correlates this request with its `config_result`. **Optional on read** so existing contract examples remain valid; when present it is **echoed unchanged** by `config_result`. *(PROPOSED: `"{device_id}:{boot_id}:{seq}"` of the request)* |
| `channel_id` | integer | No | Target active logical channel 1–34. Channels 1–32 are nozzle pressure (station-major, upper then lower per station); channel 33 is shared upper temperature; channel 34 is shared lower temperature (DR-51). Calibration is per active channel. |
| `conversion_mode` | string | No | **LINEAR** (two points) or **NON-LINEAR** (five points, piecewise-linear). Polynomial, scale/offset and equation-based (NTC) conversions are **DEFERRED**. *(spec-derived, DR-27)* |
| `points` | array | No | Calibration points in **ADC-input volts (0–5 V, after any divider)** (DR-30). Must be finite with distinct, ascending voltages. No calibration values are supplied by this contract. |
| `valid_window` | object | No | Optional per-channel valid-voltage window; default 0–5 V (DR-30). |
| `polarity` | string | No | Active level of station inputs, alarm output and reset input; configurable per input or globally — **which granularity is OPEN**. *(OPEN — DR-28)* |
| `hysteresis`, `debounce` | number | No | **D-C4 is APPROVED (DR-25.4):** hysteresis and debounce are **configurable** on the ESP32 settings page, and the approved **default is no delay and no hysteresis (immediate evaluation)**. **This contract states no numeric default value and no numeric range** — those remain an implementation choice to be recorded in the firmware, not here. Interaction with the undecided **DR-07-C3** remains **OPEN**. *(spec-derived, DR-25.4; interaction with DR-07-C3 OPEN)* |

**Validation on the ESP32 before saving:** reject empty, non-numeric, `NaN`, `Infinity`, wrong type, out-of-range, and any ordering violation. Invalid settings must never cause a divide-by-zero or an invalid output (§15.3).

```json
{
  "protocol_version": "1.2.0",
  "type": "config_set",
  "payload": {
    "config_kind": "<string>",
    "channel_id": 1,
    "conversion_mode": "<string>",
    "points": ["..."],
    "valid_window": "...",
    "polarity": "<string>",
    "hysteresis": 0,
    "debounce": 0
  }
}
```

---


### 3.15 `config_result` — ESP32 → PC

| Field | Type | Required | Notes |
|---|---|---|---|
| `request_id` | string | No | **Echoes the `request_id` of the originating `config_set`, unchanged.** Absent when the request carried none. *(PROPOSED)* |
| `config_id` | string | Yes | Correlates the result with its `config_set`. *(PROPOSED: `"{device_id}:{boot_id}:{seq}"` of the originating request)* |
| `accepted` | boolean | Yes | Whether the settings were accepted. *(PROPOSED: `true` or `false`)* |
| `rejected_fields` | array of string | Yes | Which fields failed validation. *(PROPOSED: list of field names)* |
| `rejection_reason` | string | No | **The rejection vocabulary is not defined in the specification and is not invented here.** *(OPEN)* |

```json
{
  "protocol_version": "1.2.0",
  "type": "config_result",
  "message_id": "esp32-01:<boot_id>:11",
  "device_id": "esp32-01",
  "boot_id": "<boot_id>",
  "seq": 11,
  "ts_sent_ms": 0,
  "ts_sent_valid": 1,
  "payload": {
    "config_id": "esp32-01:<boot_id>:11",
    "accepted": false,
    "rejected_fields": ["..."],
    "rejection_reason": "<string>"
  }
}
```

---

### 3.16 `batch` — ESP32 → PC, transport wrapper

**A `batch` carries multiple durable records, each with its own `record_id`. The batch itself is a transport wrapper and has no `record_id` of its own.**

Each contained record is one of `cycle_summary`, `alarm_event`, `system_event`, `settings_change`, `interrupted_cycle`, `data_loss` or `raw_voltage_record`, complete with its own envelope fields — including its own `record_id`, `boot_id` and `seq`.

Each element of `records` is a full message object with its own envelope (`protocol_version`, `type`, `message_id`, `device_id`, `boot_id`, `seq`, `record_id`, `ts_sent_ms`, `ts_sent_valid`, `payload`) — **never a bare payload.** In particular, each nested record carries its **own `message_id`**, distinct from the batch's outer `message_id`.

| Field | Type | Required | Notes |
|---|---|---|---|
| `records` | array of object | Yes | The durable records. **Each element carries its own `record_id`.** *(spec-derived, §12.2)* |
| `record_count` | integer | Yes | Number of contained records. *(PROPOSED: non-negative integer)* |
| `has_more` | boolean | Yes | Whether further records are queued for later batches. *(PROPOSED: `true` or `false`)* |
| `record_id` | — | **No** | **The batch has no `record_id` of its own.** Deduplication operates on the contained records, never on the wrapper. *(spec-derived, §12.2)* |

```json
{
  "protocol_version": "1.2.0",
  "type": "batch",
  "message_id": "esp32-01:<boot_id>:12",
  "device_id": "esp32-01",
  "boot_id": "<boot_id>",
  "seq": 12,
  "ts_sent_ms": 0,
  "ts_sent_valid": 1,
  "payload": {
    "records": [
      {
        "protocol_version": "1.2.0",
        "type": "cycle_summary",
        "message_id": "esp32-01:<boot_id>:13",
        "device_id": "esp32-01",
        "boot_id": "<boot_id>",
        "seq": 13,
        "record_seq": 8,
        "record_id": "esp32-01:<boot_id>:8",
        "ts_sent_ms": 0,
        "ts_sent_valid": 1,
        "payload": {
          "station_id": 1,
          "nozzles": ["..."],
          "cycle_start_ms": 0,
          "start_time_valid": 1,
          "cycle_end_ms": 0,
          "end_time_valid": 1,
          "duration_ms": 0,
          "duration_basis": "calendar",
          "faulted_channel_count": 0,
          "fault_transition_count": null,
          "valid_samples_pressure_both_nozzles": null,
          "valid_samples_temperature_both_sides": null
        }
      }
    ],
    "record_count": 1,
    "has_more": false
  }
}
```

---

### 3.17 `ack` — PC → ESP32

Sent by the PC **only after** the record is committed to SQLite (§12.2). Uses the PC envelope defined in §3.1.

| Field | Type | Required | Notes |
|---|---|---|---|
| `acked_record_id` | string | One of the two | Acknowledges a **single** `record_id`. Used when a `batch` carried exactly one record, or when only one record is being acknowledged. **Never present together with `acked_record_ids`.** *(spec-derived, §12.2)* |
| `acked_record_ids` | array of string | One of the two | Acknowledges **every** `record_id` contained in a `batch`, by array. Used for batch replies. **Never present together with `acked_record_id`.** Exactly one of the two fields is present on any `ack`. *(PROPOSED)* |
| `acked_message_id` | string | No | Transport-level correlation of the specific message. *(PROPOSED: `"{device_id}:{boot_id}:{seq}"` of the acknowledged message)* |
| `committed` | boolean | Yes | Whether the commit succeeded; a failed write is **never** acknowledged as accepted (§12.3). *(spec-derived, §12.3)* |

**Exactly one of `acked_record_id` / `acked_record_ids` is present on every `ack`.** A `batch` carrying N records is answered by a single `ack` with `acked_record_ids` of length N — **not** by N separate `ack` messages.

```json
{
  "protocol_version": "1.2.0",
  "type": "ack",
  "pc_id": "pc-01",
  "pc_seq": 0,
  "ts_sent_ms": 0,
  "ts_sent_valid": 1,
  "payload": {
    "acked_record_id": "<record_id>",
    "acked_message_id": "<string>",
    "committed": true
  }
}
```

---

### 3.18 `nack` — PC → ESP32

Uses the PC envelope defined in §3.1.

| Field | Type | Required | Notes |
|---|---|---|---|
| `nacked_record_id` | string | Yes | The `record_id` being rejected. *(spec-derived, §12.1)* |
| `nacked_message_id` | string | No | Transport-level correlation. *(PROPOSED: `"{device_id}:{boot_id}:{seq}"` of the rejected message)* |
| `reason` | string | Yes | Rejection reason. **The reason vocabulary is not defined in the specification and is not invented here.** *(OPEN)* |
| `retryable` | boolean | Yes | Whether the ESP32 may retry. *(PROPOSED: `true` or `false`)* |

```json
{
  "protocol_version": "1.2.0",
  "type": "nack",
  "pc_id": "pc-01",
  "pc_seq": 0,
  "ts_sent_ms": 0,
  "ts_sent_valid": 1,
  "payload": {
    "nacked_record_id": "<record_id>",
    "nacked_message_id": "<string>",
    "reason": "<string>",
    "retryable": false
  }
}
```

---

### 3.19 `reset_command` — PC → ESP32, non-durable

**Added in v1.1.0 (DR-34).** Raised by the GUI **"Reset Alarm"** and **"Reset Warning"** buttons. The physical reset input (PCF8574T pin 21, DR-33) produces the same software behaviour as `target = "all"` — physical reset and alarm are shared hardware, so the GUI supplies the software alarm/warning indicators.

**This message is not acknowledged by an `ack`. A `reset_result` message is the response — it carries `accepted` and the post-reset state.**

Non-durable: no `record_id`, no `ack`.

| Field | Type | Required | Notes |
|---|---|---|---|
| `target` | string | Yes | Exactly `"alarm"`, `"warning"` or `"all"`. *(PROPOSED: one of those three)* |
| `request_id` | string | No | Echoed unchanged by `reset_result`. Absent when the caller supplies none. *(PROPOSED: `"{pc_id}:{seq}"` of the request)* |

**Rejected alternative:** reusing `device_id` for the PC role. Rejected because §3.1 defines `device_id` as *"Fixed identifier of the single ESP32"*. A separate `pc_id` keeps that definition intact while `device_id` continues to name the addressed ESP32.

**Rejected alternative:** no `record_id` — a reset is an immediate action, not a durable history record. *(PROPOSED)*

**OPEN:** the PC-originated envelope is now resolved — see §3.1.

```json
{
  "protocol_version": "1.2.0",
  "type": "reset_command",
  "pc_id": "pc-01",
  "pc_seq": 0,
  "ts_sent_ms": 0,
  "ts_sent_valid": 1,
  "payload": {
    "target": "all",
    "request_id": "pc-01:<seq>"
  }
}
```

---

### 3.20 `reset_result` — ESP32 → PC, non-durable

**Added in v1.1.0 (DR-34).** Answers `reset_command`. Non-durable: no `record_id`, no `ack`.

| Field | Type | Required | Notes |
|---|---|---|---|
| `request_id` | string | No | Echoed unchanged from `reset_command`. Absent when the request carried none. *(PROPOSED)* |
| `accepted` | boolean | Yes | Whether the reset was applied. *(PROPOSED: `true` or `false`)* |
| `alarm_state` | string | Yes | Post-reset state: `"inactive"` or `"active"`. *(spec-derived, §3.4)* |
| `warning_state` | string | Yes | Post-reset state: `"inactive"`, `"active"` or `"acknowledged"`. *(spec-derived, §3.4)* |

```json
{
  "protocol_version": "1.2.0",
  "type": "reset_result",
  "message_id": "esp32-01:<boot_id>:15",
  "device_id": "esp32-01",
  "boot_id": "<boot_id>",
  "seq": 15,
  "ts_sent_ms": 0,
  "ts_sent_valid": 1,
  "payload": {
    "request_id": "pc-01:<seq>",
    "accepted": true,
    "alarm_state": "inactive",
    "warning_state": "inactive"
  }
}
```

---


## 4. Reliability rules (structure only — values OPEN)

The **structure** of each rule is established by the specification. **No numeric value is chosen here.**

| Rule | Structure | Values | Source / status |
|---|---|---|---|
| In-flight batches | **One unacknowledged batch in flight** at a time | *(PROPOSED)* | Proposed here; **not** a specification requirement |
| Retransmit on reconnect | Unacknowledged durable records are retransmitted after reconnect | **established** | §12.2, ARC-05 |
| Retry limit | Maximum retransmission attempts per record | **OPEN** | Not decided |
| Timeout | Wait before a retransmission is considered due | **OPEN** | Not decided |
| Backoff | Wait strategy between retries | **OPEN** | ARC-05 establishes backoff exists; parameters **OPEN** |
| Duplicate handling | **Idempotent by `record_id`** — a replay must not create a second row | **established** | §12.2 |
| Commit-before-ACK | The PC **commits to SQLite in a transaction, then sends `ack`**; it never acknowledges before commit | **established** | §12.2 |
| Delete-after-ACK | The ESP32 **deletes a record only after a valid matching `ack`** | **established** | §12.2, §12.3 |

**Additional established constraints, restated unchanged:**

1. A record is eligible for acknowledged transmission **only after a durable write** (§12.3).
2. **A failed durable write must never be represented as successfully accepted** (§12.3).
3. `live_state` requires **no** historical record and **no** individual acknowledgement (§12.2).
4. **No per-second historical ADC records** (§12.3).
5. Measurement and alarm logic must keep working **without the PC** (§2.5, ARC-06); buffering parameters are **OPEN**.
6. **Every journal loss is counted and visibly surfaced; no silent discard** (§13.2 PER-05, DR-25.8).

---

## 5. Time rules

These rules restate the specification. They are **not** changed by this draft.

| Rule | Statement | Source / status |
|---|---|---|
| Timezone | All timestamps are **UTC milliseconds**. | established |
| No fabrication | A timestamp is **never invented**. When the ESP32 cannot vouch for a moment, `event_time` is `NULL` and `event_time_valid` is `0`. | §11.3 |
| Validity invariant | `event_time IS NULL ⇔ event_time_valid = 0`. | §11.3 |
| PC receive time | **`pc_received_ms` never replaces `event_time`.** It never appears in an event-time column. | AC-05, §11.5 |
| Time authority | **The PC is the sole time reference. There is no hardware RTC.** | **DR-17** (D-D7 approved) |
| Offset handling | `clock_offset_ms` is **diagnostic only** and is **never applied retroactively** to already-recorded times. | §11.4 |
| Clock steps | A backward step must **never** produce a negative duration; stored event times are **not** rewritten. | §11.4, CS-01 Policy B |
| Boot scoping | Uptime reasoning is scoped by `boot_id`; `uptime_same_boot` is only valid within one boot. | §9.4 |
| Duration basis | `duration_basis` accepts **only** `'null'`, `'calendar'`, `'uptime_same_boot'`, with the bidirectional invariant `duration_ms IS NULL ⇔ duration_basis = 'null'`. | **DR-03**, **DR-03b** |

**The deprecated spellings `time` and `time_valid` must never appear as a field name.** They denote `event_time` and `event_time_valid` respectively (§11.6).

---

## 6. Versioning and validation

| Topic | Rule | Source / status |
|---|---|---|
| Unknown **major** version | A message with an unknown major `protocol_version` is rejected with a logged `nack` and **causes no state change**. | §12.1 — **established** |
| Unknown **minor** version | Exact handling is not decided. | **OPEN** |
| Version value | Current contract version is `1.2.0` (DR-51). | **RESOLVED** |
| Type and value validation | Reject **empty**, **non-numeric**, `NaN`, **`Infinity`**, wrong type, out-of-range values and invalid ordering. | §15.3 — **established** |
| Calibration points | Points must be finite with distinct, ascending voltages in **ADC-input volts (0–5 V)**. | DR-27, DR-30 — **established** |
| Division safety | Invalid settings must never cause a divide-by-zero or an invalid output. | §15.3 — **established** |
| Invalid settings | Invalid settings must never be saved. | §15.3 — **established** |

**Corrupt or unparseable message handling is OPEN** and is listed in §8.

---


## 7. Traceability

| Item | Spec section | Decision ID |
|---|---|---|
| `hello` | — (not in §12.1) | `[proposed addition]` |
| `live_state` | §12.1 | `[spec §12.1]` |
| `cycle_summary` | §12.1 | `[spec §12.1]` |
| `alarm_event` | §12.1 | `[spec §12.1]`; D-C1/2/3/5 = DR-25.1–.3, DR-25.5 |
| `system_event` | §12.1 | `[spec §12.1]` |
| `settings_change` | §12.1, §15.3 | `[spec §12.1]`; D-D12, DR-22 |
| `interrupted_cycle` | §9.5 | `[proposed addition]`; D-D2 direction only = DR-25.7 |
| `data_loss` | §13.2 PER-05, §12.5 | `[proposed addition]`; DR-25.8, D-D9 Option C |
| `raw_voltage_record` | §4.2, §6.3 | `[proposed addition]`; DR-04A, DR-25.9 |
| `time_sync` | §11.4 | `[proposed addition]`; D-D7 = DR-17 |
| `time_sync_reply` | §11.4, §9.4 | `[proposed addition]`; D-D7 = DR-17 |
| `config_set` | §15.3, §6.2 | `[proposed addition]`; DR-27, DR-28, DR-25.4 |
| `config_result` | §15.3 | `[proposed addition]` |
| `batch` | §12.2 | `[proposed addition]` |
| `ack` | §12.1, §12.2 | `[spec §12.1]` |
| `nack` | §12.1 | `[spec §12.1]` |
| Envelope — `boot_id` | §11.6 | canonical name (spec-derived) |
| Envelope — `record_id` | §12.2 | deduplication key (spec-derived) |
| Envelope — `protocol_version`, `message_id`, `device_id`, `seq`, `ts_sent_ms`, `ts_sent_valid` | — | PROPOSED / OPEN |
| Envelope — PC-originated message fields | §3.1, §3.17, §3.18, §3.19 | **RESOLVED v1.1.1 (Decision Round E): `pc_id`, `pc_seq`, `ts_sent_ms`, `ts_sent_valid`; no `boot_id` / `device_id` / `seq` / `message_id`** |
| Envelope — deprecated aliases forbidden | §11.6 | canonical naming (spec-derived) |
| One batch in flight | — | PROPOSED |
| Retransmit on reconnect | §12.2, ARC-05 | established |
| Retry limit / timeout / backoff | ARC-05 | **OPEN** |
| Duplicate handling — idempotent by `record_id` | §12.2 | established |
| Commit-before-ACK | §12.2 | established |
| Delete-after-ACK | §12.2, §12.3 | established |
| Durable-write-before-transmit | §12.3 | established |
| UTC milliseconds | §11.3 | established |
| No fabricated timestamps | §11.3 | established |
| `event_time` / `event_time_valid` invariant | §11.3 | established |
| `pc_received_ms` never replaces `event_time` | §11.5, AC-05 | established |
| PC is sole time reference | §11.4 | **DR-17** |
| `clock_offset_ms` diagnostic only | §11.4 | established |
| No negative duration on backward step | §11.4, §9.4 | CS-01 Policy B |
| `duration_basis` value set | §9.4 | **DR-03**, **DR-03b** |
| Unknown major version → `nack`, no state change | §12.1 | established |
| `NaN` / `Infinity` / empty / wrong type rejected | §15.3 | established |
| Unknown minor version | — | **OPEN** |
| Per-channel calibration ownership | §6.2, §6.6 | **DR-27** (supersedes DR-08 Q1–Q3) |
| `faulted_channel_count` semantics | §7.1a | **DR-07-C2** |
| `invalid_channel_count_now` semantics | §7.1a | **DR-07-C1** |
| `fault_transition_count` = `NULL` | §7.4 | **DR-07-C3 OPEN** |
| Out-of-range is a validity condition + system event | §4.5, §6.5 | **DR-25.5** (D-C5) |
| Overwrite-oldest with counted loss | §12.5, §13.2 | **DR-25.8** |
| One raw-voltage record per `out_of_range` entry | §4.2 | **DR-25.9** |
| Polarity configuration | §5.1, §15.5 | **DR-28** |
| Settings authentication | §15.5 | **DR-22** |
| Pressure sample counter NULL-vs-0 | §6.2, §6.5 | **RESOLVED by DR-44** — `valid_samples_pressure` is always a non-negative integer, never `NULL`; no `pressure_conversion_configured` flag is added. |

---


## 8. Open questions

**None of these is decided by this draft. A default must not be invented.**

| # | Question | Status |
|---|---|---|
| 1 | Concrete `protocol_version` value to adopt. | **OPEN** |
| 2 | Handling of an unknown **minor** version. | **OPEN** |
| 3 | `nack` reason vocabulary. | **OPEN — DECISION REQUIRED** |
| 4 | Retry limit, timeout and backoff values. | **OPEN — DECISION REQUIRED** |
| 5 | PC → ESP32 configuration-channel authentication mechanism. | **OPEN — DECISION REQUIRED** |
| 6 | Credential storage mechanism (settings page uses username + password; storage is undecided). | **OPEN — DECISION REQUIRED** |
| 7 | Transport encryption. | **OPEN** |
| 8 | `clock_offset_ms` reporting cadence. | **OPEN** |
| 9 | Whether `interrupted_cycle` is a separate message or a `cycle_summary` with `status='interrupted'`. This draft proposes a **separate** message. | **OPEN** |
| 10 | Whether `data_loss` includes the `record_id`s of evicted records. This draft includes **none**. | **OPEN** |
| 11 | Whether `live_state` carries all 16 stations in one message or is split. | **OPEN — HW-02, HW-03** |
| 12 | Whether `batch` carries a `record_id` of its own. **This draft resolves it: it does not — it is a pure transport wrapper.** | **resolved — PROPOSED** |
| 13 | Whether `settings_change` is genuinely bidirectional or PC → ESP32 only. | **OPEN** |
| 14 | Content of the `hello` capability list, and whether the firmware version is trusted or must be signed. | **OPEN** |
| 15 | Corrupt or unparseable message handling. | **OPEN — DECISION REQUIRED** |
| 16 | Whether the overwrite counters become durable (D-D9 Option C) rather than volatile. | **OPEN** |
| 17 | `system_event` `event_code` vocabulary. | **OPEN** |
| 18 | Polarity configuration granularity: per input or global. | **OPEN — DR-28** |
| 19 | Whether hysteresis / debounce become configurable (D-C4 is defaults only) and how they interact with the undecided DR-07-C3. | **OPEN** |
| 20 | `raw_voltage_record` `sample_count` finalization (left open by DR-25.9). | **OPEN** |
| 21 | Transport address plan and DHCP behaviour. | **OPEN — D-B2** |
| 22 | Windows network, firewall and adapter configuration. | **OPEN — D-B3** |
| 23 | `config_result` rejection-reason vocabulary. | **OPEN** |
| 24 | **Envelope fields applicable to a PC-originated message** (`time_sync`, `config_set`, `ack`, `nack`, `reset_command`). The PC has no `boot_id` and no device-local sequence, so those envelope fields do not apply; correlation uses `pc_id` + `pc_seq`. | **RESOLVED in Contract v1.1.1 (Decision Round E) and retained unchanged in v1.2.0. The PC envelope is defined in §3.1 and shown in §3.17, §3.18, §3.19.** |
| 25 | Whether `valid_samples_pressure` may be `NULL` when pressure conversion is unconfigured. | **RESOLVED by DR-44 (2026-10-08):** always a non-negative integer; never `NULL`. |

---

## 9. Non-inference

* The message contract was originally approved on 2026-10-05 and is amended here to v1.2.0 under DR-51. The PC server, simulator, demo feed, history API, operator UI and firmware WebSocket/telemetry scaffolding use the revised topology. Firmware code also contains the 34-channel calibration model and legacy NVS migration path. Real ADC/MUX acquisition, physical sensor wiring and migration against a deployed legacy NVS image remain unverified.
* It remains **revisable by an explicit decision round**; nothing in it is frozen against future amendment.
* The gate (§21) also required the user's **explicit statement that Phase 2A is authorized**; that statement was given. **D-B4 is MET (0.6.0)**, but a met gate condition is **not** an authorization.
* It creates **no** SQL schema, **no** migration and **no** hardware dependency.
* **Phase 3 and all later phases remain NOT AUTHORIZED.**

---
## 10. Protocol test cases (names and intent only — no code)

The table below defines protocol acceptance cases. PC-side tests exist under `pc/tests/`; listing a case here does not claim that it passed in this revision. Firmware acquisition and hardware verification remain separate.

| # | Test case | Intent | Expected result |
|---|---|---|---|
| T-P01 | Round-trip of each message type | Send each of the 16 message types and confirm it parses and is accepted according to its field table. | Every type parses; no field violates its declared type or label. |
| T-P02 | Idempotent replay of a `batch` 100× | Replay the same batch containing the same `record_id`s one hundred times. | **Exactly one row per `record_id`** in SQLite; no duplicates. |
| T-P03 | Unknown protocol major version | Send a message with an unrecognised major `protocol_version`. | A logged `nack` is returned and **no state change occurs**. |
| T-P04 | `NaN` / `Infinity` rejection | Submit settings and payload values containing `NaN`, `Infinity`, empty strings and wrong types. | All are rejected; nothing is saved; no divide-by-zero and no invalid output. |
| T-P05 | Commit-before-ACK ordering | Terminate the PC between the SQLite commit and sending `ack`. | The record is **not** lost and **not** duplicated; it is retransmitted and acknowledged later. |
| T-P06 | Reconnect and retransmit | Drop the connection with unacknowledged durable records outstanding, then reconnect. | Unacknowledged records are retransmitted; no record is lost. |
| T-P07 | `time_sync` offset is diagnostic only | Deliver a `time_sync_reply` carrying a non-zero `clock_offset_ms`. | Already-recorded event times are **not** rewritten; no retroactive adjustment occurs. |
| T-P08 | `config_set` validation | Submit calibration points that are non-finite, duplicated, or not in ascending order. | Rejected by `config_result`; the stored settings are unchanged. |
| T-P09 | One raw-voltage record per `out_of_range` entry | Hold a channel in `out_of_range` across many samples, then leave the state. | **ONE** `raw_voltage_record` per entry into `out_of_range` — **never one per sample** (DR-25.9). |
| T-P10 | Delete-after-ACK | Send a valid `ack` for a durable record. | The ESP32 deletes the record only after the matching `ack`; an unmatched or invalid `ack` deletes nothing. |
| T-P11 | Deprecated aliases rejected | Send a payload using the deprecated spellings instead of the canonical §11.6 names. | Rejected; canonical names only are accepted. |
| T-P12 | `duration_basis` value set | Send a `duration_basis` outside `'null'`, `'calendar'`, `'uptime_same_boot'`. | Rejected; no fourth value is accepted. |
| T-P13 | `duration_ms` / `duration_basis` invariant | Send `duration_ms = null` with `duration_basis != 'null'`, and the reverse. | Both rejected — the **DR-03b** bidirectional invariant holds. |
| T-P14 | Invalid values are `NULL`, never `0` | Produce an out-of-range or unconfigured reading. | The value is `NULL`, **not** `0` and **not** clamped. |
| T-P15 | `fault_transition_count` remains `NULL` | Exercise a fault transition. | The field stays `NULL` in contract v1.2.0 until the separately proposed PCC-41 / Q17 changes are resolved; it is never represented as `0` when not computable. |
| T-P16 | `reset_command` `target` validation *(added v1.1.0, DR-34)* | Send `reset_command` with `target` = `"alarm"`, `"warning"`, `"all"`, then with `"bogus"` and with `target` omitted. | The three legal values are accepted; `"bogus"` and an omitted `target` are rejected. **No `ack` is sent** — `reset_result` is the response. |
| T-P17 | `reset_result` echoes and reports post-reset state *(added v1.1.0, DR-34)* | Send a `reset_command` carrying `request_id` and `pc_id`; send a second carrying neither. | The reply's `request_id` is echoed unchanged when present and absent when not; `accepted`, `alarm_state` and `warning_state` are always present, and `alarm_state` / `warning_state` are one of their permitted values. |
| T-P18 | DR-51 shared-temperature topology *(added v1.2.0)* | Send a v1.2.0 `hello` with 34 active channels and a `live_state` / `cycle_summary` containing pressure-only nozzle objects plus the shared upper/lower temperature pair. | The 34-channel shape is accepted; missing shared temperatures or temperature fields inside a current nozzle object are rejected. |
| T-P19 | Shared temperature event ownership *(added v1.2.0)* | Send alarm and raw-voltage events for logical channels 33 and 34. | Both channels are identified as global upper/lower temperature sensors with `station_id: null` and `nozzle_id: null`; logical IDs outside 1–34 are rejected. |

---

---

## 11. Phase 2A gap resolutions (PROPOSED — NOT APPROVED until implemented)

These six gaps were identified in v0.2.3 and are resolved **during Phase 2A**. Each resolution below is **PROPOSED — NOT APPROVED** until the corresponding code exists and is verified. Nothing here creates a SQL schema, a firmware behaviour, or a hardware dependency.

### 11.1 Gap 3 — `config_set` / `config_result` correlation — **PROPOSED**

`config_set` carries an **optional** `request_id`; `config_result` **echoes it unchanged**. Optional-on-read means the v0.2.3 examples remain valid and no existing consumer breaks.

| Field | Message | Required | Note |
|---|---|---|---|
| `request_id` | `config_set` | No | *(PROPOSED: `"{device_id}:{boot_id}:{seq}"` of the request)* |
| `request_id` | `config_result` | No | Echoed unchanged; absent when the request carried none. *(PROPOSED)* |

Rejected alternative: making `request_id` **mandatory**, which would invalidate the existing contract examples.

### 11.2 Gap 4 — hysteresis / debounce wording — **PROPOSED**

**DR-25.4 is APPROVED**: hysteresis and debounce are **configurable**; the default is **no delay, no hysteresis (immediate evaluation)**. The §3.14 wording was corrected accordingly.

**This contract states no numeric default value and no numeric range.** Interaction with the undecided **DR-07-C3** remains **OPEN**. No number was chosen.

### 11.3 Gap 5 — `live_state` mandatory field content — **PROPOSED**

The required-in-schema field set is fixed in §3.4: `event_time`, `event_time_valid`, `stations[].station_id`, `stations[].nozzles[].nozzle_id`, per-nozzle `raw_pressure_voltage` and `converted_pressure`, top-level `shared_temperatures.upper/lower` objects containing `raw_temperature_voltage`, `converted_temperature` and `channel_state`, `invalid_channel_count_now`, `volatile_loss_counter`, `data_loss_pending`, `journal_pressure_indicator`, `alarm_state` and `warning_state`.

The v1.2.0 nozzle and shared-temperature field placement is defined in §3.4. The `journal_pressure_indicator` threshold remains **OPEN — D-D6**.

### 11.4 Gap 6 — `record_seq` separate from `seq` — **PROPOSED**

`seq` increments **per message sent**. A new envelope field `record_seq` increments **once per durable record created** and is **not** incremented on retransmission.

* `message_id` = `{device_id}:{boot_id}:{seq}`
* `record_id` = `{device_id}:{boot_id}:{record_seq}`

**Consequence (intended):** on retransmission a record gets a **new `message_id`** but **the same `record_id`**. In every contract example carrying both, the two strings differ.

### 11.5 Gap 7 — `ack` batch semantics — **PROPOSED**

`ack` carries **exactly one** of:

| Field | Type | Use |
|---|---|---|
| `acked_record_id` | string | Single-record acknowledgement. |
| `acked_record_ids` | array of string | Batch acknowledgement — every `record_id` in the `batch`. |

**The two fields never appear together.** A `batch` carrying N records is answered by **one** `ack` with `acked_record_ids` of length N — not by N separate `ack` messages. Rejected alternative: replacing the singular field, which would break T-P05 and T-P10.

### 11.6 Gap 8 — pressure sample counter NULL-vs-0 — **RESOLVED BY DR-44**

DR-44 (2026-10-08) explicitly decides that `valid_samples_pressure` is always a non-negative integer, including when pressure conversion is unconfigured. It is never `NULL`. No `pressure_conversion_configured` flag is added. The D-D12 three-state NULL/zero semantics apply only to the two shared temperature channels.

The v1.2.0 server schema validates pressure sample counters as integers; no pressure NULL-vs-0 inference remains open.

### 11.7 Remaining open items

The `journal_pressure_indicator` threshold (D-D6), transport encryption, credential storage, PC→ESP32 config authentication, `nack` reason vocabulary, and retry/timeout/backoff values remain **OPEN** and are listed in §8. The v1.2.0 `live_state` data shape is defined in §3.4.

---

*End of document — TOUGHENING MACHINE Protocol / Message Contract v1.2.0 — APPROVED, amended 2026-11-28 under DR-51.*



