# KiCad Workspace

This directory contains the native KiCad project workspace for the Toughening controller.

## Project files

- `Toughening-Hardware.kicad_pro` — initial KiCad project settings.
- `Toughening-Hardware.kicad_sch` — editable A3 functional draft for the power domains and four MUX address optocoupler channels.

## Schematic status

The current sheet is an **editable functional drawing draft**, not yet a pin-level electrical schematic. It records the agreed topology and important acceptance conditions so the design can be reviewed in KiCad without treating unresolved electrical assumptions as released wiring.

The next pass must replace/expand the functional blocks with actual library symbols, pins, wires, net labels, power symbols and test points. Then run ERC in the target KiCad version and review every warning. In particular:

- Verify the exact LM2596 module terminal order and common-ground arrangement.
- Verify the PC817C SMD package pin numbering and footprint.
- Draw each of the four PC817 emitter-follower channels explicitly and preserve the 10 kΩ pull-downs.
- Keep the >=3.5 V MUX address HIGH-level bench test as a hard acceptance gate; it is not guaranteed by the PC817 CTR specification.
- Confirm that the +5 V MUX supply reference and GND_LOGIC are intentionally common for the emitter-follower stages.
- Do not treat the schematic as fabrication-ready or generate production Gerbers from this draft.

## Planned project structure

    hardware/kicad/
      Toughening-Hardware.kicad_pro
      Toughening-Hardware.kicad_sch
      Toughening-Hardware.kicad_pcb
      sym-lib-table
      fp-lib-table
      lib/
        symbols/
        footprints/
      fabrication/
        gerber/
        drill/
        assembly/

## Design conventions

- Use explicit net names: +24V_FIELD, PLC_RETURN_0V, +5V_SENSOR, +5V_MUX, GND_SENSOR, +3V3_LOGIC, GND_LOGIC, MUX_ADDR0..3, PRESSURE_UPPER_ADC, PRESSURE_LOWER_ADC, STATION_STATUS, ONEWIRE_DATA.
- Separate sheets by power, pressure acquisition, PLC isolation, temperature, ESP32 and connectors.
- Include test points and connector pin-1/orientation markings.
- Run ERC and DRC; document all intentional exclusions.
- Do not publish Gerbers as production outputs until the release gate in ../design/OPEN_ITEMS.md is satisfied.
