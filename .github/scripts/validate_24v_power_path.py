#!/usr/bin/env python3
"""Validate the 24 V input fuse and regulator branch topology in the root netlist."""
from __future__ import annotations

import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("output/kicad/Toughening-Controller.net")
root = ET.parse(path).getroot()

components = {c.get("ref", ""): c for c in root.findall(".//components/comp")}
refs = [c.get("ref", "") for c in root.findall(".//components/comp")]
pin_to_net: dict[tuple[str, str], str] = {}

for net in root.findall(".//nets/net"):
    name = net.get("name", "").lstrip("/")
    for node in net.findall("node"):
        pin_to_net[(node.get("ref", ""), node.get("pin", ""))] = name

failures: list[str] = []

def expect(ref: str, pin: int, net: str) -> None:
    actual = pin_to_net.get((ref, str(pin)))
    if actual != net:
        failures.append(f"{ref}.{pin}: expected {net}, got {actual or 'UNCONNECTED'}")

duplicates = sorted(ref for ref, count in Counter(refs).items() if ref and count > 1)
if duplicates:
    failures.append(f"Duplicate reference designators: {duplicates}")

required = {"J1", "F1", "F2", "F3", "U1", "U2"}
missing = sorted(required - components.keys())
if missing:
    failures.append(f"Missing power-path components: {missing}")

# Input connector -> main fuse -> protected bus -> two separately fused branches.
for ref, pin, net in (
    ("J1", 1, "+24V_IN"),
    ("J1", 2, "GND_LOGIC"),
    ("F1", 1, "+24V_IN"),
    ("F1", 2, "+24V_PROTECTED"),
    ("F2", 1, "+24V_PROTECTED"),
    ("F2", 2, "+24V_TO_BUCK_5V"),
    ("F3", 1, "+24V_PROTECTED"),
    ("F3", 2, "+24V_TO_BUCK_3V3"),
    ("U1", 1, "+24V_TO_BUCK_5V"),
    ("U2", 1, "+24V_TO_BUCK_3V3"),
):
    if ref in components:
        expect(ref, pin, net)

if failures:
    print("24 V POWER-PATH NETLIST VALIDATION FAILED:", file=sys.stderr)
    for failure in failures:
        print(f"- {failure}", file=sys.stderr)
    raise SystemExit(1)

print("24 V power path OK: J1 input, F1 main fuse, F2/F3 branch fuses and U1/U2 regulator inputs match the required nets; reference designators are unique.")
