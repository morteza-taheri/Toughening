#!/usr/bin/env python3
"""Validate hierarchical MUX channel mapping and pressure divider connectivity."""
from __future__ import annotations

import sys
import xml.etree.ElementTree as ET
from pathlib import Path

path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("output/kicad/Toughening-Controller.net")
root = ET.parse(path).getroot()
pin_to_net: dict[tuple[str, str], str] = {}
net_nodes: dict[str, set[tuple[str, str]]] = {}
components = {c.get("ref", "") for c in root.findall(".//components/comp")}

for net in root.findall(".//nets/net"):
    name = net.get("name", "").lstrip("/")
    nodes = net_nodes.setdefault(name, set())
    for node in net.findall("node"):
        key = (node.get("ref", ""), node.get("pin", ""))
        pin_to_net[key] = name
        nodes.add(key)

failures: list[str] = []

def expect(ref: str, pin: int | str, net: str) -> None:
    actual = pin_to_net.get((ref, str(pin)))
    if actual != net:
        failures.append(f"{ref}.{pin}: expected {net}, got {actual or 'UNCONNECTED'}")

required = {
    "U_MUX_UPPER", "U_MUX_LOWER", "U_MUX_STATUS", "U_ESP32",
    "R_PRESS_UPPER_TOP", "R_PRESS_UPPER_BOTTOM",
    "R_PRESS_LOWER_TOP", "R_PRESS_LOWER_BOTTOM", "R_DS18B20_PULLUP", "R_GND_SENSOR_BOND",
}
missing = sorted(required - components)
if missing:
    failures.append(f"Missing hierarchical components: {missing}")

# TI CD74HC4067 pin numbers: COM=1, S0=10, S1=11, S2=14, S3=13,
# /E=15, GND=12, VCC=24. The three devices share address and enable.
for ref in ("U_MUX_UPPER", "U_MUX_LOWER", "U_MUX_STATUS"):
    for pin, net in ((10, "MUX_ADDR_S0"), (11, "MUX_ADDR_S1"),
                     (14, "MUX_ADDR_S2"), (13, "MUX_ADDR_S3"),
                     (15, "GND_LOGIC"), (12, "GND_LOGIC"), (24, "+5V_SYS")):
        expect(ref, pin, net)

# Input pin map from the TI datasheet, with I0 -> station 01 through I15 -> station 16.
input_pin = {0: 9, 1: 8, 2: 7, 3: 6, 4: 5, 5: 4, 6: 3, 7: 2,
             8: 23, 9: 22, 10: 21, 11: 20, 12: 19, 13: 18, 14: 17, 15: 16}
for channel, pin in input_pin.items():
    station = channel + 1
    suffix = f"{station:02d}"
    expect("U_MUX_UPPER", pin, f"PRESSURE_UPPER_ST{suffix}")
    expect("U_MUX_LOWER", pin, f"PRESSURE_LOWER_ST{suffix}")
    expect("U_MUX_STATUS", pin, f"MUX_S_CH{suffix}")

expect("U_MUX_UPPER", 1, "MUX_UPPER_OUT")
expect("U_MUX_LOWER", 1, "MUX_LOWER_OUT")
expect("U_MUX_STATUS", 1, "STATION_STATUS_SIG")

# Logical ESP32 interface pins; numbers 1..10 are schematic-only, not
# physical 30-pin DevKit header numbers.
for pin, net in ((1, "ESP32_GPIO16"), (2, "ESP32_GPIO17"),
                 (3, "ESP32_GPIO18"), (4, "ESP32_GPIO19"),
                 (5, "DS18B20_DATA"), (6, "STATION_STATUS_SIG"),
                 (7, "PRESSURE_UPPER_ADC"), (8, "PRESSURE_LOWER_ADC"),
                 (9, "+3V3_LOGIC"), (10, "GND_LOGIC")):
    expect("U_ESP32", pin, net)

# Both divider chains: MUX COM -> 12k -> ADC node -> 10k -> GND_SENSOR.
for ref, pin, net in (
    ("R_PRESS_UPPER_TOP", 1, "MUX_UPPER_OUT"),
    ("R_PRESS_UPPER_TOP", 2, "PRESSURE_UPPER_ADC"),
    ("R_PRESS_UPPER_BOTTOM", 1, "PRESSURE_UPPER_ADC"),
    ("R_PRESS_UPPER_BOTTOM", 2, "GND_SENSOR"),
    ("R_PRESS_LOWER_TOP", 1, "MUX_LOWER_OUT"),
    ("R_PRESS_LOWER_TOP", 2, "PRESSURE_LOWER_ADC"),
    ("R_PRESS_LOWER_BOTTOM", 1, "PRESSURE_LOWER_ADC"),
    ("R_PRESS_LOWER_BOTTOM", 2, "GND_SENSOR"),
):
    expect(ref, pin, net)

# The two off-board probes share one controller-end 4.7k pull-up.
expect("R_DS18B20_PULLUP", 1, "+3V3_LOGIC")
expect("R_DS18B20_PULLUP", 2, "DS18B20_DATA")
expect("R_GND_SENSOR_BOND", 1, "GND_SENSOR")
expect("R_GND_SENSOR_BOND", 2, "GND_LOGIC")

if failures:
    print("HIERARCHICAL MUX / PRESSURE / TEMPERATURE NETLIST VALIDATION FAILED:", file=sys.stderr)
    for failure in failures:
        print(f"- {failure}", file=sys.stderr)
    raise SystemExit(1)

print("Hierarchical netlist OK: all 48 MUX inputs, shared address/enable, COM outputs, both pressure dividers, the single OneWire pull-up and all ESP32 logical GPIO nets plus the single sensor/logic ground bond match the interface map.")
