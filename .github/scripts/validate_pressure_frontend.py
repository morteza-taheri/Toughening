#!/usr/bin/env python3
"""Check the pressure ADC divider candidate and the four-wire RJ11 contract.

This is a documentation/math guard, not electrical certification or a substitute
for measured ADC, MUX, sensor and clamp behavior.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPEC = ROOT / "hardware/design/PRESSURE_INPUTS_SHEET_SPEC.md"
CONNECTORS = ROOT / "hardware/design/CONNECTORS_SHEET_SPEC.md"
BOM = ROOT / "hardware/bom/BOM.md"

r_top = 12_000.0
r_bottom = 10_000.0
tolerance = 0.01
sensor_nominal_max = 4.5
mux_fault_case = 5.25

ratio = r_bottom / (r_top + r_bottom)
ratio_min = (r_bottom * (1 - tolerance)) / (
    r_top * (1 + tolerance) + r_bottom * (1 - tolerance)
)
ratio_max = (r_bottom * (1 + tolerance)) / (
    r_top * (1 - tolerance) + r_bottom * (1 + tolerance)
)
adc_nominal_max = sensor_nominal_max * ratio
adc_worst_case_max = mux_fault_case * ratio_max
r_th = (r_top * r_bottom) / (r_top + r_bottom)

assert abs(ratio - 0.4545454545) < 1e-9
assert 2.04 < adc_nominal_max < 2.05
assert 2.40 < adc_worst_case_max < 2.42
assert 5_400 < r_th < 5_500
assert adc_worst_case_max < 2.5, "candidate no longer meets its provisional 2.5 V design target"

spec = SPEC.read_text(encoding="utf-8")
connectors = CONNECTORS.read_text(encoding="utf-8")
bom = BOM.read_text(encoding="utf-8")

for token in ("12.0 kΩ", "10.0 kΩ", "0.4545", "5.25 V", "2.386 V", "PLC signals are not part of this RJ11 interface"):
    assert token in spec, f"pressure spec missing {token}"
for token in ("Four electrical contacts are used:", "PRESSURE_UPPER_STxx", "PRESSURE_LOWER_STxx", "+5V_SYS", "GND_SENSOR"):
    assert token in connectors, f"connector contract missing {token}"
assert "PLC_RETURN_0V" not in spec.split("## Station pressure connector interface", 1)[1].split("## ADC and MUX interface", 1)[0] or "not part of this RJ11 interface" in spec
assert "12.0 kΩ SMD resistor, 1%" in bom
assert "10.0 kΩ SMD resistor, 1%" in bom

print("Pressure front-end candidate math OK (not a hardware approval).")
print(f"Nominal divider ratio: {ratio:.6f}")
print(f"1% resistor ratio range: {ratio_min:.6f} .. {ratio_max:.6f}")
print(f"4.5 V nominal sensor output -> {adc_nominal_max:.3f} V ADC")
print(f"5.25 V high-side case, worst resistor tolerance -> {adc_worst_case_max:.3f} V ADC")
print(f"Divider Thevenin resistance: {r_th:.0f} ohm")
print("RJ11 pressure connector remains four-conductor sensor-only; PLC is separate.")
