# Firmware calibration regression-test gap analysis

Date: 2026-12-12  
Audited branch: `hardware/complete-hierarchical-design`  
Audited head: `544ed90017410f64b136c03497aef9242aedf368`

## Existing test coverage observed

- `firmware/tests/web_ui_contract.mjs` checks LED pin-list parity, static asset presence/cache headers, and the shared-temperature dashboard DOM contract.
- It does not execute the calibration math in `firmware/data/app.js`, parse the settings API, inspect NVS, or validate pressure channel IDs/migration.
- `pc/tests/test_protocol.py::test_tp08_config_set_validation` is explicitly skipped because the `config_set` payload schema and PC-originated message flow are deferred. Firmware also rejects `config_set` in this phase.
- No dedicated firmware host-unit-test target or NVS fake/adapter was found in the current tree.
- The PlatformIO configuration builds ESP32 environments but does not define a native host test environment.

## Additional concrete implementation observations

1. The legacy/current calibration blob discriminator checks both byte length and `cal_ver`, but `cal_ver` is the size of `CalibrationChannel`, not a semantic schema version. The blob is a raw array of native C++ structs containing floats; its compatibility therefore depends on ABI/layout/float representation as well as count.
2. Legacy migration writes the new `cal_blob`, then writes `cal_ver`, but the return value of the version-marker write is ignored. A failed marker write can leave a new-size blob paired with the old/default marker. The next boot then treats the blob as a layout mismatch and resets calibration.
3. Migration logs “defaults retained” when the new blob write is short, but it does not explicitly restore or verify the old blob/marker pair. The original legacy blob may remain intact if the NVS put operation fails atomically, but that behavior is not asserted by this code and must be tested on the actual Preferences/NVS implementation.
4. `settingsSave()` writes many independent keys and the calibration blob sequentially, accumulating a boolean result. There is no commit marker, shadow namespace, rollback journal or read-back verification. A failure can leave mixed-generation settings in NVS.
5. `handleSettingsPost()` assigns the candidate to live `settings` before calling `settingsSave()`; a failure returns HTTP 500 but leaves the candidate in RAM for the current boot. `handleCalibrationCopy()` mutates target channels before save and has the same RAM-versus-durable-state discrepancy. This is a confirmed control-flow property; actual flash failure behavior needs fault injection to characterize.
6. The recursive state mutex makes nested `settingsSave()` locking legal in the currently inspected call sites. This audit did not identify a mutex deadlock in the POST/copy path.

## Recommended test architecture (no production changes made)

### Layer A — portable calibration core

Extract pure operations into a small header/source unit with no Arduino dependencies:
- calibration record validation;
- pressure and legacy channel ID mapping;
- interpolation/extrapolation;
- calibration blob encode/decode with explicit fixed-width fields.

Compile it in a native PlatformIO environment and test boundary/negative cases with Unity or the repository's existing test framework. Keep the browser JavaScript tests independent, then run shared golden vectors against both implementations.

### Layer B — storage adapter with fault injection

Wrap the Preferences operations used by calibration persistence behind a narrow interface. A fake implementation should be able to fail the Nth write, return short byte counts, return truncated blobs, or fail reads. Exercise:
- current blob save/reload;
- legacy 64→34 migration;
- failure writing the new blob;
- failure writing the schema/version marker after blob write;
- power-loss/reboot at every persistence step;
- invalid individual records in otherwise valid blobs.

The desired invariant is: after reboot, the device loads either the complete old calibration set or the complete new calibration set, never a mixed set or silent reset. If that invariant cannot be guaranteed by the Preferences API's transaction semantics, use a two-slot/journal scheme with generation + checksum and a final validity marker.

### Layer C — HTTP/API validation

Add request-level tests for missing/non-array/empty `calibration.channels`, duplicate IDs, IDs 0/33/34/35, malformed `valid_window` lengths/types, wrong point counts, NaN/Infinity, duplicate/descending voltages, and a valid sparse update that preserves untouched channels.

### Layer D — end-to-end hardware-in-loop

On an ESP32, seed a known calibration set, save it, reboot, retrieve `GET /api/settings`, and compare every channel/float. Repeat with legacy seed data and power interruption at controlled points. Confirm actual flash/NVS behavior, not just a host mock.

## Recommended implementation order

1. Add portable tests around the current mapping and math without changing semantics.
2. Add request validation hardening (strict array length, required non-empty channels, unique IDs) with API regression tests.
3. Design a versioned, deterministic calibration record format and explicit migration before changing NVS representation.
4. Make settings updates durable-before-publish and define a transaction strategy for all related NVS keys; prove it with failure injection.
5. Only after H18 resolves the calibration voltage coordinate, add end-to-end physical voltage/pressure vectors and PC/ESP32 parity tests.

## Release status

This is a testability and failure-mode analysis, not a declaration that current calibration storage is corrupt. No production code or persisted data format was modified. The identified failure paths require targeted tests and a deliberate migration/transaction design before firmware hardening.
