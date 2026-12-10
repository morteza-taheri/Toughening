#!/usr/bin/env python3
"""Export the KiCad netlist and verify the four MUX address optocoupler paths.

This checks electrical connectivity independently of ERC wording. It deliberately
fails if a resistor pin is not on the expected net or if its lower pin is not
connected to the matching PC817 input LED pin.
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

SCHEMATIC = Path("hardware/kicad/Toughening-Hardware.kicad_sch")
CHANNELS = (("R1", "U3"), ("R3", "U4"), ("R5", "U5"), ("R7", "U6"))


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="kicad-netlist-") as tmp:
        output = Path(tmp) / "schematic.net"
        command = [
            "kicad-cli", "sch", "export", "netlist", "--format", "kicadxml",
            "-o", str(output), str(SCHEMATIC),
        ]
        result = subprocess.run(command, text=True, capture_output=True)
        if result.returncode:
            sys.stderr.write(result.stdout + result.stderr)
            return result.returncode

        root = ET.parse(output).getroot()
        pin_to_net: dict[tuple[str, str], str] = {}
        net_nodes: dict[str, set[tuple[str, str]]] = {}
        for net in root.findall(".//nets/net"):
            name = net.get("name", "")
            nodes = {
                (node.get("ref", ""), node.get("pin", ""))
                for node in net.findall("node")
            }
            net_nodes[name] = nodes
            for node in nodes:
                pin_to_net[node] = name

        failures: list[str] = []
        for resistor, opto in CHANNELS:
            top_net = pin_to_net.get((resistor, "1"))
            bottom_net = pin_to_net.get((resistor, "2"))
            opto_anode_net = pin_to_net.get((opto, "1"))
            print(
                f"{resistor}: pin1={top_net or 'UNCONNECTED'}; "
                f"pin2={bottom_net or 'UNCONNECTED'}; "
                f"{opto}.1={opto_anode_net or 'UNCONNECTED'}"
            )
            if top_net != "+3V3_LOGIC":
                failures.append(
                    f"{resistor}.1 expected +3V3_LOGIC, got {top_net or 'UNCONNECTED'}"
                )
            if not bottom_net or bottom_net != opto_anode_net:
                failures.append(
                    f"{resistor}.2 must share a net with {opto}.1 "
                    f"(got {bottom_net or 'UNCONNECTED'} vs "
                    f"{opto_anode_net or 'UNCONNECTED'})"
                )

        if failures:
            print("\nNETLIST CONNECTIVITY FAILURES:", file=sys.stderr)
            for failure in failures:
                print(f"- {failure}", file=sys.stderr)
            return 1

        print("\nAll four resistor-to-PC817 paths match the expected netlist.")
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
