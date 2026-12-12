#!/usr/bin/env python3
"""Validate the 16-channel PLC input schematic against the frozen electrical contract."""
from __future__ import annotations

import sys
import xml.etree.ElementTree as ET
from pathlib import Path

NETLISTS = [Path(arg) for arg in sys.argv[1:]] or [Path("output/kicad/PLC-Inputs.net"), Path("output/kicad/PLC-Inputs-09-16.net")]
pin_to_net: dict[tuple[str, str], str] = {}
net_nodes: dict[str, set[tuple[str, str]]] = {}
components: set[str] = set()
for netlist in NETLISTS:
    root = ET.parse(netlist).getroot()
    components.update(item.get("ref", "") for item in root.findall(".//components/comp"))
    for net in root.findall(".//nets/net"):
        name = net.get("name", "").lstrip("/")
        nodes = net_nodes.setdefault(name, set())
        for node in net.findall("node"):
            key = (node.get("ref", ""), node.get("pin", ""))
            if key in pin_to_net and pin_to_net[key] != name:
                raise SystemExit(f"Conflicting net assignment for {key}: {pin_to_net[key]} vs {name}")
            pin_to_net[key] = name
            nodes.add(key)

failures: list[str] = []

def expect(ref: str, pin: str, net: str) -> None:
    actual = pin_to_net.get((ref, pin))
    print(f"{ref}.{pin}: {actual or 'UNCONNECTED'} (expected {net})")
    if actual != net:
        failures.append(f"{ref}.{pin}: expected {net}, got {actual or 'UNCONNECTED'}")

def same(ref_a: str, pin_a: str, ref_b: str, pin_b: str, purpose: str) -> None:
    a, b = pin_to_net.get((ref_a, pin_a)), pin_to_net.get((ref_b, pin_b))
    if not a or a != b:
        failures.append(f"{purpose}: {ref_a}.{pin_a} ({a}) != {ref_b}.{pin_b} ({b})")

def expect_either(ref: str, pins: tuple[str, str], nets: tuple[str, str], purpose: str) -> None:
    actual = tuple(pin_to_net.get((ref, pin)) for pin in pins)
    if actual not in (nets, tuple(reversed(nets))):
        failures.append(f"{purpose}: {ref} pins {pins} expected unordered nets {nets}, got {actual}")

for i in range(1, 17):
    n = f"{i:02d}"
    r, d, u = f"R_ST{n}", f"D_ST{n}", f"U_ST{n}"
    # Resistors are non-polarized; either pin may face the PLC input.
    led_anode = pin_to_net.get((d, "1"), "")
    expect_either(r, ("1", "2"), (f"PLC_ST{n}_ACTIVE", led_anode), f"ST{n} resistor-to-LED series path")
    expect(u, "1", pin_to_net.get((d, "2"), ""))
    expect(u, "2", "PLC_RETURN_0V")
    expect(u, "4", f"MUX_S_CH{n}")
    expect(u, "3", "GND_LOGIC")

expect_either("R_PULL_STATUS", ("1", "2"), ("+3V3_LOGIC", "STATION_STATUS_SIG"), "shared status pull-up")

# The field return must contain only the sixteen PC817 input cathodes and no logic/sensor ground.
return_nodes = net_nodes.get("PLC_RETURN_0V", set())
expected_return = {(f"U_ST{i:02d}", "2") for i in range(1, 17)}
if return_nodes != expected_return:
    failures.append(
        "PLC_RETURN_0V membership mismatch: expected only U_ST01..U_ST16 pin 2; "
        f"found {sorted(return_nodes)}"
    )
for forbidden in ("GND_LOGIC", "GND_SENSOR"):
    if forbidden in net_nodes and net_nodes[forbidden] & return_nodes:
        failures.append(f"PLC_RETURN_0V is electrically joined to {forbidden}")

# Exactly one shared pull-up component is permitted.
if "R_PULL_STATUS" not in components:
    failures.append("R_PULL_STATUS component is missing")

if failures:
    print("\nPLC NETLIST VALIDATION FAILED:", file=sys.stderr)
    for failure in failures:
        print(f"- {failure}", file=sys.stderr)
    raise SystemExit(1)

print("\nPLC netlist OK: all 16 optocoupler channels and isolated return validated.")
