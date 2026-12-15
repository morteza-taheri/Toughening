#!/usr/bin/env python3
"""Verify the active-high 24 V optocoupler input polarity in the KiCad netlist."""
from __future__ import annotations

import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def main() -> int:
    if len(sys.argv) != 2:
        raise SystemExit("usage: validate_protoflow_opto_polarity.py <netlist.xml>")
    netlist = Path(sys.argv[1])
    root = ET.parse(netlist).getroot()
    nodes: dict[tuple[str, str], tuple[str, str]] = {}
    for net in root.findall("./nets/net"):
        code = net.get("code", "")
        name = net.get("name", "").strip("/")
        for node in net.findall("node"):
            ref, pin = node.get("ref", ""), node.get("pin", "")
            if ref and pin:
                nodes[(ref, pin)] = (code, name)

    errors: list[str] = []

    def same_net(left: tuple[str, str], right: tuple[str, str], label: str) -> None:
        a, b = nodes.get(left), nodes.get(right)
        if a is None or b is None:
            errors.append(f"{label}: missing net node(s): {left}={a}, {right}={b}")
        elif a[0] != b[0]:
            errors.append(f"{label}: expected same net, got {left}={a[1]} and {right}={b[1]}")

    def require_name(node: tuple[str, str], expected: str) -> None:
        actual = nodes.get(node)
        if actual is None:
            errors.append(f"{node}: missing net node")
        elif actual[1].split("/")[-1] != expected:
            errors.append(f"{node}: expected net {expected}, got {actual[1]}")

    # For each active-high 24 V input, current must enter PC817 pin 1 (AN)
    # through its series resistor and leave pin 2 (CAT) through the indicator LED.
    for channel in range(1, 20):
        same_net((f"O{channel}", "1"), (f"DR{channel}", "1"),
                 f"DI{channel} optocoupler anode")
        same_net((f"O{channel}", "2"), (f"LR{channel}", "2"),
                 f"DI{channel} optocoupler cathode")
        require_name((f"O{channel}", "3"), "GND")

    for channel in range(1, 17):
        require_name((f"O{channel}", "4"), f"DIN{channel}")
    for ref, expected in (("O17", "GPIO32"), ("O18", "GPIO33"), ("O19", "GPIO36")):
        require_name((ref, "4"), expected)

    # Bias the open-collector 4067 common node from +5 V. R52 and R49
    # form the U4 LED current path; R52 is deliberately 1.5 kΩ, not 10 kΩ.
    require_name(("R52", "1"), "DO_COM")
    require_name(("R52", "2"), "+5V")
    same_net(("R52", "1"), ("MUT3", "24"), "MUX3 common pull-up node")
    same_net(("R52", "1"), ("R49", "1"), "MUX3 common to U4 current-limit path")
    same_net(("R49", "2"), ("U4", "1"), "U4 optocoupler input resistor")
    require_name(("U4", "4"), "GPIO27")
    require_name(("R50", "1"), "GPIO27")
    require_name(("R50", "2"), "3V3")
    component_values = {c.get("ref", ""): (c.findtext("value") or "") for c in root.findall("./components/comp")}
    if component_values.get("R52") != "1.5kΩ":
        errors.append(f"R52: expected 1.5kΩ pull-up, got {component_values.get('R52')!r}")
    # Active-low ESP32 drive and emitter-follower MUX address outputs.
    for channel in range(4):
        gpio = f"GPIO{16 + channel}"
        mux_addr = f"S{channel}"
        opto = f"O{20 + channel}"
        resistor = f"R{1 + channel}"
        pulldown = f"PDR{1 + channel}"
        same_net((opto, "1"), (resistor, "2"), f"{opto} LED anode series resistor")
        require_name((resistor, "1"), "3V3")
        require_name((opto, "2"), gpio)
        require_name((opto, "3"), mux_addr)
        require_name((opto, "4"), "+5V")
        require_name((pulldown, "1"), mux_addr)
        require_name((pulldown, "2"), "GND")
        if component_values.get(resistor) != "330Ω":
            errors.append(f"{resistor}: expected 330Ω, got {component_values.get(resistor)!r}")

    # The selected 4067 channel is open-collector; bias its common node high.
    require_name(("R52", "1"), "DO_COM")
    require_name(("R52", "2"), "+5V")
    same_net(("R52", "1"), ("MUT3", "24"), "MUX3 common pull-up node")
    same_net(("R52", "1"), ("R49", "1"), "MUX3 common to U4 current-limit path")
    same_net(("R49", "2"), ("U4", "1"), "U4 optocoupler input resistor")
    require_name(("R50", "1"), "GPIO27")
    require_name(("R50", "2"), "3V3")

    if errors:
        print("24 V optocoupler polarity: FAIL")
        for error in errors:
            print(" - " + error)
        return 1
    print("24 V optocoupler polarity: PASS (19 channels)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
