#!/usr/bin/env python3
"""Extract the installed official KiCad Connector:TestPoint symbol verbatim."""
from __future__ import annotations

import re
import sys
from pathlib import Path

source = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/usr/share/kicad/symbols/Connector.kicad_sym")
target = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("output/kicad/official-symbols/Connector-TestPoint.kicad_sym")

text = source.read_text(encoding="utf-8")
match = re.search(r'\\(symbol\\s+"TestPoint"(?:\\s|\\()', text)
if not match:
    raise SystemExit(f"Official TestPoint symbol not found in {source}")

start = match.start()
depth = 0
in_string = False
escaped = False
end = None
for index in range(start, len(text)):
    char = text[index]
    if in_string:
        if escaped:
            escaped = False
        elif char == "\\\\":
            escaped = True
        elif char == '"':
            in_string = False
        continue
    if char == '"':
        in_string = True
    elif char == '(':
        depth += 1
    elif char == ')':
        depth -= 1
        if depth == 0:
            end = index + 1
            break

if end is None:
    raise SystemExit("Unbalanced official TestPoint symbol expression")

symbol = text[start:end]
target.parent.mkdir(parents=True, exist_ok=True)
target.write_text(
    '(kicad_symbol_lib (version 20231120) (generator "kicad_symbol_editor")\\n'
    + symbol + '\\n)\\n',
    encoding="utf-8",
)
print(f"Extracted official Connector:TestPoint from {source}")
print(f"Output: {target}")
print(f"Symbol bytes: {len(symbol.encode('utf-8'))}")
