#!/usr/bin/env python3
"""Regression-check known Toughening electrical calculations (not certification)."""
from __future__ import annotations
from math import isclose

r_top, r_bottom, r_channel = 12_000.0, 10_000.0, 1_000.0
mux_ron_typ, mux_ron_max = 70.0, 200.0
ratio = r_bottom / (r_bottom + r_top + r_channel + mux_ron_typ)
gain = 1.0 / ratio
sensor_max, fault_case = 4.5, 5.25
adc_sensor_max = sensor_max * ratio
adc_fault_nominal = fault_case * ratio
ratio_max = (r_bottom * 1.01) / (r_bottom * 1.01 + r_top * 0.99 + r_channel * 0.99)
adc_fault_worst = fault_case * ratio_max

plc_voltage_max, led_drop_min, plc_resistor = 30.0, 2.6, 4_700.0
plc_resistor_min = plc_resistor * 0.95
plc_current_max = (plc_voltage_max - led_drop_min) / plc_resistor_min
plc_resistor_power_max = plc_current_max**2 * plc_resistor_min
plc_bank_power_16 = 16 * plc_resistor_power_max

mux_vcc_max = 5.25
hc_vih_min = 0.7 * mux_vcc_max
mux_high_acceptance = hc_vih_min + 0.4
sensor_rail_current_minimum = 32 * 0.015

checks = [
    (isclose(ratio, 0.4334638, rel_tol=0, abs_tol=1e-6), "effective pressure divider ratio"),
    (isclose(gain, 2.307, rel_tol=0, abs_tol=1e-9), "pressure reconstruction gain"),
    (isclose(adc_sensor_max, 1.9506, rel_tol=0, abs_tol=0.002), "ADC voltage at 4.5 V sensor output"),
    (adc_fault_worst < 2.45, "5.25 V fault case below provisional ADC target"),
    (isclose(plc_current_max, 0.0061366, rel_tol=0, abs_tol=1e-7), "PLC maximum current"),
    (isclose(plc_resistor_power_max, 0.168, rel_tol=0, abs_tol=0.002), "PLC resistor dissipation"),
    (isclose(hc_vih_min, 3.675, rel_tol=0, abs_tol=1e-12), "HC VIH at 5.25 V"),
    (isclose(mux_high_acceptance, 4.075, rel_tol=0, abs_tol=1e-12), "HC VIH plus margin"),
    (isclose(sensor_rail_current_minimum, 0.480, rel_tol=0, abs_tol=1e-12), "32-sensor 5 V load lower bound"),
]
failed = [name for ok, name in checks if not ok]
if failed:
    raise SystemExit("Electrical calculation regression FAILED: " + ", ".join(failed))

print("Electrical calculation regression: PASS (arithmetic only)")
print(f"Pressure path: ratio={ratio:.6f}, inverse gain={gain:.3f}")
print(f"4.5 V sensor -> {adc_sensor_max:.3f} V ADC; 5.25 V high-side -> {adc_fault_nominal:.3f} V nominal")
print(f"5.25 V high-side worst resistor tolerance -> {adc_fault_worst:.3f} V ADC")
print(f"PLC input at 30 V: Imax={plc_current_max*1000:.2f} mA, Pmax={plc_resistor_power_max:.3f} W each")
print(f"16-channel simultaneous PLC resistor dissipation={plc_bank_power_16:.2f} W")
print(f"CD74HC4067 at 5.25 V: VIHmin={hc_vih_min:.3f} V; require >= {mux_high_acceptance:.3f} V with 0.4 V margin")
print(f"32 pressure sensors at 15 mA each: >= {sensor_rail_current_minimum*1000:.0f} mA sensor-only 5 V load")
print("OPEN RELEASE GATES: MUX address HIGH bench margin; PLC resistor thermal derating; converter/power qualification; ADC calibration.")
