#!/usr/bin/env python3
"""Generate a placement-only KiCad PCB from the hierarchical KiCad XML netlist.

Only components with explicit schematic footprint assignments are placed.
This is a review artifact, not a complete board: intentionally blocked
connectors/modules are reported, no board outline is drawn, and no DRC/fab
release is implied.
"""
import argparse
import math
import os
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pcbnew

def mm(value):
    return pcbnew.FromMM(float(value))

def position(fp, x, y):
    fp.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y)))

def place_xy(ref):
    m = re.fullmatch(r"([DR])_ST(\d{2})", ref)
    if m:
        station = int(m.group(2))
        col = (station - 1) % 8
        row = (station - 1) // 8
        x = 32 + col * 13.0
        y = 35 + row * 42.0
        return (x, y) if m.group(1) == "D" else (x + 4.5, y)
    m = re.fullmatch(r"U_ST(\d{2})", ref)
    if m:
        station = int(m.group(1))
        col = (station - 1) % 8
        row = (station - 1) // 8
        return (32 + col * 13.0, 48 + row * 42.0)
    m = re.fullmatch(r"R_ST(\d{2})", ref)
    if m:
        # Place each 4.7k / 1206 PLC series resistor beside its own optocoupler.
        station = int(m.group(1))
        col = (station - 1) % 8
        row = (station - 1) // 8
        return (23 + col * 13.0, 48 + row * 42.0)
    if ref in {"U3", "U4", "U5", "U6"}:
        n = int(ref[1:]) - 3
        return (35 + n * 20.0, 150)
    if ref == "U_STATUS_OPTO":
        return (235, 155)
    if re.fullmatch(r"R[1-8]", ref):
        n = int(ref[1:])
        return (35 + ((n - 1) % 4) * 15.0, 112 + ((n - 1) // 4) * 15.0)
    # Dedicated right-hand fuse service column clears the 16-channel optocoupler bank.
    fixed = {
        "F1": (145, 72),
        "F2": (145, 90),
        "F3": (145, 108),
        "R_PRESS_UPPER_TOP": (185, 38),
        "R_PRESS_UPPER_BOTTOM": (195, 38),
        "R_PRESS_LOWER_TOP": (185, 53),
        "R_PRESS_LOWER_BOTTOM": (195, 53),
        "R_DS18B20_PULLUP": (185, 92),
        "R_GND_SENSOR_BOND": (210, 53),
        "U_STATUS_BUF": (235, 118),
        "Q_STATUS_LED": (215, 118),
        "R_STATUS_BASE": (205, 145),
        "R_STATUS_BE": (225, 145),
        "R_STATUS_LED": (245, 145),
        "R_STATUS_GPIO_PU": (265, 145),
        "R_STATUS_MUX_PU": (285, 145),
        "C_STATUS_BUF": (255, 118),
    }
    return fixed.get(ref, (265, 165))

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("netlist", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--footprints", type=Path, default=Path("/usr/share/kicad/footprints"))
    args = parser.parse_args()

    root = ET.parse(args.netlist).getroot()
    comps = root.findall(".//components/comp")
    if not comps:
        raise SystemExit("ERROR: hierarchical netlist has no components")

    net_nodes = {}
    net_names = []
    for net_el in root.findall(".//nets/net"):
        name = net_el.get("name")
        if not name:
            continue
        net_names.append(name)
        for node in net_el.findall("node"):
            net_nodes[(node.get("ref"), node.get("pin"))] = name

    board = pcbnew.BOARD()
    net_objects = {}
    for name in sorted(set(net_names)):
        net = pcbnew.NETINFO_ITEM(board, name)
        board.Add(net)
        net_objects[name] = net

    assigned = []
    blocked = []
    missing_libraries = []
    pad_errors = []
    geometry_errors = []
    pc817_components = [c for c in comps if "PC817C" in (c.findtext("value") or "")]
    if len(pc817_components) != 21:
        geometry_errors.append(("GLOBAL", "PC817 instance count", "found %d, expected 21" % len(pc817_components)))
    for pc in pc817_components:
        if (pc.findtext("footprint") or "").strip() != "Toughening:PC817_Sharp_SMT_Gullwing_8.2x2.54":
            geometry_errors.append((pc.get("ref", ""), "PC817 candidate assignment", pc.findtext("footprint") or "blank"))
    placed = []
    pad_records = []
    for comp in comps:
        ref = comp.get("ref", "")
        value = comp.findtext("value", "")
        footprint_id = (comp.findtext("footprint") or "").strip()
        if not footprint_id:
            blocked.append((ref, value))
            continue
        if ":" not in footprint_id:
            missing_libraries.append((ref, footprint_id, "invalid footprint identifier"))
            continue
        library, footprint_name = footprint_id.split(":", 1)
        library_path = (Path("hardware/kicad/footprints") / (library + ".pretty")) if library == "Toughening" else (args.footprints / (library + ".pretty"))
        footprint_file = library_path / (footprint_name + ".kicad_mod")
        if not footprint_file.exists():
            missing_libraries.append((ref, footprint_id, str(footprint_file)))
            continue
        fp = pcbnew.FootprintLoad(str(library_path), footprint_name)
        if fp is None:
            missing_libraries.append((ref, footprint_id, "FootprintLoad returned None"))
            continue
        fp.SetReference(ref)
        fp.SetValue(value)
        fp.Reference().SetVisible(True)
        # Keep reference designators on fabrication documentation, not silk.
        # The automatic provisional coordinates are not yet optimized for
        # readable silk; F.Fab avoids publishing overlapping silkscreen text.
        fp.Reference().SetLayer(pcbnew.F_Fab)
        fp.Reference().SetTextSize(pcbnew.VECTOR2I(mm(0.9), mm(0.9)))
        fp.Reference().SetTextThickness(mm(0.15))
        fp.Value().SetVisible(False)
        x, y = place_xy(ref)
        position(fp, x, y)

        pad_by_number = {}
        for pad in fp.Pads():
            pad_by_number.setdefault(pad.GetNumber(), []).append(pad)

        if footprint_id == "Toughening:PC817_Sharp_SMT_Gullwing_8.2x2.54":
            expected = {
                "1": (-4.10, -1.27, 2.20, 1.70),
                "2": (-4.10,  1.27, 2.20, 1.70),
                "3": ( 4.10,  1.27, 2.20, 1.70),
                "4": ( 4.10, -1.27, 2.20, 1.70),
            }
            origin = fp.GetPosition()
            if set(pad_by_number) != set(expected) or any(len(v) != 1 for v in pad_by_number.values()):
                geometry_errors.append((ref, "expected exactly pads 1-4 once each", str(sorted(pad_by_number))))
            else:
                for pad_number, spec in expected.items():
                    pad = pad_by_number[pad_number][0]
                    p = pad.GetPosition()
                    z = pad.GetSize()
                    actual = ((p.x - origin.x) / 1000000.0, (p.y - origin.y) / 1000000.0, z.x / 1000000.0, z.y / 1000000.0)
                    if any(abs(actual[i] - spec[i]) > 0.02 for i in range(4)):
                        geometry_errors.append((ref, "pad " + pad_number, "actual=%s expected=%s" % (actual, spec)))
        for (node_ref, pin), net_name in net_nodes.items():
            if node_ref != ref:
                continue
            pads = pad_by_number.get(pin, [])
            if not pads:
                pad_errors.append((ref, pin, net_name, footprint_id))
                continue
            for pad in pads:
                pad.SetNet(net_objects[net_name])
        board.Add(fp)
        for pad in fp.Pads():
            p = pad.GetPosition()
            z = pad.GetSize()
            pad_records.append((ref, pad.GetNumber(), p.x / 1000000.0, p.y / 1000000.0, z.x / 1000000.0, z.y / 1000000.0))
        assigned.append((ref, value, footprint_id))
        placed.append((ref, x, y, footprint_id))

    # Check for copper-pad overlaps between different footprints. This is not a
    # substitute for KiCad DRC or a design-rule clearance check.
    overlap_pairs = []
    min_pad_gap = None
    for i, a in enumerate(pad_records):
        for b in pad_records[i + 1:]:
            if a[0] == b[0]:
                continue
            dx = max(0.0, abs(a[2] - b[2]) - (a[4] + b[4]) / 2.0)
            dy = max(0.0, abs(a[3] - b[3]) - (a[5] + b[5]) / 2.0)
            gap = math.hypot(dx, dy)
            min_pad_gap = gap if min_pad_gap is None else min(min_pad_gap, gap)
            if dx == 0.0 and dy == 0.0:
                overlap_pairs.append((a[0], a[1], b[0], b[1]))

    # A review canvas only: deliberately no Edge.Cuts outline or board dimensions.
    labels = [
        ("PLACEMENT ONLY — NO OUTLINE / NO FAB", 32, 18, 1.5),
        ("PLC BANK ST01-ST08", 32, 25, 1.2),
        ("PLC BANK ST09-ST16", 32, 67, 1.2),
        ("MUX ADDRESS PASSIVES", 35, 105, 1.2),
        ("PRESSURE DIVIDERS", 185, 28, 1.2),
        ("ONEWIRE PULL-UP", 185, 84, 1.1),
        ("SINGLE SENSOR-GROUND BOND", 205, 65, 1.1),
        ("STATUS OUTPUT — PARTIAL", 205, 105, 1.2),

        ("PC817 SMT LAND-PATTERN CANDIDATE", 125, 25, 1.0),
    ]
    for label, x, y, size in labels:
        text = pcbnew.PCB_TEXT(board)
        text.SetText(label)
        text.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y)))
        text.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size)))
        text.SetTextThickness(mm(0.2))
        text.SetLayer(pcbnew.Dwgs_User)
        board.Add(text)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    pcbnew.SaveBoard(str(args.output), board)

    lines = [
        "# Provisional PCB placement report", "",
        "- Scope: placement-only review artifact generated from the authoritative hierarchical root netlist.",
        "- Board outline: intentionally absent.",
        "- Fabrication status: HOLD — not for fabrication.",
        "- Components in netlist: %d" % len(comps),
        "- Footprints placed: %d" % len(assigned),
        "- Components held without assigned footprints: %d" % len(blocked),
        "- Missing library footprints: %d" % len(missing_libraries),
        "- Netlist pin-to-footprint-pad mismatches: %d" % len(pad_errors),
        "- Custom footprint geometry errors: %d" % len(geometry_errors),
        "- Cross-footprint copper-pad overlaps: %d" % len(overlap_pairs),
        "- Minimum pad-to-pad gap across placed footprints: %s mm" % ("n/a" if min_pad_gap is None else "%.3f" % min_pad_gap),
        "", "## Placed footprints", "", "| Ref | Value | Footprint | X (mm) | Y (mm) |", "|---|---|---|---:|---:|"
    ]
    pos = {r: (x, y) for r, x, y, _ in placed}
    for ref, value, fp in sorted(assigned):
        x, y = pos[ref]
        lines.append("| %s | %s | %s | %.2f | %.2f |" % (ref, value, fp, x, y))
    lines += ["", "## Explicitly held components", "", "| Ref | Value |", "|---|---|"]
    lines += ["| %s | %s |" % item for item in sorted(blocked)]
    if missing_libraries:
        lines += ["", "## Missing footprint library entries", "", "| Ref | Footprint | Detail |", "|---|---|---|"]
        lines += ["| %s | %s | %s |" % item for item in missing_libraries]
    if pad_errors:
        lines += ["", "## Netlist pin / footprint pad mismatches", "", "| Ref | Pin | Net | Footprint |", "|---|---|---|---|"]
        lines += ["| %s | %s | %s | %s |" % item for item in pad_errors]
    if geometry_errors:
        lines += ["", "## Custom footprint geometry errors", "", "| Ref | Item | Detail |", "|---|---|---|"]
        lines += ["| %s | %s | %s |" % item for item in geometry_errors]
    lines += ["", "The placement is a component grouping aid only. It does not establish connector placement, board dimensions, mechanical fit, isolation spacing, copper routing, DRC, thermal performance or manufacturing readiness.", ""]
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[:12]))
    if overlap_pairs:
        lines += ["", "## Overlapping pad pairs", "", "| Ref A | Pad A | Ref B | Pad B |", "|---|---|---|---|"]
        lines += ["| %s | %s | %s | %s |" % item for item in overlap_pairs]
        args.report.write_text("\n".join(lines), encoding="utf-8")
    if missing_libraries or pad_errors or geometry_errors or overlap_pairs:
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
