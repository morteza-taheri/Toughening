#!/usr/bin/env python3
"""Check the frozen PLC optocoupler interface against the station harness map.

This is a design-contract check, not a schematic ERC substitute. It deliberately
does not infer connector contact numbers, footprints, or unapproved component
values beyond those already frozen in PLC_INPUTS_SHEET_SPEC.md.
"""
import csv
from pathlib import Path

MAP = Path("hardware/design/STATION_CHANNEL_MAP.csv")
SPEC = Path("hardware/design/PLC_INPUTS_SHEET_SPEC.md")
CONNECTORS = Path("hardware/design/CONNECTORS_SHEET_SPEC.md")
SCHEDULE = Path("hardware/design/PLC_INPUTS_CAPTURE_SCHEDULE.md")
BASELINE = Path("hardware/design/HARDWARE_BASELINE.md")

with MAP.open(newline="", encoding="utf-8") as stream:
    rows = list(csv.DictReader(stream))

assert len(rows) == 16, f"expected 16 PLC channels, got {len(rows)}"
assert [r["station"] for r in rows] == [f"ST{i:02d}" for i in range(1, 17)]

for i, row in enumerate(rows, 1):
    n = f"{i:02d}"
    assert row["connector"] == f"J_ST{n}"
    assert row["plc_active_net"] == f"PLC_ST{n}_ACTIVE"
    assert row["plc_return_net"] == "PLC_RETURN_0V"
    assert row["status_mux_input"] == f"MUX_S_CH{n}"

spec = SPEC.read_text(encoding="utf-8")
connector_spec = CONNECTORS.read_text(encoding="utf-8")
schedule = SCHEDULE.read_text(encoding="utf-8")
baseline = BASELINE.read_text(encoding="utf-8")

# Guard the agreed electrical contract against accidental drift.
for token in ("4.7 kΩ", "1206", "PC817", "GPIO27", "SIG-S",
              "PLC_RETURN_0V", "GND_LOGIC", "LOW = station active"):
    assert token.lower() in spec.lower(), f"PLC input spec missing contract token: {token}"

for token in ("PRESSURE_UPPER_ST", "PRESSURE_LOWER_ST", "+5V_SYS",
              "GND_SENSOR", "PLC_ST", "PLC_RETURN_0V"):
    assert token in connector_spec, f"connector spec missing six-wire role: {token}"

assert "PLC_RETURN_0V" in spec and "GND_LOGIC" in spec

# The baseline must use the same six electrical roles as the canonical connector spec.
for token in ("PRESSURE_UPPER_STxx", "PRESSURE_LOWER_STxx", "+5V_SYS",
              "GND_SENSOR", "PLC_STxx_ACTIVE", "PLC_RETURN_0V"):
    assert token in baseline, f"hardware baseline missing connector role: {token}"
for legacy in ("+5V_SENSOR", "PLC_ACTIVE_24V", "| 1 |", "| 2 |", "| 3 |", "| 4 |", "| 5 |", "| 6 |"):
    assert legacy not in baseline, f"legacy/provisional physical pin assignment remains in baseline: {legacy}"
assert "physical contact numbering is intentionally unresolved" in baseline.lower()
assert "PLC_ST01_ACTIVE … PLC_ST16_ACTIVE" in spec, "PLC spec must use canonical ACTIVE net names"
assert "PLC_ST01_OUT" not in spec, "legacy PLC_STxx_OUT naming must not return"

# Ensure the capture schedule covers all 16 unique channel reference/net groups.
for i in range(1, 17):
    n = f"{i:02d}"
    for token in (f"R_ST{n}", f"D_ST{n}", f"U_ST{n}",
                  f"PLC_ST{n}_ACTIVE", f"MUX_S_CH{n}"):
        assert token in schedule, f"PLC capture schedule missing {token}"
assert "R_PULL_STATUS" in schedule and "GPIO27" in schedule
assert "No PCB fabrication release" in schedule

# Guard the conservative 30 V resistor stress calculation against accidental removal.
for token in ("30 V", "0.191 W", "0.25 W", "working-voltage rating",
              "ambient-temperature derating", "CTR"):
    assert token.lower() in schedule.lower(), f"PLC electrical envelope missing {token}"
assert "PLC_RETURN_0V" in connector_spec and "GND_SENSOR" in connector_spec
print("PLC input contract OK: 16 isolated active inputs mapped to MUX_S_CH01..16.")
print("Six-wire harness roles and isolated PLC return are present in design specs.")
print("PLC capture schedule covers all 16 channel blocks and the common SIG-S pull-up.")
