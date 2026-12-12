# Pressure-station harness voltage-drop and shared-return audit

Date: 2026-12-12  
Status: **engineering study only — no wire gauge, connector rating, topology or PCB copper is released.**  
Scope: 16 station pressure ports, each carrying two 0.5–4.5 V pressure signals plus shared +5V_SYS and GND_SENSOR on a four-contact RJ11 6P4C harness.

## 1. Evidence and known constraints

The current project architecture assigns four used conductors per pressure station:
- upper pressure output;
- lower pressure output;
- +5V_SYS shared by both sensors;
- GND_SENSOR shared by both sensors.

The sensor NTC conductors are unused and must remain unconnected. The preliminary user-supplied sensor maximum is 15 mA each, hence 30 mA per station and 480 mA for all 32 sensors. The stated sensor supply window is 4.75–5.25 V. These values are not yet tied to an exact manufacturer/part-number datasheet.

The two analog outputs are measured relative to the same shared sensor return. The present architecture therefore has **one shared return conductor per station**, not an independent Kelvin return for each analog output. The board has one intentional GND_SENSOR-to-GND_LOGIC bond at R_GND_SENSOR_BOND. The 12 kΩ/10 kΩ pressure dividers are at the MUX common outputs; they do not remove field-harness ground offset.

No station cable length, copper gauge, conductor material, contact resistance, crimp quality, cable routing or exact RJ11 contact rating has been verified. Do not infer any of these from the 6P4C designation.

## 2. Parametric cable-drop calculation

For a two-wire power pair with equal conductor gauge, approximate copper resistance at 20 °C:

\`\`\`
R_loop = 2 × L_one_way × R_wire_per_m
V_drop = I_station × (R_loop + R_contacts + R_splices)
V_sensor = V_board_distribution − V_drop
\`\`\`

For the first-order example only, use 30 mA station current, 5.000 V at the board distribution node, copper resistance values of 0.0842 Ω/m (AWG24), 0.1339 Ω/m (AWG26) and 0.2129 Ω/m (AWG28), and omit contacts/splices. These are illustrative nominal copper calculations, not a wire specification or acceptance result.

| Wire | One-way length | Pair resistance | Cable drop at 30 mA | Sensor V from 5.000 V |
|---|---:|---:|---:|---:|
| AWG24 | 1 m | 0.168 Ω | 5.1 mV | 4.995 V |
| AWG24 | 5 m | 0.842 Ω | 25.3 mV | 4.975 V |
| AWG24 | 10 m | 1.684 Ω | 50.5 mV | 4.949 V |
| AWG24 | 20 m | 3.368 Ω | 101.0 mV | 4.899 V |
| AWG26 | 1 m | 0.268 Ω | 8.0 mV | 4.992 V |
| AWG26 | 5 m | 1.339 Ω | 40.2 mV | 4.960 V |
| AWG26 | 10 m | 2.678 Ω | 80.3 mV | 4.920 V |
| AWG26 | 20 m | 5.356 Ω | 160.7 mV | 4.839 V |
| AWG28 | 1 m | 0.426 Ω | 12.8 mV | 4.987 V |
| AWG28 | 5 m | 2.129 Ω | 63.9 mV | 4.936 V |
| AWG28 | 10 m | 4.258 Ω | 127.7 mV | 4.872 V |
| AWG28 | 20 m | 8.516 Ω | 255.5 mV | 4.745 V |

At 20 m one-way AWG28, the idealized result is already slightly below the stated 4.75 V lower sensor limit before connector, crimp, temperature and distribution losses. This does not prove the installed harness fails; it shows why cable length/gauge and contact resistance cannot be left unspecified.

Copper resistance increases with conductor temperature. Use measured hot harness resistance or apply the actual cable manufacturer's temperature coefficient and operating temperature; do not use the 20 °C table as a hot-cabinet guarantee.

## 3. Shared ground return is also a measurement error path

The return conductor carries the combined supply current of both sensors. Its voltage rise at the station is approximately:

\`\`\`
V_GND_station − V_GND_board ≈ I_station × (R_return_wire + R_return_contacts)
\`\`\`

The sensor outputs are referenced to the local sensor ground. The ESP32 ADC reference is referenced to board GND_SENSOR. Therefore the board can see an additive signal offset approximately equal to the local return-ground rise, in addition to the supply-side drop. A board-level +5 V measurement at GPIO32 cannot measure or correct this station-specific ground offset.

For a symmetrical pair with equal +5 V and return conductors, the total supply drop is the sum of both conductor drops, but the signal-reference error due to ground lift is approximately the return-conductor share. This distinction must be preserved in the error budget; do not count the full pair drop as the signal offset, and do not assume it is zero.

A simple illustration at 30 mA and 10 m one-way:
- AWG24 return conductor alone: about 25.3 mV ground lift;
- AWG26: about 40.2 mV;
- AWG28: about 63.9 mV.

These are before contacts and hot-copper correction. Pressure error depends on the confirmed sensor transfer function and ADC chain; no pressure-accuracy budget has yet been approved, so these millivolts cannot yet be declared acceptable or unacceptable.

## 4. Four-conductor architecture trade-off

The existing four-contact RJ11 interface cannot provide two analog signal/return twisted pairs **and** separate +5 V and power return simultaneously. Options to evaluate, not decisions:

1. Retain four conductors and the shared return, but specify cable length/gauge, low-resistance contacts, star/home-run routing, and qualify the complete station voltage and ground offset.
2. Change the harness/connector to provide a dedicated signal reference or separate return path(s). This requires a connector/contact-count and BOM change, not a firmware assumption.
3. Move analog conversion closer to the sensors and transmit a suitably protected digital interface, which is a larger architecture change and needs EMC/grounding review.
4. Add a separate remote-sense conductor only if connector capacity and fault behavior permit; one sense conductor cannot independently resolve every station's local ground reference.

Do not parallel spare contacts or repurpose an unused contact until the exact jack's contact population, pinout, cable and PCB tail mapping are physically qualified.

## 5. Required measurements before choosing a harness

For each of the 16 stations, record:
- actual one-way cable length and manufacturer/part number;
- copper gauge, strand count, conductor material and temperature rating;
- contact-to-contact resistance for +5 V and GND, including crimp/termination;
- current drawn by each installed sensor and combined station current;
- +5 V at the board distribution node and at the sensor connector under load;
- local sensor ground relative to board GND_SENSOR under load;
- both sensor output voltages measured locally relative to local sensor ground and again at the board ADC reference;
- connector contact temperature after thermal soak at worst intended ambient;
- startup/load-step minima and maxima with oscilloscope capture.

Test at no load, one station, eight stations, all 16 stations, and worst-case sensor current. Include the real longest cable, hottest intended ambient, minimum qualified board supply and the ESP32/Wi-Fi operating state. Use a calibrated DMM for static drops and a scope for transients.

## 6. Proposed acceptance gates

- Every sensor connector remains within the confirmed sensor supply range (currently user-supplied 4.75–5.25 V) across steady-state and validated transient conditions.
- Ground-offset contribution plus cable/contact resistance variation fits the formally approved pressure error budget over the full pressure range.
- Contact and conductor temperature rise remain within the exact connector/cable manufacturer's ratings with suitable derating.
- No station's output is outside the MUX recommended input range during normal operation, startup, unplug/replug or credible miswire cases.
- All station cables are labeled and tested end-to-end; straight/reverse cable mapping is documented.
- If the worst-case ground offset is material, redesign the return topology or connector before relying on a single board-level 5 V sense measurement or per-channel calibration.

## 7. Release decision

**HOLD.** Do not select AWG, declare the RJ11 current rating adequate, raise the 5 V regulator setpoint, add a second ground bond, or modify the schematic/BOM based on this study alone. Exact cable lengths/gauge, connector sample ratings, pressure accuracy budget and bench measurements are still missing.

Related records:
- `POWER_BUDGET_AND_REGULATOR_QUALIFICATION.md` §2.1 and §2.3;
- `PHYSICAL_CONNECTOR_PINOUT_AND_FOOTPRINT_AUDIT.md`;
- `PRESSURE_INPUT_PROTECTION_BOUNDARY_AUDIT.md`;
- `OPEN_ITEMS.md` H17, H24 and H25.
