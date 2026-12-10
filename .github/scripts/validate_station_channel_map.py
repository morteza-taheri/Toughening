#!/usr/bin/env python3
"""Validate the frozen 16-station / 32-pressure-channel capture map."""
import csv
from pathlib import Path

path = Path("hardware/design/STATION_CHANNEL_MAP.csv")
with path.open(newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

assert len(rows) == 16, f"expected 16 stations, found {len(rows)}"
expected = list(range(16))
channels = [int(row["mux_channel"]) for row in rows]
assert channels == expected, f"mux channels must be ordered 0..15, got {channels}"

for i, row in enumerate(rows, start=1):
    n = f"{i:02d}"
    ch = i - 1
    expected_fields = {
        "station": f"ST{n}",
        "connector": f"J_ST{n}",
        "upper_pressure_net": f"PRESSURE_UPPER_ST{n}",
        "lower_pressure_net": f"PRESSURE_LOWER_ST{n}",
        "pressure_mux_upper": f"U_MUX_UPPER.CH{ch}",
        "pressure_mux_lower": f"U_MUX_LOWER.CH{ch}",
        "plc_active_net": f"PLC_ST{n}_ACTIVE",
        "plc_return_net": "PLC_RETURN_0V",
        "status_mux_input": f"MUX_S_CH{n}",
    }
    for key, value in expected_fields.items():
        assert row[key] == value, (
            f"station {n}: {key} expected {value!r}, got {row[key]!r}"
        )

assert len({r["upper_pressure_net"] for r in rows}) == 16
assert len({r["lower_pressure_net"] for r in rows}) == 16
assert len({r["status_mux_input"] for r in rows}) == 16
print("Station channel map OK: 16 stations, 32 unique pressure nets, 3 aligned MUX banks.")
