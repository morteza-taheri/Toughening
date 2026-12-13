#!/usr/bin/env python3
"""Regression-check known Toughening electrical design calculations.

This script verifies arithmetic only. It deliberately does not select parts or
turn unmeasured assumptions into electrical approval. Open gates are reported
explicitly so CI can stay useful while the physical design is measurement-gated.
"""
from __future__ import annotations

from math import isclose

# Pressure sensor and candidate divider (documented design inputs).
r_top = 12_000.0
r_bottom = 10_000.0
divider_ratio = r_bottom / (r_top + r_bottom)
divider_inverse = 1.0 / divider_ratio
firmware_gain = 5.0 / 3.3
sensor_max = 4.5
adc_at_sensor_max = sensor_max * divider_ratio
firmware_reconstructed = adc_at_sensor_max * firmware_gain
scale_error_pct = (firmware_reconstructed / sensor_max - 1.0) * 100.0

# PLC field input: documented 30 V case, 2.6 V combined LED drop, -5% resistor.
plc_voltage_max = 30.0
led_drop_min = 2.6
plc_resistor = 4_700.0
plc_resistor_tolerance = 0.05
plc_resistor_min = plc_resistor * (1.0 - plc_resistor_tolerance)
plc_current_max = (plc_voltage_max - led_drop_min) / plc_resistor_min
plc_resistor_power_max = plc_current_max**2 * plc_resistor_min
plc_bank_power_16 = 16 * plc_resistor_power_max

# TI CD74HC4067 HC input threshold, with documented 0.4 V design margin.
mux_vcc_max = 5.25
hc_vih_min = 0.7 * mux_vcc_max
mux_high_acceptance = hc_vih_min + 0.4
legacy_high_criterion = 3.5

# Sensor-only 5 V rail lower bound.
sensor_count = 32
sensor_current_max = 0.015
sensor_rail_current_minimum = sensor_count * sensor_current_max

checks = [
    (isclose(divider_ratio, 0.45454545454545453, rel_tol=0, abs_tol=1e-12),
     "12k/10k divider ratio"),
    (isclose(divider_inverse, 2.2, rel_tol=0, abs_tol=1e-12),
     "divider inverse gain"),
    (isclose(firmware_gain, 1.5151515151515151, rel_tol=0, abs_tol=1e-12),
     "legacy firmware gain"),
    (isclose(adc_at_sensor_max, 2.0454545454545454, rel_tol=0, abs_tol=1e-9),
     "ADC voltage at 4.5 V sensor output"),
    (isclose(firmware_reconstructed, 3.0991735537190084, rel_tol=0, abs_tol=1e-9),
     "legacy firmware reconstructed voltage"),
    (isclose(plc_current_max, 0.006136618, rel_tol=0, abs_tol=1e-8),
     "PLC maximum current calculation"),
    (isclose(plc_resistor_power_max, 0.168, rel_tol=0, abs_tol=0.002),
     "PLC resistor maximum dissipation"),
    (isclose(hc_vih_min, 3.675, rel_tol=0, abs_tol=1e-12),
     "HC VIH at 5.25 V"),
    (isclose(mux_high_acceptance, 4.075, rel_tol=0, abs_tol=1e-12),
     "HC VIH plus 0.4 V margin"),
    (isclose(sensor_rail_current_minimum, 0.480, rel_tol=0, abs_tol=1e-12),
     "32-sensor maximum-current lower bound"),
]
failed = [name for ok, name in checks if not ok]
if failed:
    raise SystemExit("Electrical calculation regression FAILED: " + ", ".join(failed))

print("Electrical calculation regression: PASS (arithmetic only)")
print(f"Pressure divider: ratio={divider_ratio:.6f}, inverse gain={divider_inverse:.4f}")
print(f"At {sensor_max:.2f} V sensor output: ADC={adc_at_sensor_max:.3f} V;")
print(f"legacy firmware reconstructs {firmware_reconstructed:.3f} V ({scale_error_pct:.1f}% error)")
print(f"PLC input at 30 V: Imax={plc_current_max*1000:.2f} mA,")
print(f"Rmin={plc_resistor_min:.0f} ohm, Pmax={plc_resistor_power_max:.3f} W each,")
print(f"16-channel simultaneous resistor dissipation={plc_bank_power_16:.2f} W")
print(f"CD74HC4067 at 5.25 V: VIHmin={hc_vih_min:.3f} V;")
print(f"with 0.4 V margin require >= {mux_high_acceptance:.3f} V (3.5 V legacy criterion FAILS)")
print(f"32 pressure sensors at 15 mA each: >= {sensor_rail_current_minimum*1000:.0f} mA sensor-only 5 V load")
print("OPEN RELEASE GATES: firmware/divider gain mismatch; mux address HIGH must be bench-verified;")
print("PLC resistor exact part/thermal derating; complete 5 V/3.3 V loads; fuse and surge coordination.")
