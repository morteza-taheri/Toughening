#!/usr/bin/env python3
"""Validate the station-to-MUX map against the current KiCad 10 PCB contract."""
from __future__ import annotations

import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MAP = ROOT / "hardware/design/STATION_CHANNEL_MAP.csv"
HEADER = ROOT / "firmware/src/sensor_acquisition.h"
SOURCE = ROOT / "firmware/src/sensor_acquisition.cpp"
MAIN = ROOT / "firmware/src/main.cpp"
UI = ROOT / "firmware/data/settings.js"


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(f"FAIL: {message}")


with MAP.open(newline="", encoding="utf-8") as stream:
    rows = list(csv.DictReader(stream))

require(len(rows) == 16, f"expected 16 station rows, got {len(rows)}")
expected_fields = {
    "station", "connector", "pressure_mux_device",
    "upper_pressure_channel", "lower_pressure_channel", "pressure_adc_gpio",
    "status_mux_device", "status_mux_channel", "upper_sensor_pin",
    "lower_sensor_pin", "+5V_pin", "GND_pin",
}
require(set(rows[0]) == expected_fields, "station map columns do not match the PCB contract")

for index, row in enumerate(rows):
    station = index + 1
    bank = "MUT1" if station <= 8 else "MUT2"
    local = station - 1 if station <= 8 else station - 9
    upper = local * 2
    require(row["station"] == f"ST{station:02d}", f"row {index + 1}: station order")
    require(row["connector"] == f"ST{station}", f"ST{station}: connector reference")
    require(row["pressure_mux_device"] == bank, f"ST{station}: pressure MUX bank")
    require(int(row["upper_pressure_channel"]) == upper, f"ST{station}: upper channel")
    require(int(row["lower_pressure_channel"]) == upper + 1, f"ST{station}: lower channel")
    require(int(row["pressure_adc_gpio"]) == (34 if bank == "MUT1" else 35),
            f"ST{station}: pressure ADC GPIO")
    require(row["status_mux_device"] == "MUT3", f"ST{station}: status MUX")
    require(int(row["status_mux_channel"]) == index, f"ST{station}: status channel")
    require((int(row["upper_sensor_pin"]), int(row["lower_sensor_pin"])) == (2, 4),
            f"ST{station}: sensor connector signal pins")
    require((int(row["+5V_pin"]), int(row["GND_pin"])) == (1, 3),
            f"ST{station}: connector power pins")

header = HEADER.read_text(encoding="utf-8")
source = SOURCE.read_text(encoding="utf-8")
main = MAIN.read_text(encoding="utf-8")
ui = UI.read_text(encoding="utf-8")

require("TM_MUX_ADDR_GPIO[4] = {16, 17, 18, 19}" in header,
        "firmware address GPIOs must match PCB S0–S3 wiring")
require("TM_MUX_ADDR_ACTIVE_HIGH_MASK = 0x0BU" in header and
        "TM_MUX_ADDR_DISABLED_MASK = 0x04U" in header,
        "firmware must reflect active-HIGH S0/S1/S3 and unavailable S2/O22")
require("tmMuxAddressChannelReachable" in header and
        "if (pressureReachable)" in source and
        "stationStatusSampled" in source,
        "firmware must not publish readings from channels blocked by the O22/S2 fault")
require("TM_ADC_DISCARD_SAMPLES = 1U" in header and
        "(void)analogReadMilliVolts(pin)" in source,
        "ADC acquisition must discard the first conversion after MUX switching")
require("tmPressureMuxChannelForStation" in header and
        "((station % 8U) * 2U)" in header,
        "firmware pressure channel helper does not implement alternating upper/lower channels")
require("tmPressureAdcGpioForStation" in header and
        "station < 8U ? TM_PRESSURE_MUX1_ADC_GPIO : TM_PRESSURE_MUX2_ADC_GPIO" in header,
        "firmware pressure ADC bank selection does not match MUT1/MUT2")
require("tmStationStatusMuxChannel" in header and
        "return station;" in header,
        "firmware status MUX channel must equal the station index")
require("readAdcMilliVoltsAveraged(pressureAdc)" in source and
        "setMuxAddress(statusChannel)" in source,
        "acquisition must read both pressure channels from the selected bank and status from MUT3")
require(re.search(r"ALLOWED_LED_PINS\[\]\s*=\s*\{\s*2\s*\}", main) is not None,
        "firmware must allow only GPIO2 for the status LED")
require(re.search(r"const\s+LED_PINS\s*=\s*\[\s*2\s*\]", ui) is not None,
        "web settings must expose only GPIO2 for the status LED")

print("PASS: ST1–ST16 connector pins, MUT1/MUT2 pressure channels, MUT3 status channels,")
print("      firmware acquisition mapping, and GPIO2-only LED contract.")
