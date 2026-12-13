# Calibration NVS, validation and channel-mapping audit

Date: 2026-12-12  
Branch: `hardware/complete-hierarchical-design`  
Audited commit: `2b3b914d9412e8139877a465a672a7635c31d8bc`

## Scope

This audit follows the pressure calibration path from the 34-channel public settings model through browser editing, HTTP validation, in-memory conversion and NVS persistence/migration. It also checks the boundary with protocol v1.2.0 and the PC tests.

No firmware, protocol, NVS layout, UI or schematic behavior was changed by this audit.

## Confirmed channel map

Firmware uses a station-major, upper-then-lower pressure map:

| Logical ID | Meaning |
|---:|---|
| 1–2 | Station 1, upper then lower |
| 3–4 | Station 2, upper then lower |
| … | … |
| 31–32 | Station 16, upper then lower |
| 33 | Shared upper DS18B20 |
| 34 | Shared lower DS18B20 |

The formula in `pressureChannelId()` is `(stationId - 1) * 2 + nozzleId`. The browser calibration list uses the same channel IDs supplied by `GET /api/settings`. Only IDs 1–32 accept pressure calibration; IDs 33–34 are displayed as direct digital temperature channels and cannot be calibrated through this pressure-voltage model.

The 64-channel legacy NVS layout is documented as P1,T1,P2,T2 per station. Migration selects legacy pressure slots 1 and 3 within each station and maps them into the 32 pressure slots. Legacy per-station temperature calibrations are intentionally discarded because the new topology has only two shared DS18B20 sensors.

## Validation findings

### Confirmed safeguards

- Modes are limited to unconfigured, linear (exactly 2 points) and nonlinear (exactly 5 points).
- Point voltage and converted value must be finite.
- Voltage points must lie in 0–5 V and be strictly ascending; duplicate or descending voltages are rejected.
- Valid window must be finite, inside 0–5 V and have minimum less than maximum.
- HTTP settings updates are validated against a candidate copy before replacing live settings.
- The server rejects attempts to configure logical channels 33 or 34 as analog pressure calibration.
- The browser math and firmware conversion both use piecewise-linear interpolation with linear extrapolation along the first/last segment when the input is outside the point span but inside the valid window.
- Calibration copy is restricted to pressure channels; digital temperature channels are explicitly rejected.
- NVS load sanitizes each pressure calibration and resets invalid records to an unconfigured 0–5 V window.

### Gaps and edge cases to close

1. **Calibration values have no physical bounds.** The server and NVS sanity checks require `value` to be finite but impose no approved pressure range, sign rule, or unit constraint. This may be intentional for future engineering units, but it means finite yet physically nonsensical values are accepted. Do not invent a range; record and approve the pressure unit and allowed output domain before adding limits.
2. **Calibration points need not lie inside the valid window.** Both browser and firmware deliberately support endpoint extrapolation. This is internally consistent, but the UI should make the extrapolated interval conspicuous and the engineering owner must approve how far extrapolation may extend. No arbitrary restriction is introduced here.
3. **The valid-window array accepts extra elements.** Firmware reads the first two entries and does not reject an array with more than two. A strict schema should require exactly two numeric entries.
4. **Duplicate channel IDs in one settings patch are not rejected.** Iteration applies each valid record in order, so the last occurrence silently wins. Reject duplicate IDs to make requests deterministic and easier to audit.
5. **A calibration patch with a missing or non-array `channels` member can become a successful no-op.** The object is recognized, but the empty array iteration produces no validation error. Require a present, non-empty array when `calibration` is supplied.
6. **The NVS version marker is a structure size, not a semantic schema version.** `cal_ver` stores `sizeof(CalibrationChannel)`; migration/load also relies on that size and raw struct bytes. Compiler ABI, alignment, packing or future field changes can make this fragile. A future NVS revision should use an explicit schema version and a field-by-field serialized representation or a carefully specified fixed-width record. This requires a migration plan and must not be changed in this audit.
7. **Persistence is not transactionally atomic.** `settingsSave()` writes multiple NVS keys sequentially. In the settings POST path, the candidate is assigned to live RAM before `settingsSave()` completes. If a write fails, the API returns storage_error but the current boot may continue using the changed RAM settings while NVS contains old or partially updated data. The copy endpoint has the same RAM-before-persistence pattern. A future fix should persist/verify first and publish the candidate to live RAM only after durable success, with an explicit strategy for multi-key consistency.
8. **No direct migration regression test was found.** The legacy mapping is clear in source, but there is no demonstrated automated test that seeds all 64 legacy records with unique values, migrates, reboots/reloads and verifies all 32 pressure records, including station 1 and station 16 boundaries. The same is true for interrupted/failed migration writes.
9. **PC protocol tests explicitly skip calibration configuration.** T-P08 is skipped because PC-originated `config_set`/server-side config flow is deferred. This is consistent with firmware rejecting remote `config_set`; it must not be reported as end-to-end PC-to-ESP32 calibration support.

## Cross-layer voltage meaning

The calibration browser obtains the live pressure voltage from the ESP32 browser state. Firmware's `raw_pressure_voltage` is the reconstructed sensor-side estimate after `reconstructMuxVoltage()`, not the physical ADC-pin voltage. Protocol v1.2.0 currently describes calibration points as “ADC-input volts (0–5 V, after any divider)”. This is the already-tracked H18 ambiguity. It remains a release blocker and must be resolved before interpreting stored calibration points or telemetry as traceable physical volts.

## Required regression suite before release

1. Unit-test channel mapping for all 32 pressure channels, especially IDs 1, 2, 31 and 32; verify 33/34 remain shared digital temperatures.
2. Validate linear 2-point and nonlinear 5-point conversion at every calibration knot, between knots, and at both valid-window boundaries.
3. Verify first/last-segment extrapolation matches between browser JavaScript and firmware C++.
4. Reject NaN, infinity, wrong JSON types, out-of-range voltage, duplicate/descending voltage, wrong point count, malformed valid-window arrays, duplicate channel IDs and missing/empty calibration channel arrays.
5. Seed a legacy 64-record NVS blob with unique values per slot; migrate; verify exactly the 32 pressure records map from old slots 1/3, 5/7, …, 61/63 and all digital temperature records remain unconfigured.
6. Verify current-layout save → reboot → load preserves every float and mode for all 32 channels.
7. Inject write/read failures during save and migration; ensure API error, live state and durable NVS state cannot diverge silently.
8. Verify the PC calibration UI and ESP32 local UI agree on channel IDs, units and voltage coordinate after H18 is resolved. Keep remote `config_set` tests skipped until that feature is actually implemented and authenticated.

## Disposition

- Channel mapping and the current 64-to-34 migration selection are source-consistent.
- Browser and firmware interpolation/extrapolation rules are aligned.
- Validation and persistence edge cases above need automated regression coverage and selected hardening.
- No production calibration, sensor transfer curve, pressure unit range, voltage-domain reinterpretation, protocol update or NVS migration change is approved by this audit.
- Keep the hardware release blocked by H18 and the additional H19 items until the voltage coordinate, pressure output unit/range and persistence guarantees are decided and tested.
