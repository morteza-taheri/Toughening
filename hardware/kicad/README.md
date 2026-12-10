# KiCad Workspace

This directory is reserved for the native KiCad project, schematic sheets, PCB layout, libraries, and manufacturing outputs.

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

## Current state
The electrical requirements and block architecture have been recorded in the parent hardware documents. The native schematic and PCB are not yet released. They will be authored only after the open electrical decisions are resolved, so that the first schematic does not encode unverified assumptions.

Use the KiCad version recorded in the project once the project file is initialized. Keep project-local symbols/footprints in lib/; do not rely on undocumented workstation-only libraries.

## Design conventions
- Use explicit net names: +24V_FIELD, PLC_RETURN_0V, +5V_SENSOR, GND_SENSOR, +3V3_LOGIC, GND_LOGIC, MUX_ADDR0..3, PRESSURE_UPPER_ADC, PRESSURE_LOWER_ADC, STATION_STATUS, ONEWIRE_DATA.
- Separate sheets by power, pressure acquisition, PLC isolation, temperature, ESP32 and connectors.
- Include test points and connector pin-1/orientation markings.
- Run ERC and DRC; document all intentional exclusions.
- Do not publish Gerbers as production outputs until the release gate in ../design/OPEN_ITEMS.md is satisfied.
