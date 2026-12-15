#!/usr/bin/env python3
"""Compare the ProtoFlow KiCad schematic netlist with its placed PCB pads."""
from __future__ import annotations
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path
import pcbnew

netlist_path = Path(sys.argv[1])
board_path = Path(sys.argv[2])
root = ET.parse(netlist_path).getroot()
components = {}
for comp in root.findall("./components/comp"):
    ref = comp.get("ref", "")
    footprint = (comp.findtext("footprint") or "").strip()
    components[ref] = footprint

expected = defaultdict(list)
for net in root.findall("./nets/net"):
    name = net.get("name", "")
    for node in net.findall("node"):
        ref, pin = node.get("ref", ""), node.get("pin", "")
        if ref and pin:
            expected[(ref, pin)].append(name)

board = pcbnew.LoadBoard(str(board_path))
footprints = {}
for fp in board.GetFootprints():
    ref = fp.GetReference()
    if ref in footprints:
        print(f"ERROR duplicate PCB footprint reference: {ref}", file=sys.stderr)
        raise SystemExit(2)
    footprints[ref] = fp

errors = []
missing = sorted(ref for ref, footprint in components.items() if footprint and ref not in footprints)
if missing:
    errors.append("Missing PCB footprints: " + ", ".join(missing))

checked = 0
for (ref, pin), names in expected.items():
    if not components.get(ref):
        continue
    fp = footprints.get(ref)
    if fp is None:
        continue
    pads = [p for p in fp.Pads() if p.GetNumber() == pin]
    if not pads:
        errors.append(f"{ref}.{pin}: connected schematic pin has no PCB pad")
        continue
    checked += 1
    expected_names = {name.lstrip("/") for name in names}
    # KiCad invents names for unlabeled nets; the imported PCB keeps $1N IDs.
    if any(name.startswith(("Net-", "unconnected-")) for name in expected_names):
        continue
    actual_names = {p.GetNetname().lstrip("/") for p in pads if p.GetNetname()}
    if expected_names.isdisjoint(actual_names):
        errors.append(f"{ref}.{pin}: schematic={sorted(expected_names)}, PCB={sorted(actual_names)}")

print(f"Schematic components: {len(components)}")
print(f"PCB footprints: {len(footprints)}")
print(f"Connected schematic pins checked: {checked}")
print(f"Netlist nets: {len(root.findall('./nets/net'))}")
if errors:
    print("SCHEMATIC/PCB NET PARITY: FAIL")
    for item in errors:
        print(" - " + item)
    raise SystemExit(1)
print("SCHEMATIC/PCB NET PARITY: PASS")
