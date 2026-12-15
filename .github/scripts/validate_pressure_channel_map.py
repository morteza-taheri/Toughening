#!/usr/bin/env python3
"""Validate the 16-station upper/lower pressure connector and MUX channel map.

The board convention is:
  STn pad 2 -> upper sensor AI(2n-1)
  STn pad 4 -> lower sensor AI(2n)
  R(4+k) routes AIk to the corresponding MUX channel:
    odd AI -> upper MUX channel (k+1)//2
    even AI -> lower MUX channel 16+k//2
"""
from __future__ import annotations

import re
import sys
from pathlib import Path


def load_footprint_pads(board_text: str) -> dict[str, dict[str, str]]:
    refs = list(re.finditer(r'\(fp_text reference "([^"]+)"', board_text))
    result: dict[str, dict[str, str]] = {}
    for index, ref_match in enumerate(refs):
        ref = ref_match.group(1)
        end = refs[index + 1].start() if index + 1 < len(refs) else len(board_text)
        chunk = board_text[ref_match.start():end]
        pads = {
            pad_match.group(1): pad_match.group(2)
            for pad_match in re.finditer(
                r'^\s*\(pad "([^"]+)" .*?\(net \d+ "([^"]+)"\)\)',
                chunk,
                flags=re.MULTILINE,
            )
        }
        result[ref] = pads
    return result


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: validate_pressure_channel_map.py Toughening.kicad_pcb", file=sys.stderr)
        return 2

    board_path = Path(sys.argv[1])
    if not board_path.is_file():
        print(f"ERROR: PCB file not found: {board_path}", file=sys.stderr)
        return 2

    footprints = load_footprint_pads(board_path.read_text(encoding="utf-8"))
    errors: list[str] = []

    def check(ref: str, pad: str, expected: str) -> None:
        actual = footprints.get(ref, {}).get(pad)
        if actual != expected:
            errors.append(f"{ref}.{pad}: expected {expected}, found {actual or '<unconnected/missing>'}")

    # Physical station connector logical mapping.
    for station in range(1, 17):
        check(f"ST{station}", "1", "+5V")
        check(f"ST{station}", "2", f"AI{2 * station - 1}")
        check(f"ST{station}", "3", "GND")
        check(f"ST{station}", "4", f"AI{2 * station}")

    # Per-channel series resistors preserve station-pair interleaving.
    for ai in range(1, 33):
        station = (ai + 1) // 2
        mux_channel = station if ai % 2 else 16 + station
        resistor = f"R{4 + ai}"
        check(resistor, "1", f"M{mux_channel}")
        check(resistor, "2", f"AI{ai}")

    # Each MUX input pin maps to the expected resistor-side net.
    for channel in range(1, 17):
        check("MUT1", str(channel), f"M{channel}")
        check("MUT2", str(channel), f"M{16 + channel}")

    if errors:
        print("ERROR: pressure channel mapping contract failed:", file=sys.stderr)
        for error in errors:
            print(f"  - {error}", file=sys.stderr)
        return 1

    print("Pressure channel mapping contract: PASS")
    print("  16 station connectors: upper/lower pair order verified")
    print("  32 sensor inputs: each routed to matching upper/lower MUX bank")
    print("  MUX1 = upper channels 1..16; MUX2 = lower channels 1..16")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
