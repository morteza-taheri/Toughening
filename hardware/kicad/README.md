# KiCad Workspace

This directory contains the native KiCad project workspace for the Toughening controller.

## Project files

- `Toughening-Hardware.kicad_pro` — initial KiCad project settings.
- `Toughening-Hardware.kicad_sch` — editable A3 portrait component-level draft for the 24 V input, two LM2596 module interfaces, branch fuses, and four PC817C MUX-address channels.
- `Toughening.kicad_sym` and `sym-lib-table` — reusable project-local custom symbol library and its registration.

## Current schematic coverage

The current sheet now contains editable KiCad symbols and instances for:
- J1, the two-pin 24 V DC input.
- F1 main 24 V fuse and F2/F3 branch fuses.
- U1/U2, represented as four-terminal LM2596 converter modules (not as the LM2596 IC).
- Four PC817C optocouplers, four 300 ohm LED resistors, and four 10 kohm emitter pull-down resistors.
- Global net labels for the power rails, ESP32 GPIO16..GPIO19, and MUX S0..S3.

The two LM2596 modules are non-isolated. The schematic deliberately labels both module 0 V outputs as GND_LOGIC. PLC_RETURN_0V is not bonded to GND_LOGIC. The pressure-sensor return to ESP32 ADC ground still requires an explicit single-point connection decision in the acquisition sheet.

## Important limitations — not released for fabrication

This is a component-level draft, not a fully reviewed electrical release:
- The LM2596 module terminal order and connector orientation must be checked against the exact physical module.
- Fuse-holder and PC817 SMD footprints are intentionally blank until the exact supplied part/package is confirmed.
- PC817C emitter-follower HIGH level is not guaranteed by CTR alone. Every MUX address input must measure at least 3.5 V with the lowest expected 3V3 rail and all address patterns before connecting the CD74HC4067.
- Confirm the actual PC817 SMD pin numbering and package footprint against the purchased part.
- Verify LED current through each 300 ohm resistor and ESP32 GPIO sink-current margin.
- Confirm 24 V input polarity, fuse ratings, LM2596 input/output current, thermal rise, ripple and decoupling.
- The native PLC_INPUTS KiCad sheet is still pending capture. Its frozen electrical capture specification is documented in `../design/PLC_INPUTS_SHEET_SPEC.md`: 16 × 4.7 kΩ 1206 (≥0.25 W) series resistors, 16 red 0805 indicators, 16 PC817C channels, and one external 4.7 kΩ 0805 pull-up on SIG-S / GPIO27. Their confirmed topology is PLC +24 V → 4.7 kΩ → red indicator LED → PC817 pin 1, pin 2 → PLC 0 V; output pin 4 (collector) → MUX-S channel, pin 3 (emitter) → GND_LOGIC. GPIO27 uses one external 4.7 kΩ 0805 pull-up to +3V3_LOGIC at the MUX-S common output; configure GPIO27 as INPUT. No per-channel pull-down is used. Active PLC pulls the selected signal LOW, matching firmware's active-LOW station interpretation. The 16 tested 4.7 kΩ PLC series resistors retain their value but use 1206 packages rated at least 0.25 W; verify the exact part's working-voltage rating and derating.

KiCad 9.0.8 CLI parsing and PDF export have now been exercised in GitHub Actions. The complete schematic loads and exports to a one-page A3 portrait PDF. The current ERC snapshot is **4 errors and 8 warnings**: four `wire_dangling` errors on the repeated resistor-to-opto paths, four `unconnected_wire_endpoint` warnings on the resistor stubs, and four `global_label_dangling` warnings because the GPIO labels are not yet paired on other sheets. The custom symbol library is registered locally and CI installs the KiCad footprint library package. The remaining wire/pin connectivity must be corrected and verified in KiCad before this sheet is considered electrically valid. Do not generate production Gerbers from this draft.

## Next sheets

1. PLC_INPUTS — 16 isolated station-active inputs and MUX-S common output.
2. PRESSURE_INPUTS — 32 pressure channels, two CD74HC4067 analog muxes, dividers and BAT54S protection.
3. TEMPERATURE — two shared DS18B20 sensors.
4. ESP32_CONNECTORS — DevKit headers, GPIO mapping, programming and test points.
5. PCB — placement, grounding, isolation/clearance, routing and DRC after schematic freeze.

## Design conventions

- Use explicit net names: +24V_IN, +24V_PROTECTED, +24V_TO_BUCK_5V, +24V_TO_BUCK_3V3, +5V_SENSOR_MUX, +3V3_LOGIC, GND_LOGIC, GND_SENSOR, PLC_RETURN_0V, MUX_S0..S3, PRESSURE_UPPER_ADC, PRESSURE_LOWER_ADC, STATION_STATUS and ONEWIRE_DATA.
- Separate sheets by power, pressure acquisition, PLC isolation, temperature, ESP32 and connectors.
- Include test points and connector pin-1/orientation markings.
- Run ERC and DRC; document all intentional exclusions.
- Do not publish fabrication outputs until the release gate in ../design/OPEN_ITEMS.md is satisfied.
