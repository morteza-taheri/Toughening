# Initial Bill of Materials

This is the user's supplied inventory for the first hardware-design pass. All listed items are reported by the user as already supplied and available. Quantities are planning quantities; passive values, footprints, ratings and exact module variants still require schematic-level verification.

| Item | Part / description | Qty | Intended use | Design status |
|---|---|---:|---|---|
| 1 | LM2596 adjustable DC-DC buck module | 2 | 24 V to 5 V and 24 V to 3.3 V | Verify actual module topology, current and thermal rating |
| 2 | CD74HC4067 16-channel mux module | 3 | Upper pressure, lower pressure, station status; all designed for 5 V VCC | Verify IC marking, VCC and board pin labels |
| 3 | 6P6C right-angle female jack | 16 | One per station | Verify pin numbering and footprint |
| 4 | 2-way Phoenix-style screw terminal | 1 | 24 V input | Verify pitch/current rating |
| 5 | 5×20 mm fuse holder | 3 | Main, 5 V, 3.3 V branches | Fuse values TBD by current budget |
| 6 | BAT54S Schottky diode | 32 | Proposed analog input protection | Pinout/topology verification required |
| 7 | PC817C SMD optocoupler | 24 | 16 station inputs, 4 MUX address emitters, 2 reserved outputs, 2 reserved inputs | Verify exact CTR grade, pinout and footprint |
| 8 | 4.7 kΩ SMD 0805 resistor | 16 | Existing/tested PLC input current limiting arrangement | Preserve tested circuit; verify package power |
| 9 | Red SMD LED 0805 | 16 | Station-active indication | Preserve tested circuit and confirm current limit |
| 10 | 10 kΩ SMD 0805 resistor | 4 | Pull-down from each PC817 emitter to MUX address net ground | Verify physical topology |
| 11 | 300 Ω series resistors | 4 | PC817 address LED current limiting from +3V3_LOGIC | Previously selected address-drive value; confirm stock/footprint |
| 12 | 10 kΩ trimmer potentiometer | 2 | Initially proposed ADC divider adjustment | Not recommended for fixed production divider; reserve pending review |
| 13 | XH 3-pin connector | 2 | Upper/lower DS18B20 probes | Pinout and cable orientation TBD |
| 14 | 4.7 kΩ SMD 0805 resistor | 2 | DS18B20 pull-up (user inventory) | One bus normally needs one pull-up; second may be spare |
| 15 | XH 4-pin connector | 1 | I2C expansion / service | Reserve; pinout TBD |
| 16 | Double-sided FR-4 copper-clad board, 15×20 cm | 1 | Initial toner-transfer prototype | Not assumed to be final PCB fabrication material |

## PC817 allocation

The stated 24-piece allocation is:
- 16 channels for the station PNP-active signals;
- 4 channels for the shared MUX address interface;
- 2 channels reserved for future digital outputs;
- 2 channels reserved for future digital inputs.

The two reserved input/output channels are not included in the current functional design and should not consume GPIOs until the pin map is reviewed.

## Notes

- No unlisted component is silently assumed to be in stock. The four 300 Ω address LED resistors are recorded from the previously agreed address-interface design; confirm that the physical stock quantity is four before schematic freeze.
- A module's advertised peak current is not the same as guaranteed continuous current on the finished board.
