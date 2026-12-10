#!/usr/bin/env python3
"""Validate the four approved PC817 MUX-address emitter-follower stages."""
from __future__ import annotations

import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

SCHEMATIC = Path("hardware/kicad/Toughening-Hardware.kicad_sch")
# LED resistor, optocoupler, pull-down, ESP32 control net, MUX address net.
CHANNELS = (
    ("R1", "U3", "R2", "ESP32_GPIO16", "MUX_S0"),
    ("R3", "U4", "R4", "ESP32_GPIO17", "MUX_S1"),
    ("R5", "U5", "R6", "ESP32_GPIO18", "MUX_S2"),
    ("R7", "U6", "R8", "ESP32_GPIO19", "MUX_S3"),
)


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
        for net in root.findall(".//nets/net"):
            name = net.get("name", "").lstrip("/")
            for node in net.findall("node"):
                pin_to_net[(node.get("ref", ""), node.get("pin", ""))] = name

        failures: list[str] = []

        def expect(ref: str, pin: str, net: str, purpose: str) -> None:
            actual = pin_to_net.get((ref, pin))
            print(f"{purpose}: {ref}.{pin}={actual or 'UNCONNECTED'}")
            if actual != net:
                failures.append(
                    f"{purpose}: expected {ref}.{pin} on {net}, got {actual or 'UNCONNECTED'}"
                )

        for led_res, opto, pull, gpio, mux in CHANNELS:
            # LED drive: +3V3 -> 300R -> PC817 anode; cathode -> ESP32 GPIO.
            expect(led_res, "1", "+3V3_LOGIC", f"{mux} LED resistor supply")
            led_net = pin_to_net.get((led_res, "2"))
            expect(opto, "1", led_net or "__UNCONNECTED__", f"{mux} PC817 anode")
            expect(opto, "2", gpio, f"{mux} PC817 cathode / GPIO")

            # Emitter follower: collector at +5 V, emitter is the MUX address.
            expect(opto, "4", "+5V_SYS", f"{mux} PC817 collector")
            expect(opto, "3", mux, f"{mux} PC817 emitter")

            # One 10k pull-down from emitter/address node to logic ground.
            expect(pull, "1", mux, f"{mux} pull-down upper pin")
            expect(pull, "2", "GND_LOGIC", f"{mux} pull-down ground")

        if failures:
            print("\nMUX ADDRESS CONNECTIVITY FAILURES:", file=sys.stderr)
            for failure in failures:
                print(f"- {failure}", file=sys.stderr)
            return 1

        print("\nAll four approved PC817 emitter-follower stages pass netlist connectivity.")
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
