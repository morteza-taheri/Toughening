#!/usr/bin/env python3
"""Validate the separated RJ11 pressure / RJ45 PLC / KF300 return contract."""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MAP = ROOT / "hardware/design/STATION_CHANNEL_MAP.csv"
SPEC = ROOT / "hardware/design/PLC_INPUTS_SHEET_SPEC.md"
CONNECTORS = ROOT / "hardware/design/CONNECTORS_SHEET_SPEC.md"
SCHEDULE = ROOT / "hardware/design/PLC_INPUTS_CAPTURE_SCHEDULE.md"
BASELINE = ROOT / "hardware/kicad/REBUILD_BASELINE.md"

with MAP.open(newline="", encoding="utf-8") as stream:
    rows = list(csv.DictReader(stream))

assert len(rows) == 16, f"expected 16 station rows, got {len(rows)}"
assert [r["station"] for r in rows] == [f"ST{i:02d}" for i in range(1, 17)]
for i, row in enumerate(rows, 1):
    n = f"{i:02d}"
    assert row["connector"] == f"J_ST{n}", f"pressure jack mapping mismatch at ST{n}"
    assert row["plc_connector"] == ("J_PLC_A" if i <= 8 else "J_PLC_B"), f"PLC RJ45 mapping mismatch at ST{n}"
    assert row["plc_active_net"] == f"PLC_ST{n}_ACTIVE"
    assert row["plc_return_net"] == "PLC_RETURN_0V"
    assert row["status_mux_input"] == f"MUX_S_CH{n}"

spec = SPEC.read_text(encoding="utf-8")
connectors = CONNECTORS.read_text(encoding="utf-8")
schedule = SCHEDULE.read_text(encoding="utf-8")
baseline = BASELINE.read_text(encoding="utf-8")

for token in ("4.7 kΩ", "1206", "PC817", "GPIO27", "STATUS_MUX_COM", "PLC_RETURN_0V", "GND_LOGIC", "LOW = station active"):
    assert token.lower() in spec.lower(), f"PLC spec missing {token}"
for token in ("RJ11 6P4C", "RJ45", "KF300-2Pin", "PRESSURE_UPPER_ST", "PRESSURE_LOWER_ST", "+5V_SYS", "GND_SENSOR", "PLC_ST01_ACTIVE", "PLC_ST16_ACTIVE", "PLC_RETURN_0V"):
    assert token in connectors, f"connector spec missing {token}"
for token in ("PLC 24 V — NOT ETHERNET", "PLC_RETURN_0V", "GND_SENSOR", "GND_LOGIC"):
    assert token in connectors, f"connector safety/isolation requirement missing {token}"
for token in ("RJ11 6P4C", "20", "two RJ45 connectors", "KF300", "PLC_RETURN_0V"):
    assert token in baseline, f"rebuild baseline missing {token}"

assert "six-wire station interface" not in baseline.lower()
assert "6P6C station" not in baseline
assert "two RJ45 connectors" in baseline
assert "No PCB fabrication release" in schedule
for i in range(1, 17):
    n = f"{i:02d}"
    for token in (f"R_ST{n}", f"D_ST{n}", f"U_ST{n}", f"PLC_ST{n}_ACTIVE", f"MUX_S_CH{n}"):
        assert token in schedule, f"capture schedule missing {token}"
for token in ("30 V", "0.191 W", "0.25 W", "working-voltage rating", "ambient-temperature derating", "CTR"):
    assert token.lower() in schedule.lower(), f"PLC electrical envelope missing {token}"

print("PLC contract OK: 16 channels mapped to two RJ45 signal ports; PLC return is separate on KF300.")
print("Pressure station jacks remain RJ11 6P4C with four sensor-only conductors.")
print("PLC active-input and isolation requirements are present in the design specs.")
