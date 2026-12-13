import argparse
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

HOLD = [
 r"^J1$", r"^U[12]$", r"^U_MUX_(LOWER|STATUS|UPPER)$", r"^U_ESP32$",
 r"^J_(PLC_A|PLC_B)$", r"^J_PLC_RETURN$"
]
def main():
    p = argparse.ArgumentParser()
    p.add_argument("netlist", type=Path)
    p.add_argument("--report", type=Path)
    a = p.parse_args()
    root = ET.parse(a.netlist).getroot()
    comps = root.findall(".//components/comp")
    if not comps:
        print("ERROR: empty component list", file=sys.stderr)
        return 2
    refs = [c.get("ref", "") for c in comps]
    dup = sorted(set(x for x in refs if refs.count(x) > 1))
    if dup:
        print("ERROR: duplicate refs: " + ", ".join(dup), file=sys.stderr)
        return 2
    assigned, blocked, legacy_removed, unexpected = [], [], [], []
    for c in comps:
        ref, value = c.get("ref", ""), c.findtext("value", "")
        fp = (c.findtext("footprint") or "").strip()
        if fp:
            assigned.append((ref, value, fp))
        elif re.fullmatch(r'J_ST\d{2}|J_TEMP_(LOWER|UPPER)|J_I2C_[AB]', ref):
            legacy_removed.append((ref, value))
        elif any(re.fullmatch(pat, ref) for pat in HOLD):
            blocked.append((ref, value))
        else:
            unexpected.append((ref, value))
    lines = [
        "# PCB Footprint Readiness Audit", "",
        "- Components: %d" % len(comps),
        "- Footprints assigned: %d" % len(assigned),
        "- Explicit physical blockers: %d" % len(blocked),
        "- Legacy removed-interface references (no footprint permitted): %d" % len(legacy_removed),
        "- Unexpected unassigned: %d" % len(unexpected), "",
        "> Assigned footprints are candidates until exact part identity, pin mapping and 1:1 fit are verified.", "",
        "## Assigned", "", "| Ref | Value | Footprint |", "|---|---|---|"
    ]
    lines += ["| %s | %s | %s |" % x for x in sorted(assigned)]
    lines += ["", "## Explicit blockers", "", "| Ref | Value |", "|---|---|"]
    lines += ["| %s | %s |" % x for x in sorted(blocked)]
    if legacy_removed:
        lines += ["", "## Legacy removed-interface references — schematic cleanup required", "", "| Ref | Value |", "|---|---|"]
        lines += ["| %s | %s |" % x for x in sorted(legacy_removed)]
    if unexpected:
        lines += ["", "## Unexpected unassigned", "", "| Ref | Value |", "|---|---|"]
        lines += ["| %s | %s |" % x for x in sorted(unexpected)]
    lines += ["", "Board DRC and mechanical validation remain separate release gates.", ""]
    report = "\n".join(lines)
    print(report)
    if a.report:
        a.report.parent.mkdir(parents=True, exist_ok=True)
        a.report.write_text(report, encoding="utf-8")
    if unexpected:
        print("ERROR: unassigned components need explicit hold reasons", file=sys.stderr)
        return 1
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
