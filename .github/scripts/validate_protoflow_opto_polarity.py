#!/usr/bin/env python3
"""Validate the optocoupler polarity and firmware contract for the Toughening board."""
from __future__ import annotations

import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def main() -> int:
    if len(sys.argv) not in (2, 4):
        raise SystemExit(
            "usage: validate_protoflow_opto_polarity.py <netlist.xml> "
            "[sensor_acquisition.cpp sensor_acquisition.h]"
        )
    root = ET.parse(Path(sys.argv[1])).getroot()
    nodes: dict[tuple[str, str], tuple[str, str]] = {}
    for net in root.findall("./nets/net"):
        code = net.get("code", "")
        name = net.get("name", "").strip("/")
        for node in net.findall("node"):
            ref, pin = node.get("ref", ""), node.get("pin", "")
            if ref and pin:
                nodes[(ref, pin)] = (code, name)

    component_values = {
        comp.get("ref", ""): (comp.findtext("value") or "")
        for comp in root.findall("./components/comp")
    }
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

    # Active-high 24 V inputs: current enters PC817 pin 1 (AN) through DR,
    # then exits pin 2 (CAT) through the series indicator LED LR to GND13.
    for channel in range(1, 20):
        same_net((f"O{channel}", "1"), (f"DR{channel}", "1"),
                 f"24 V input {channel} optocoupler anode")
        same_net((f"O{channel}", "2"), (f"LR{channel}", "2"),
                 f"24 V input {channel} optocoupler cathode")
        require_name((f"O{channel}", "3"), "GND")

    for channel in range(1, 17):
        require_name((f"O{channel}", "4"), f"DIN{channel}")
    for ref, expected in (("O17", "GPIO32"), ("O18", "GPIO33"), ("O19", "GPIO36")):
        require_name((ref, "4"), expected)

    # The selected 4067 channel is open-collector. R52 biases DO_COM high;
    # R49 limits current into U4. R52=1.5 kΩ keeps both opto stages in budget.
    require_name(("R52", "1"), "DO_COM")
    require_name(("R52", "2"), "+5V")
    same_net(("R52", "1"), ("MUT3", "24"), "MUX3 common pull-up node")
    same_net(("R52", "1"), ("R49", "1"), "MUX3 common to U4 current-limit path")
    same_net(("R49", "2"), ("U4", "1"), "U4 optocoupler input resistor")
    require_name(("U4", "2"), "GND")
    require_name(("U4", "3"), "GND")
    require_name(("U4", "4"), "GPIO27")
    require_name(("R50", "1"), "GPIO27")
    require_name(("R50", "2"), "3V3")
    require_name(("R53", "1"), "3V3")
    require_name(("R53", "2"), "GPIO36")
    if component_values.get("R52") != "1.5kΩ":
        errors.append(f"R52: expected 1.5kΩ, got {component_values.get('R52')!r}")
    if component_values.get("R49") != "330Ω":
        errors.append(f"R49: expected 330Ω, got {component_values.get('R49')!r}")
    if component_values.get("R50") != "10kΩ":
        errors.append(f"R50: expected 10kΩ GPIO27 pull-up, got {component_values.get('R50')!r}")
    if component_values.get("R53") != "10kΩ":
        errors.append(f"R53: expected 10kΩ GPIO36 external pull-up, got {component_values.get('R53')!r}")

    # Fixed ADC divider: 12 kΩ upper, 10 kΩ lower, 1 kΩ per selected
    # channel and nominal 70 Ω CD74HC4067 on-resistance.
    same_net(("R47", "1"), ("R46", "1"), "upper ADC divider node")
    require_name(("R47", "2"), "GND")
    require_name(("R46", "2"), "A00")
    same_net(("R75", "1"), ("R74", "1"), "lower ADC divider node")
    require_name(("R75", "2"), "GND")
    require_name(("R74", "2"), "A01")
    for ref in ("R46", "R74"):
        if component_values.get(ref) != "12kΩ":
            errors.append(f"{ref}: expected 12kΩ divider upper resistor, got {component_values.get(ref)!r}")
    for ref in ("R47", "R75"):
        if component_values.get(ref) != "10kΩ":
            errors.append(f"{ref}: expected 10kΩ divider lower resistor, got {component_values.get(ref)!r}")
    nominal_ratio = 10000.0 / (10000.0 + 12000.0 + 1000.0 + 70.0)
    if abs(nominal_ratio - 0.43346) > 0.00002:
        errors.append(f"ADC divider nominal ratio outside 0.43346 target: {nominal_ratio:.5f}")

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

    # Optionally bind the schematic contract to the actual firmware source.
    if len(sys.argv) == 4:
        firmware_cpp = Path(sys.argv[2]).read_text(encoding="utf-8")
        firmware_header = Path(sys.argv[3]).read_text(encoding="utf-8")
        if "digitalRead(TM_STATION_STATUS_GPIO) == HIGH" not in firmware_cpp:
            errors.append("firmware must treat GPIO27 HIGH as an active station input")
        if "active station" not in firmware_header or "GPIO27 HIGH" not in firmware_header:
            errors.append("firmware header must document the active-high direct PC817 status path")
        if "TM_MUX_OPTO_INVERTED = true" not in firmware_header:
            errors.append("firmware must retain active-low GPIO drive for MUX address optos")

    if errors:
        print("Optocoupler polarity / firmware contract: FAIL")
        for error in errors:
            print(" - " + error)
        return 1
    print("Optocoupler polarity / firmware contract: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
