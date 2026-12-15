#!/usr/bin/env python3
"""Fail on schematic ERC errors except documented single-pin external nets."""
from __future__ import annotations
import re
import sys
from pathlib import Path

report = Path(sys.argv[1])
if not report.is_file():
    raise SystemExit(f"ERC report not found: {report}")
text = report.read_text(encoding="utf-8", errors="replace")
pattern = re.compile(
    r"^\\[([^]]+)\\]: (.+)\\n\\s*;\\s*error\\n\\s*@\\(([^)]+)\\): (.+)$",
    re.MULTILINE,
)
allowed = {
    ("label_dangling", "Label 'D23'"),
    ("label_dangling", "Label 'GND12'"),
}
errors = []
ignored = []
for match in pattern.finditer(text):
    category, title, location, detail = match.groups()
    if (category, detail) in allowed:
        ignored.append((category, detail, location))
    else:
        errors.append((category, title, detail, location))
if errors:
    print("Schematic ERC: FAIL")
    for category, title, detail, location in errors:
        print(f" - {category} at {location}: {title}; {detail}")
    raise SystemExit(1)
print("Schematic ERC: PASS")
for category, detail, location in ignored:
    print(f" - allowlisted intentional single-pin net: {detail} at {location}")
