#!/usr/bin/env python3
"""Fail provisional PCB CI on new DRC classes outside its declared incomplete scope.

The placement-only board intentionally has no Edge.Cuts outline and no routed
copper, so invalid_outline and unconnected_items are expected at this stage.
All other native KiCad DRC categories (including silk overlap, pad clearance,
shorts and footprint courtyard collisions) must remain absent.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ALLOWED = {"invalid_outline", "unconnected_items"}
EXPECTED_UNCONNECTED = 110


def main() -> int:
    if len(sys.argv) != 2:
        raise SystemExit("Usage: validate_placement_drc.py placement-only-drc.rpt")

    report = Path(sys.argv[1])
    if not report.is_file() or report.stat().st_size == 0:
        raise SystemExit(f"ERROR: KiCad DRC report is missing or empty: {report}")

    content = report.read_text(encoding="utf-8", errors="replace")
    categories = re.findall(r"^\[([a-z0-9_]+)\]:", content, flags=re.MULTILINE)
    if not categories:
        raise SystemExit("ERROR: no native KiCad DRC categories found in report")

    unexpected = sorted(set(categories) - ALLOWED)
    outline_count = categories.count("invalid_outline")
    if outline_count != 1:
        raise SystemExit(
            f"ERROR: expected exactly one known missing-outline finding, found {outline_count}"
        )
    if unexpected:
        raise SystemExit(
            "ERROR: unexpected placement-only DRC categories: " + ", ".join(unexpected)
        )

    unconnected = categories.count("unconnected_items")
    if unconnected != EXPECTED_UNCONNECTED:
        raise SystemExit(
            f"ERROR: expected {EXPECTED_UNCONNECTED} unconnected items on the 78-footprint "
            f"placement-only board, found {unconnected}; review netlist/placement changes."
        )

    print("Placement-only DRC regression gate: PASS")
    print("  Expected missing outline findings: 1")
    print(f"  Expected unconnected-item findings: {unconnected}")
    print("  Unexpected DRC categories: 0")
    print("  Fabrication DRC status: NOT RUN / NOT APPROVED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
