# CONNECTORS Sheet Capture Specification

Status: **electrical interface roles confirmed; physical pin numbering and footprints remain TBD**.

This specification defines the station cable interface for the 16-station Toughening controller. It intentionally does not assign physical 6P6C contact numbers until the exact jack/plug drawing, viewing convention and a continuity-checked harness are available.

## Station connectors

Use one 6-position connector per station (J_ST01 through J_ST16). All six contacts are electrically used.

| Electrical role | Net for station xx | Direction at motherboard | Notes |
|---|---|---|---|
| Upper nozzle pressure | PRESSURE_UPPER_STxx | Input | 0.5–4.5 V nominal sensor output; route to upper-bank analog conditioning |
| Lower nozzle pressure | PRESSURE_LOWER_STxx | Input | 0.5–4.5 V nominal sensor output; route to lower-bank analog conditioning |
| Sensor supply | +5V_SENSOR | Output | 5 V supply to both station pressure sensors |
| Sensor return | GND_SENSOR | Return | Pressure sensor 0 V; connect to ADC reference at the explicitly selected single-point bond |
| PLC station active | PLC_STxx_ACTIVE | Input | Switched +24 V when station is active; feeds only the isolated PC817 field-side series circuit |
| PLC field return | PLC_RETURN_0V | Return | Dedicated isolated field-side return; must not be bonded to GND_SENSOR or GND_LOGIC |

## Isolation and grounding constraints

- PLC_STxx_ACTIVE and PLC_RETURN_0V form the field-side loop for that station's PC817 input LED and series indicator path.
- PLC_RETURN_0V remains isolated from GND_LOGIC by the PC817 barrier.
- Do not connect PLC_RETURN_0V to GND_SENSOR at the station connector, motherboard, or elsewhere in the schematic.
- GND_SENSOR is the analog sensor return. Its intentional single-point bond to the ESP32 ADC reference must be shown explicitly on the POWER/ANALOG grounding design, not hidden in a connector symbol.
- +5V_SENSOR and GND_SENSOR serve the two pressure sensors; do not imply that the PLC loop uses either conductor as its return.
- Keep pressure analog traces away from switching nodes and high-current power paths; use a deliberate analog return strategy.

## Capture rules

1. Use a consistent connector reference scheme J_ST01…J_ST16.
2. Give each connector six pins and six named net connections. No contact is marked NC/reserved.
3. Use generic 6-position connector symbols until the exact jack manufacturer/part number and footprint are selected.
4. Leave physical pin numbering unresolved in the documentation until the connector's mating-face and solder-side views are reconciled.
5. Once verified, record the pin-1 marker, viewing direction, contact numbering, cable color map and end-to-end continuity results in this file.
6. Cross-reference the station's PLC input channel STxx to the matching isolated PC817 channel and MUX-S input.
7. Verify connector current rating for +5V_SENSOR, contact resistance, cable conductor gauge, voltage rating and strain relief before release.

## Release blockers

- Exact 6P6C jack part number and footprint.
- Confirmed mating-face and PCB-side pin numbering.
- Verified cable wiring/continuity for all six conductors.
- Pressure sensor current per station and aggregate +5V_SENSOR connector/rail current.
- Environmental suitability, retention and cable strain relief.

No fabrication-ready claim is permitted while these items remain open.
