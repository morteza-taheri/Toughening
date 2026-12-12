#!/usr/bin/env python3
"""Validate the generated placement-only PCB against the authoritative KiCad XML netlist.

This is deliberately not a replacement for PCB DRC. It checks schematic-to-board
parity for every fitted footprint and every connected schematic pin, while ensuring
the artifact remains explicitly placement-only until physical interfaces are frozen.
"""
from __future__ import annotations

import argparse
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

import pcbnew


def fail(message: str, errors: list[str]) -> None:
    errors.append(message)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("netlist", type=Path)
    parser.add_argument("board", type=Path)
    args = parser.parse_args()

    errors: list[str] = []
    root = ET.parse(args.netlist).getroot()
    components = {}
    for comp in root.findall("./components/comp"):
        ref = comp.get("ref")
        footprint = (comp.findtext("footprint") or "").strip()
        if not ref:
            fail("Netlist component without reference", errors)
            continue
        components[ref] = footprint

    expected_nets: dict[str, dict[tuple[str, str], None]] = defaultdict(dict)
    for net in root.findall("./nets/net"):
        name = net.get("name")
        if not name:
            fail("Net without name in exported netlist", errors)
            continue
        for node in net.findall("node"):
            ref, pin = node.get("ref"), node.get("pin")
            if ref and pin:
                expected_nets[name][(ref, pin)] = None

    board = pcbnew.LoadBoard(str(args.board))
    footprints = list(board.GetFootprints())
    by_ref = {}
    for fp in footprints:
        ref = fp.GetReference()
        if ref in by_ref:
            fail(f"Duplicate PCB reference: {ref}", errors)
        by_ref[ref] = fp

    fitted = {ref: footprint for ref, footprint in components.items() if footprint}
    missing = sorted(set(fitted) - set(by_ref))
    unexpected = sorted(set(by_ref) - set(fitted))
    if missing:
        fail("Schematic footprints missing from PCB: " + ", ".join(missing), errors)
    if unexpected:
        fail("PCB references absent/unfootprinted in netlist: " + ", ".join(unexpected), errors)

    for ref, footprint_id in fitted.items():
        fp = by_ref.get(ref)
        if fp is None:
            continue
        actual_id = f"{fp.GetFPID().GetLibNickname()}:{fp.GetFPID().GetLibItemName()}"
        if footprint_id != actual_id:
            fail(f"{ref}: footprint mismatch; netlist={footprint_id}, PCB={actual_id}", errors)

    # Verify every connected schematic pin resolves to a same-numbered PCB pad
    # carrying exactly the same net. Multiple physical pads for one pin are allowed.
    pad_index: dict[tuple[str, str], list[str]] = defaultdict(list)
    for ref, fp in by_ref.items():
        for pad in fp.Pads():
            pad_index[(ref, pad.GetNumber())].append(pad.GetNetname())

    checked_nodes = 0
    for net_name, nodes in expected_nets.items():
        for ref, pin in nodes:
            if ref not in fitted:
                continue  # intentionally unfootprinted / held physical component
            checked_nodes += 1
            pad_nets = pad_index.get((ref, pin), [])
            if not pad_nets:
                fail(f"{ref}.{pin}: connected schematic pin has no matching PCB pad", errors)
            elif net_name not in pad_nets:
                fail(f"{ref}.{pin}: expected net {net_name}, PCB pad nets={pad_nets}", errors)

    board_net_names = {net.GetNetname() for net in board.GetNetInfo().NetsByNetcode().values()}
    expected_net_names = set(expected_nets)
    absent_nets = sorted(expected_net_names - board_net_names)
    if absent_nets:
        fail("Schematic nets absent from PCB net table: " + ", ".join(absent_nets), errors)

    # This file is a review-only placement artifact. Refuse accidental promotion
    # to a routed/fabrication board without changing the validator and release gate.
    if list(board.GetTracks()):
        fail("Placement-only artifact unexpectedly contains tracks or vias", errors)
    if list(board.Zones()):
        fail("Placement-only artifact unexpectedly contains copper zones", errors)
    if any(d.GetLayerName() == "Edge.Cuts" for fp in footprints for d in fp.GraphicalItems()):
        # Footprint graphics may legitimately use Edge.Cuts only for special parts;
        # this check is informationally strict for the current module/connector hold.
        fail("Unexpected Edge.Cuts geometry found inside a footprint", errors)

    print(f"Netlist components: {len(components)}")
    print(f"Footprints required by netlist: {len(fitted)}")
    print(f"PCB footprints: {len(footprints)}")
    print(f"Connected schematic pins checked against PCB pads: {checked_nodes}")
    print(f"Schematic nets: {len(expected_net_names)}")
    print(f"PCB net names: {len(board_net_names)}")
    print("Board outline / copper routing: intentionally absent (placement-only)")
    if errors:
        print("\nPLACEMENT PARITY: FAIL")
        for error in errors:
            print(" - " + error)
        return 1
    print("PLACEMENT PARITY: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
