#!/usr/bin/env python3
"""Cross-check the exported KiCad netlist against the physical station/MUX map."""
from __future__ import annotations

import csv
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CSV_PATH = ROOT / "hardware/design/STATION_CHANNEL_MAP.csv"
NETLIST_PATH = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "output/kicad/Toughening.net"


def fail(message: str) -> None:
    raise SystemExit(f"FAIL: {message}")


root = ET.parse(NETLIST_PATH).getroot()
node_net: dict[tuple[str, str], str] = {}
for net in root.findall(".//nets/net"):
    name = net.get("name", "")
    for node in net.findall("node"):
        node_net[(node.get("ref", ""), node.get("pin", ""))] = name


def net(ref: str, pin: int | str) -> str:
    key = (ref, str(pin))
    if key not in node_net:
        fail(f"missing netlist node {ref}.{pin}")
    return node_net[key]


def same(label: str, *names: str) -> None:
    if len(set(names)) != 1:
        fail(f"{label}: expected same net, got {names}")


with CSV_PATH.open(newline="", encoding="utf-8") as stream:
    rows = list(csv.DictReader(stream))
if len(rows) != 16:
    fail(f"expected 16 station rows, got {len(rows)}")

for station, row in enumerate(rows, start=1):
    bank = "MUT1" if station <= 8 else "MUT2"
    local_channel = ((station - 1) % 8) * 2
    upper_resistor = 5 + (station - 1) * 2
    lower_resistor = upper_resistor + 1

    expected_upper = local_channel
    expected_lower = local_channel + 1
    expected_adc = 34 if bank == "MUT1" else 35

    if row["station"] != f"ST{station:02d}":
        fail(f"CSV station ordering at ST{station}")
    if row["pressure_mux_device"] != bank:
        fail(f"CSV pressure MUX bank at ST{station}")
    if int(row["upper_pressure_channel"]) != expected_upper:
        fail(f"CSV upper channel at ST{station}")
    if int(row["lower_pressure_channel"]) != expected_lower:
        fail(f"CSV lower channel at ST{station}")
    if int(row["pressure_adc_gpio"]) != expected_adc:
        fail(f"CSV ADC bank at ST{station}")
    if int(row["status_mux_channel"]) != station - 1:
        fail(f"CSV status channel at ST{station}")

    # Connector pin 2 is upper pressure; pin 4 is lower pressure.
    same(f"ST{station} upper connector-to-series resistor",
         net(f"ST{station}", 2), net(f"R{upper_resistor}", 2))
    same(f"ST{station} upper resistor-to-MUX",
         net(f"R{upper_resistor}", 1), net(bank, expected_upper + 1))
    same(f"ST{station} lower connector-to-series resistor",
         net(f"ST{station}", 4), net(f"R{lower_resistor}", 2))
    same(f"ST{station} lower resistor-to-MUX",
         net(f"R{lower_resistor}", 1), net(bank, expected_lower + 1))

    # Each station's PLC-active optocoupler feeds the same-index channel on MUT3.
    status_net = f"/DIN{station}"
    if net("MUT3", station) != status_net:
        fail(f"ST{station} status MUX channel is {net('MUT3', station)}, expected {status_net}")
    same(f"ST{station} PLC optocoupler-to-MUT3",
         net("MUT3", station), net(f"O{station}", 4))

    if net(f"ST{station}", 1) != "/+5V":
        fail(f"ST{station} pin 1 must be +5V")
    if net(f"ST{station}", 3) != "/GND":
        fail(f"ST{station} pin 3 must be GND")

# Common-output paths and ESP32 input assignments.
same("MUT1 common output", net("MUT1", 24), net("MT1", 3))
same("MUT2 common output", net("MUT2", 24), net("MT2", 3))
same("MUT3 isolated status output", net("MUT3", 24), net("U4", 2))
if net("ESP32-DEVKITV1", "D34") != "/GPIO34":
    fail("GPIO34 must receive MUT1/MT1 pressure output")
if net("ESP32-DEVKITV1", "D35") != "/GPIO35":
    fail("GPIO35 must receive MUT2/MT2 pressure output")
if net("ESP32-DEVKITV1", "D27") != "/GPIO27":
    fail("GPIO27 must receive isolated MUT3 status output")

print("PASS: KiCad netlist matches ST1–ST16 four-wire pinout, alternating MUT1/MUT2")
print("      pressure channels, MUT3 status channels, and ESP32 ADC/status inputs.")
