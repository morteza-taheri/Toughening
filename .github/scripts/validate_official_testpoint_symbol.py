#!/usr/bin/env python3
"""Verify the project TestPoint symbol's functional graphics and pin match KiCad."""
from __future__ import annotations
import re
import sys
from pathlib import Path

def extract_symbol(text: str, name: str) -> str:
    match = re.search(r'\\(symbol\\s+"' + re.escape(name) + r'"(?:\\s|\\()', text)
    if not match:
        raise SystemExit(f"Symbol {name!r} not found")
    start = match.start()
    depth = 0
    in_string = escaped = False
    for index in range(start, len(text)):
        char = text[index]
        if in_string:
            if escaped: escaped = False
            elif char == "\\\\": escaped = True
            elif char == '"': in_string = False
            continue
        if char == '"': in_string = True
        elif char == "(" : depth += 1
        elif char == ")":
            depth -= 1
            if depth == 0: return text[start:index + 1]
    raise SystemExit(f"Unbalanced symbol expression: {name}")

def canonical(expression: str) -> str:
    """Normalize formatting outside strings without altering quoted values."""
    output: list[str] = []
    pending_space = False
    in_string = escaped = False
    for char in expression:
        if in_string:
            output.append(char)
            if escaped: escaped = False
            elif char == "\\\\": escaped = True
            elif char == '"': in_string = False
            continue
        if char == '"':
            if pending_space and output and output[-1] != "(":
                output.append(" ")
            pending_space = False
            output.append(char)
            in_string = True
        elif char.isspace():
            pending_space = True
        elif char == "(":
            pending_space = False
            output.append(char)
        elif char == ")":
            while output and output[-1] == " ":
                output.pop()
            pending_space = False
            output.append(char)
        else:
            if pending_space and output and output[-1] != "(":
                output.append(" ")
            pending_space = False
            output.append(char)
    return "".join(output)

def unit_expressions(expression: str, symbol_name: str) -> dict[str, str]:
    pattern = re.compile(r'\\(symbol\\s+"' + re.escape(symbol_name) + r'_[0-9]+_[0-9]+"')
    found = {}
    for match in pattern.finditer(expression):
        nested_name = match.group(0).split('"')[1]
        found[nested_name] = canonical(extract_symbol(expression[match.start():], nested_name))
    return found

def main() -> None:
    official_path, project_path = map(Path, sys.argv[1:3])
    name = sys.argv[3] if len(sys.argv) > 3 else "TestPoint"
    official = extract_symbol(official_path.read_text(encoding="utf-8"), name)
    project = extract_symbol(project_path.read_text(encoding="utf-8"), name)
    official_units = unit_expressions(official, name)
    project_units = unit_expressions(project, name)
    if not official_units or not project_units:
        raise SystemExit(f"Could not locate nested unit definitions for {name!r}")
    if official_units != project_units:
        print("Official nested units:")
        for key, value in official_units.items(): print(f"  {key}: {value}")
        print("Project nested units:")
        for key, value in project_units.items(): print(f"  {key}: {value}")
        raise SystemExit(f"Project symbol {name!r} pin/graphics definition differs from official KiCad symbol")
    normalized = canonical(project)
    if '(in_bom yes)' not in normalized or '(on_board yes)' not in normalized:
        raise SystemExit(f"Project symbol {name!r} must be in BOM and on board")
    if '(number "1"' not in normalized or '(pin passive' not in normalized:
        raise SystemExit(f"Project symbol {name!r} must expose one passive pin numbered 1")
    print(f"PASS: {name} pin/graphics definition matches official KiCad symbol")

if __name__ == "__main__":
    main()
