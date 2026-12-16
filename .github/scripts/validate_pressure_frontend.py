#!/usr/bin/env python3
"""Validate actual ProtoFlow pressure divider values, pad nets and transfer math."""
from __future__ import annotations
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPEC = ROOT / "hardware/design/PRESSURE_INPUTS_SHEET_SPEC.md"
CONNECTORS = ROOT / "hardware/design/CONNECTORS_SHEET_SPEC.md"
DEFAULT_BOARD = ROOT / "hardware/kicad/Toughening/Toughening.kicad_pcb"
DEFAULT_SCHEMATIC = ROOT / "hardware/kicad/Toughening/Schematic1/Toughening.kicad_sch"

R_TOP, R_BOTTOM, R_CHANNEL = 12_000.0, 10_000.0, 1_000.0
MUX_RON_TYP, MUX_RON_MAX, TOL = 70.0, 200.0, 0.01

def footprint_chunks(text: str) -> dict[str, str]:
    refs = list(re.finditer(r'\(fp_text reference "([^"]+)"', text))
    result = {}
    for i, m in enumerate(refs):
        start = text.rfind("(footprint", 0, m.start())
        end = text.find("(footprint", m.end())
        result[m.group(1)] = text[start:end if end >= 0 else len(text)]
    return result

def pad_net(chunk: str, number: str) -> str | None:
    m = re.search(r'\(pad "' + re.escape(number) + r'"[\s\S]*?\(net \d+ "([^"]+)"\)', chunk)
    return m.group(1) if m else None

def symbol_chunks(text: str) -> dict[str, str]:
    refs = list(re.finditer(r'\(property "Reference" "([^"]+)"', text))
    result = {}
    for m in refs:
        start = text.rfind("(symbol ", 0, m.start())
        end = text.find("\n  (symbol ", m.end())
        if end < 0:
            end = text.find("\n  (sheet ", m.end())
        result[m.group(1)] = text[start:end if end >= 0 else len(text)]
    return result

def main() -> int:
    board = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_BOARD
    schematic = Path(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_SCHEMATIC
    if not board.is_file() or not schematic.is_file():
        raise SystemExit("Current KiCad PCB and schematic are required.")
    pcb_text = board.read_text(encoding="utf-8")
    sch_text = schematic.read_text(encoding="utf-8")
    footprints, symbols = footprint_chunks(pcb_text), symbol_chunks(sch_text)
    expected = {
        "R46": ("12kΩ", "A00", "GPIO34"), "R47": ("10kΩ", "GND", "GPIO34"),
        "R74": ("12kΩ", "A01", "GPIO35"), "R75": ("10kΩ", "GND", "GPIO35"),
    }
    errors = []
    for ref, (value, pad2, pad1) in expected.items():
        fp, sym = footprints.get(ref, ""), symbols.get(ref, "")
        if not fp or f'(fp_text value "{value}"' not in fp:
            errors.append(f"{ref}: PCB footprint/value must be {value}")
        if pad_net(fp, "1") != pad1 or pad_net(fp, "2") != pad2:
            errors.append(f"{ref}: expected PCB pad1={pad1}, pad2={pad2}; got {pad_net(fp,'1')}, {pad_net(fp,'2')}")
        if not sym or f'(property "Value" "{value}"' not in sym:
            errors.append(f"{ref}: schematic value must be {value}")
    for ref in ("MT1", "MT2"):
        if ref in footprints or ref in symbols:
            errors.append(f"{ref}: obsolete adjustable trimmer remains")
    if pad_net(footprints.get("MUT1", ""), "24") != "A00":
        errors.append("MUT1.24 must connect to A00")
    if pad_net(footprints.get("MUT2", ""), "24") != "A01":
        errors.append("MUT2.24 must connect to A01")

    # Every one of the 32 sensor inputs has its own 1 kΩ series resistor
    # and BAT54S dual-series clamp; pinout must match the rail-clamp topology.
    for ai in range(1, 33):
        station = (ai + 1) // 2
        mux_channel = station if ai % 2 else 16 + station
        mux_net = f"M{mux_channel}"
        resistor_ref = f"R{4 + ai}"
        resistor_fp = footprints.get(resistor_ref, "")
        if f'(fp_text value "1kΩ"' not in resistor_fp:
            errors.append(f"{resistor_ref}: expected 1 kΩ channel series resistor")
        if pad_net(resistor_fp, "1") != mux_net or pad_net(resistor_fp, "2") != f"AI{ai}":
            errors.append(f"{resistor_ref}: incorrect AI{ai} to {mux_net} series path")
        # Schematic reference designators interleave upper/lower by station,
        # while MUX nets are grouped by bank: D1,D3,...D31 map to M1..M16;
        # D2,D4,...D32 map to M17..M32.
        diode_ref = f"D{2 * station - 1}" if ai % 2 else f"D{2 * station}"
        diode_fp = footprints.get(diode_ref, "")
        if f'(fp_text value "BAT54S"' not in diode_fp:
            errors.append(f"{diode_ref}: expected BAT54S input clamp")
        if (pad_net(diode_fp, "1"), pad_net(diode_fp, "2"), pad_net(diode_fp, "3")) != ("GND", "+5V", mux_net):
            errors.append(f"{diode_ref}: expected BAT54S pin1=GND, pin2=+5V, pin3={mux_net}")

    # Clamp at the ESP32-side ADC and OneWire nodes.
    for ref, signal in (("D33", "GPIO34"), ("D34", "GPIO35"), ("D35", "GPIO25")):
        fp = footprints.get(ref, "")
        if f'(fp_text value "BAT54S"' not in fp or (pad_net(fp, "1"), pad_net(fp, "2"), pad_net(fp, "3")) != ("GND", "3V3", signal):
            errors.append(f"{ref}: expected BAT54S pin1=GND, pin2=3V3, pin3={signal}")

    # The selected physical station jack is 6P4C. The current board still
    # carries a 4P4C footprint, which cannot mate with the selected 6P4C plug.
    connector_refs = [f"ST{station}" for station in range(1, 17)] + ["DS18B20_1", "DS18B20_02"]
    for ref in connector_refs:
        fp = footprints.get(ref, "")
        if "4P4C" in fp or "4P4C" in fp.upper():
            errors.append(f"{ref}: board footprint is 4P4C; selected interface is 6P4C; exact 6P4C footprint is still required")

    ratio = R_BOTTOM / (R_BOTTOM + R_TOP + R_CHANNEL + MUX_RON_TYP)
    gain = 1.0 / ratio
    ratio_min = (R_BOTTOM * (1-TOL)) / (R_BOTTOM*(1-TOL)+R_TOP*(1+TOL)+R_CHANNEL*(1+TOL)+MUX_RON_MAX)
    ratio_max = (R_BOTTOM * (1+TOL)) / (R_BOTTOM*(1+TOL)+R_TOP*(1-TOL)+R_CHANNEL*(1-TOL))
    fault_adc_max = 5.25 * ratio_max
    if abs(ratio - 0.4334638) > 1e-6 or abs(gain - 2.307) > 1e-6:
        errors.append("divider math no longer matches the documented nominal gain")
    if fault_adc_max >= 2.45:
        errors.append(f"5.25 V high-side case reaches {fault_adc_max:.3f} V; exceeds provisional 2.45 V target")

    spec = SPEC.read_text(encoding="utf-8")
    connectors = CONNECTORS.read_text(encoding="utf-8")
    for token in ("12.0 kΩ", "10.0 kΩ", "0.43346", "2.307", "1 kΩ per-channel series resistor"):
        if token not in spec:
            errors.append(f"pressure spec missing {token}")
    for token in ("Four electrical contacts are used:", "PRESSURE_UPPER_STxx", "PRESSURE_LOWER_STxx", "+5V_SYS", "GND_SENSOR"):
        if token not in connectors:
            errors.append(f"connector contract missing {token}")

    if errors:
        print("Pressure front-end validation: FAIL")
        for item in errors: print(" - " + item)
        return 1
    print("Pressure front-end validation: PASS (structural/math only)")
    print(f"Nominal effective ratio={ratio:.6f}, reconstruction gain={gain:.3f}")
    print(f"5.25 V fault case worst-tolerance ADC={fault_adc_max:.3f} V; ratio envelope={ratio_min:.6f}..{ratio_max:.6f}")
    print("Bench validation and per-board ADC calibration remain mandatory.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
