#!/usr/bin/env python3
"""Verify the project TestPoint symbol matches the official installed KiCad symbol."""
from __future__ import annotations

import re
import sys
from pathlib import Path


def extract_symbol(text: str, name: str) -> str:
    match = re.search(r'\(symbol\s+"' + re.escape(name) + r'"(?:\s|\()', text)
    if not match:
        raise SystemExit(f"Symbol {name!r} not found")
    start = match.start()
    depth = 0
    in_string = False
    escaped = False
    for index in range(start, len(text)):
        char = text[index]
        if in_string:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
            continue
        if char == '"':
            in_string = True
        elif char == "(":
            depth += 1
        elif char == ")":
            depth -= 1
            if depth == 0:
                return text[start:index + 1]
    raise SystemExit(f"Unbalanced symbol expression: {name}")


def canonical(expression: str) -> str:
    """Collapse formatting whitespace outside quoted strings only."""
    result: list[str] = []
    in_string = False
    escaped = False
    pending_space = False
    for char in expression:
        if in_string:
            result.append(char)
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
        elif char == '"':
            if pending_space and result:
                result.append(" ")
            pending_space = False
            result.append(char)
            in_string = True
        elif char.isspace():
            pending_space = True
        else:
            if pending_space and result:
                result.append(" ")
            pending_space = False
            result.append(char)
    return "".join(result).strip()


def main() -> None:
    official_path = Path(sys.argv[1])
    project_path = Path(sys.argv[2])
    name = sys.argv[3] if len(sys.argv) > 3 else "TestPoint"
    official = extract_symbol(official_path.read_text(encoding="utf-8"), name)
    project = extract_symbol(project_path.read_text(encoding="utf-8"), name)

    def units(expression: str, symbol_name: str) -> list[str]:
        # Match nested unit symbols such as TestPoint_0_1 and TestPoint_1_1.
        pattern = re.compile(r'\(symbol\s+"' + re.escape(symbol_name) + r'_[0-9]+_[0-9]+"')
        found: list[str] = []
        for match in pattern.finditer(expression):
            nested_name = match.group(0).split('"')[1]
            found.append(canonical(extract_symbol(expression[match.start():], nested_name)))
        return found

    official_units = units(official, name)
    project_units = units(project, name)
    if not official_units or not project_units:
        raise SystemExit(f"Could not locate nested unit definitions for {name!r}")
    if official_units != project_units:
        raise SystemExit(
            f"Project symbol {name!r} pin/graphics definition differs from official KiCad symbol"
        )
    if '(in_bom yes)' not in canonical(project) or '(on_board yes)' not in canonical(project):
        raise SystemExit(f"Project symbol {name!r} must be in BOM and on board")
    if '(number "1"' not in canonical(project) or '(pin passive' not in canonical(project):
        raise SystemExit(f"Project symbol {name!r} must expose one passive pin numbered 1")
    print(f"PASS: {name} pin/graphics definition matches official KiCad symbol (formatting ignored)")


if __name__ == "__main__":
    main()
