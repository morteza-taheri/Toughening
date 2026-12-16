# ProtoFlow KiCad Electrical Review — 2026-12-16

Branch: `fix/kicad-electrical-review`  
Scope: current ProtoFlow project under `hardware/kicad/Toughening`.

## User constraint

The user authorized corrections but explicitly deferred regulator selection. No regulator selection, converter model, converter footprint, 24 V input topology or regulator-related schematic/PCB net was changed in this review. The existing MP1584EN input-voltage concern remains open and must not be interpreted as approved.

## Verified and corrected

- GPIO25 is dedicated to the shared DS18B20 OneWire bus.
- GPIO27 is a separate station-status input; the former GPIO25/GPIO27 short is corrected.
- The relay-coil supply is unified on `+5V`; there is no separate unpowered `5V` rail.
- GPIO36 has an external 10 kΩ pull-up to 3V3.
- Three relay outputs use IRLML6344 low-side drivers, 10 kΩ gate pull-downs and US1M coil flyback diodes.
- Relay contact terminals map NC / COM / NO to each three-position output connector.
- The 16 station pressure connectors map upper/lower analog channels to the matching two MUX banks. The 16 station jacks and both DS18B20 jacks currently use 4P4C footprints, although the selected interface is 6P4C; this is a fabrication blocker.
- D1…D32 provide BAT54S rail clamps on all 32 MUX input nets; D33/D34 clamp the two ADC nodes to 3V3 and D35 clamps the GPIO25 OneWire node. Their pin-to-rail topology has been checked against the BAT54S datasheet.
- The BAT54S clamp family uses the intended series-clamp orientation: pin 1 to GND, pin 3 to the protected signal, pin 2 to +5V. Verify the actual procured manufacturer/marking and module implementation.
- The adjustable ADC trimmers MT1/MT2 were removed. Fixed values are R46/R74 = 12 kΩ and R47/R75 = 10 kΩ; A00/A01 connect directly to the divider upper resistors.
- Corrected a critical BOM metadata mismatch: R46/R74 now specify UNI-ROYAL 1206W4F1202T5E (LCSC C17912, 12 kΩ), and R47/R75 specify UNI-ROYAL 1206W4F1002T5E (LCSC C17902, 10 kΩ). The prior metadata pointed to 1 kΩ and 4.02 kΩ parts respectively despite the schematic value labels. The CI resistor contract now checks these exact MPNs and LCSC identifiers separately from the 32 channel-series 1 kΩ resistors.
- Firmware reconstruction now uses nominal gain 2.307, accounting for the 1 kΩ per-channel series resistor and 70 Ω typical CD74HC4067 RON. A pure conversion unit test has been added.

## Pressure path calculation

Nominal effective transfer:

`V_ADC / V_SENSOR = 10k / (10k + 12k + 1k + 70Ω) = 0.43346`

Nominal inverse gain: 2.307.

- 4.5 V sensor output → approximately 1.951 V ADC.
- 5.25 V high-side/fault case → approximately 2.276 V nominal.
- With 1% resistor tolerances and MUX RON between 0 and 200 Ω, the calculated high-side case remains below approximately 2.31 V.

This is arithmetic based on assumed component values, not a hardware measurement. Exact MUX marking, sensor output impedance, clamp leakage, ADC transfer and transient behavior remain to be verified. Calibrate GPIO34 and GPIO35 independently on the assembled board.

## Remaining electrical holds

### Station connector footprint mismatch — fabrication blocker

The user's selected station connector is a right-angle RJ11 6P4C jack. The current PCB uses `Altium:RJ11-TH_616-PCB-4P4C-90` on ST1…ST16 (and also on the two DS18B20 connector positions). A 4P4C jack is not mechanically interchangeable with a 6P4C jack; the selected plug will not mate correctly. The 6P4C mechanical footprint must be based on the exact delivered jack drawing or physical measurements (body width/depth, contact-pin positions, locating pegs, retention tabs and pin-1 orientation). No substitute footprint has been guessed. The current board must not be fabricated until this is corrected and the station harness contact numbering is verified.

### Pressure-input 24 V miswire limitation

D1…D32 clamp the MUX input nets to GND and +5V through BAT54S devices, with 1 kΩ series resistors R5…R36. This is suitable only for the documented low-voltage sensor-output envelope pending bench validation; it is **not a qualified 24 V miswire protector**. If 24 V is applied to a pressure signal while the clamp conducts near the 5 V rail, the 1 kΩ resistor can dissipate roughly 0.35 W (using about 5.3 V clamp level), exceeding a typical 1206 0.25 W rating, and the clamp can inject current into the +5V rail. Define whether 24 V miswire is a required fault case before release. If it is, redesign the series impedance/clamp/rail-energy path and recalculate settling and ADC gain; do not assume the existing 1 kΩ resistor makes this fault safe.

### PLC input resistor thermal margin

DR1…DR20 are 4.7 kΩ 1206 parts corresponding to the 250 mW UNI-ROYAL 1206W4F4701T5E family. Using the documented 30 V case, 2.6 V combined LED drop and −5% resistor tolerance gives approximately 6.14 mA and 0.168 W per resistor. Sixteen simultaneously active channels would dissipate approximately 2.69 W across the bank. The resistor is below its nominal 250 mW rating at room temperature, but derating, board ambient and aggregate heating have not been qualified. Measure with all inputs active; use a suitably rated package or redesign only after confirming the real operating envelope.

### Station-status output CTR

The current direct U4 PC817 path uses R52 = 1.5 kΩ and R49 = 330 Ω, resulting in approximately 2.08 mA LED current. The exact installed part is Sharp PC817X2NIP0F, rank B, with a datasheet minimum CTR of 130% at IF=5 mA and VCE=5 V. The 16 station optocouplers therefore have substantially more sink capability than a generic PC817 grade: at 24 V input, their LED current is approximately 4.55 mA, while the status-MUX pull-up requires about 3.33 mA. This is plausible but the datasheet minimum is specified at 5 mA, not 4.55 mA, so validate the selected channel LOW voltage under minimum PLC voltage and temperature. U4's 2.08 mA LED current is below the CTR test point; its GPIO27 load is about 0.33 mA with R50=10 kΩ. Verify U4's LOW voltage across temperature and ageing. A buffered HCT14/NPN alternative is documented but has not been added.

### MUX address levels

The PC817 emitter-follower address stages must be measured at the actual CD74HC4067 S0–S3 pins. At 5.25 V supply, TI HC VIH(min) is 3.675 V; with 0.4 V design margin, the target is at least 4.075 V. The former 3.5 V criterion is insufficient at this rail. Verify actual module IC marking, rail maximum and all address patterns.

## PCB and release status

The current PCB contains 208 placed footprints but **zero copper tracks and zero vias**. It remains a placement-only board. Edge.Cuts, full routing, final ERC/DRC, creepage/clearance, connector/mechanical verification, power/thermal qualification and bench acceptance are still required. It is not ready for fabrication.

The KiCad CI netlist-export stage is currently failing before the schematic-to-PCB parity and optocoupler checks run. Firmware compilation passed on the latest branch run; the new pressure-conversion native test will be included in the next run.

## Explicitly unchanged

- Regulator selection and the direct 24 V converter-input stage.
- Regulator footprints and related BOM choices.
- Existing 24 V input power path.

These remain deferred until the user completes the regulator review.
