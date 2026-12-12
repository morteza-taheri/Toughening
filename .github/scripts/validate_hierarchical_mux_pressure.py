#!/usr/bin/env python3
"""Validate hierarchical MUX mapping and the isolated status-signal interface."""
from __future__ import annotations

import sys
import xml.etree.ElementTree as ET
from pathlib import Path

path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("output/kicad/Toughening-Controller.net")
root = ET.parse(path).getroot()
pin_to_net: dict[tuple[str, str], str] = {}
component_nodes = {c.get("ref", ""): c for c in root.findall(".//components/comp")}
components = set(component_nodes)

for net in root.findall(".//nets/net"):
    name = net.get("name", "").lstrip("/")
    for node in net.findall("node"):
        pin_to_net[(node.get("ref", ""), node.get("pin", ""))] = name

failures: list[str] = []

def expect(ref: str, pin: int | str, net: str) -> None:
    actual = pin_to_net.get((ref, str(pin)))
    if actual != net:
        failures.append(f"{ref}.{pin}: expected {net}, got {actual or 'UNCONNECTED'}")

def require_components(refs: set[str], label: str) -> None:
    missing = sorted(refs - components)
    if missing:
        failures.append(f"Missing {label} components: {missing}")

def expect_component(ref: str, value: str, footprint: str | None = None) -> None:
    node = component_nodes.get(ref)
    if node is None:
        failures.append(f"{ref}: component missing while checking value/footprint")
        return
    actual_value = node.findtext("value", default="")
    if actual_value != value:
        failures.append(f"{ref}: expected value {value!r}, got {actual_value!r}")
    if footprint is not None:
        actual_footprint = node.findtext("footprint", default="")
        if actual_footprint != footprint:
            failures.append(f"{ref}: expected footprint {footprint!r}, got {actual_footprint!r}")

required = {
    "U_MUX_UPPER", "U_MUX_LOWER", "U_MUX_STATUS", "U_ESP32",
    "R_PRESS_UPPER_TOP", "R_PRESS_UPPER_BOTTOM",
    "R_PRESS_LOWER_TOP", "R_PRESS_LOWER_BOTTOM", "R_DS18B20_PULLUP", "R_GND_SENSOR_BOND",
    "J_TEMP_UPPER", "J_TEMP_LOWER", "J_I2C_A", "J_I2C_B", "J_PLC_RETURN", "J_PLC_A", "J_PLC_B",
}
required.update(f"J_ST{station:02d}" for station in range(1, 17))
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
expect("U_MUX_STATUS", 1, "STATUS_MUX_COM")

# ESP32 logical interface pins; these are not physical DevKit header numbers.
for pin, net in ((1, "ESP32_GPIO16"), (2, "ESP32_GPIO17"),
                 (3, "ESP32_GPIO18"), (4, "ESP32_GPIO19"),
                 (5, "DS18B20_DATA"), (6, "STATION_STATUS_GPIO"),
                 (7, "PRESSURE_UPPER_ADC"), (8, "PRESSURE_LOWER_ADC"),
                 (9, "+3V3_LOGIC"), (10, "GND_LOGIC")):
    expect("U_ESP32", pin, net)

# Pressure divider paths.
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

expect("R_DS18B20_PULLUP", 1, "+3V3_LOGIC")
expect("R_DS18B20_PULLUP", 2, "DS18B20_DATA")
expect("R_GND_SENSOR_BOND", 1, "GND_SENSOR")
expect("R_GND_SENSOR_BOND", 2, "GND_LOGIC")

for station in range(1, 17):
    ref = f"J_ST{station:02d}"
    suffix = f"{station:02d}"
    expect(ref, "A", f"PRESSURE_UPPER_ST{suffix}")
    expect(ref, "B", f"PRESSURE_LOWER_ST{suffix}")
    expect(ref, "C", "+5V_SYS")
    expect(ref, "D", "GND_SENSOR")

for idx, ref in enumerate(("J_PLC_A", "J_PLC_B")):
    first_station = idx * 8 + 1
    for offset, pin_name in enumerate("ABCDEFGH"):
        expect(ref, pin_name, f"PLC_ST{first_station + offset:02d}_ACTIVE")

for ref in ("J_TEMP_UPPER", "J_TEMP_LOWER"):
    expect(ref, "A", "+3V3_LOGIC")
    expect(ref, "B", "GND_LOGIC")
    expect(ref, "C", "DS18B20_DATA")

for ref in ("J_I2C_A", "J_I2C_B"):
    expect(ref, "A", "+3V3_LOGIC")
    expect(ref, "B", "GND_LOGIC")
    expect(ref, "C", "I2C_SDA")
    expect(ref, "D", "I2C_SCL")

expect("J_PLC_RETURN", "A", "PLC_RETURN_0V")

# Mandatory output stage: U3 COM is isolated from GPIO27 by the logic/driver/opto chain.
status_refs = {
    "U_STATUS_BUF", "Q_STATUS_LED", "U_STATUS_OPTO",
    "R_STATUS_BASE", "R_STATUS_BE", "R_STATUS_LED",
    "R_STATUS_GPIO_PU", "R_STATUS_MUX_PU", "C_STATUS_BUF",
}
require_components(status_refs, "station-status output stage")
for ref, value, footprint in (
    ("U_STATUS_BUF", "SN74HCT14D", "Package_SO:SOIC-14_3.9x8.7mm_P1.27mm"),
    ("Q_STATUS_LED", "MMBT3904LT1G", "Package_TO_SOT_SMD:SOT-23"),
    ("R_STATUS_BASE", "2.2k", "Resistor_SMD:R_0805_2012Metric"),
    ("R_STATUS_BE", "100k", "Resistor_SMD:R_0805_2012Metric"),
    ("R_STATUS_LED", "560R", "Resistor_SMD:R_0805_2012Metric"),
    ("R_STATUS_GPIO_PU", "4.7k", "Resistor_SMD:R_0805_2012Metric"),
    ("R_STATUS_MUX_PU", "4.7k", "Resistor_SMD:R_0805_2012Metric"),
    ("C_STATUS_BUF", "100nF", "Capacitor_SMD:C_0805_2012Metric"),
):
    expect_component(ref, value, footprint)
expect_component("U_STATUS_OPTO", "PC817C — output #21")
for ref, pin, net in (
    ("U_STATUS_BUF", 1, "STATUS_MUX_COM"),       # HCT14 input
    ("U_STATUS_BUF", 2, "STATUS_BUF_OUT"),       # HCT14 output
    ("U_STATUS_BUF", 14, "+5V_SYS"),             # HCT14 VCC
    ("U_STATUS_BUF", 7, "GND_LOGIC"),            # HCT14 GND
    ("R_STATUS_BASE", 1, "STATUS_BUF_OUT"),
    ("R_STATUS_BASE", 2, "STATUS_NPN_BASE"),
    ("R_STATUS_BE", 1, "STATUS_NPN_BASE"),
    ("R_STATUS_BE", 2, "GND_LOGIC"),
    ("Q_STATUS_LED", 1, "STATUS_NPN_BASE"),      # NPN base
    ("Q_STATUS_LED", 2, "GND_LOGIC"),            # MMBT3904LT1G emitter
    ("Q_STATUS_LED", 3, "STATUS_OPTO_K"),        # MMBT3904LT1G collector
    ("R_STATUS_LED", 1, "+5V_SYS"),
    ("R_STATUS_LED", 2, "STATUS_OPTO_A"),
    ("U_STATUS_OPTO", 1, "STATUS_OPTO_A"),       # PC817 LED anode
    ("U_STATUS_OPTO", 2, "STATUS_OPTO_K"),       # PC817 LED cathode
    ("U_STATUS_OPTO", 3, "GND_LOGIC"),           # PC817 transistor emitter
    ("U_STATUS_OPTO", 4, "STATION_STATUS_GPIO"), # PC817 transistor collector
    ("R_STATUS_GPIO_PU", 1, "+3V3_LOGIC"),
    ("R_STATUS_GPIO_PU", 2, "STATION_STATUS_GPIO"),
    ("R_STATUS_MUX_PU", 1, "+3V3_LOGIC"),
    ("R_STATUS_MUX_PU", 2, "STATUS_MUX_COM"),
    ("C_STATUS_BUF", 1, "+5V_SYS"),
    ("C_STATUS_BUF", 2, "GND_LOGIC"),
):
    expect(ref, pin, net)

mux_status_net = next((name for name in (n.get("name", "").lstrip("/") for n in root.findall(".//nets/net"))
                       if name == "STATUS_MUX_COM"), None)
gpio_status_net = next((name for name in (n.get("name", "").lstrip("/") for n in root.findall(".//nets/net"))
                        if name == "STATION_STATUS_GPIO"), None)
if mux_status_net is None or gpio_status_net is None or mux_status_net == gpio_status_net:
    failures.append("U3 COM and ESP32 GPIO27 must be two distinct nets (STATUS_MUX_COM / STATION_STATUS_GPIO).")
if "STATION_STATUS_SIG" in {n.get("name", "").lstrip("/") for n in root.findall(".//nets/net")}:
    failures.append("Legacy STATION_STATUS_SIG net remains; remove the superseded direct status interface.")
if "R_PULL_STATUS" in components:
    failures.append("Legacy R_PULL_STATUS on the PLC input sheet must be removed; status pull-ups belong on STATUS_OUTPUT.")

# All unused HCT14 inputs are tied low to prevent floating CMOS/TTL inputs.
for unused_input in ("3", "5", "9", "11", "13"):
    expect("U_STATUS_BUF", unused_input, "GND_LOGIC")

# Unused HCT14 outputs must have explicit no-connect markers, not hidden nets.
for unused_output in ("4", "6", "8", "10", "12"):
    if ("U_STATUS_BUF", unused_output) in pin_to_net:
        failures.append(f"U_STATUS_BUF.{unused_output}: unused HCT14 output must remain unconnected")

if failures:
    print("HIERARCHICAL MUX / PRESSURE / STATUS OUTPUT VALIDATION FAILED:", file=sys.stderr)
    for failure in failures:
        print(f"- {failure}", file=sys.stderr)
    raise SystemExit(1)

print("Hierarchical netlist OK: 48 MUX inputs, pressure dividers, connectors, OneWire, ground bond, and the complete HCT14/NPN/PC817 status-output chain are connected to the approved nets.")
