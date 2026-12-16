# ProtoFlow electrical review — current board

- Active branch: `fix/kicad-electrical-review`
- Current design is a 208-footprint, 2-layer placement-only PCB.
- Confirmed: GPIO25 is reserved for the shared DS18B20 OneWire bus; GPIO27 is a separate station-status input; GPIO36 has an external 10 kΩ pull-up; relay coil supply is unified at +5V; three IRLML6344 low-side relay drivers and US1M flyback diodes are present.
- Fixed pressure ADC dividers: R46/R74 = 12 kΩ and R47/R75 = 10 kΩ. MT1/MT2 trimmers have been removed. Include the 1 kΩ series resistor on each selected pressure channel and CD74HC4067 RON in the transfer. Nominal inverse gain is 2.307; bench calibration is mandatory.
- Regulator selection and the 24 V input power stage are intentionally untouched per user instruction.
- The 20 PLC field-input series resistors are 4.7 kΩ 1206 / 250 mW candidates. At the documented 30 V case, calculated dissipation is about 0.168 W each; thermal derating and simultaneous-channel heating remain open.
- The direct U4 status optocoupler path is approximately 2 mA LED current; CTR/logic margin requires bench verification. The buffered HCT14/NPN alternative is documented but not implemented.
- PCB remains unrouted: zero tracks and zero vias; no fabrication approval.

## Next
1. Repair KiCad CLI netlist export in CI, then pass schematic-to-PCB parity and ERC.
2. Run complete DRC after routing and Edge.Cuts definition.
3. Bench-verify MUX address HIGH/LOW, ADC transfer, PLC input thermal behavior and station-status logic.
4. Review physical connector, isolation and creepage requirements before fabrication.
