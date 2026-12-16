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
- The 16 station pressure connectors map upper/lower analog channels to the matching two MUX banks. The user has explicitly confirmed that 4P4C is the intentional connector-interface decision. The 16 station jacks and both DS18B20 jacks therefore correctly retain the 4P4C footprint family; the earlier assumption that 6P4C had been selected was incorrect.
- D1…D32 provide BAT54S rail clamps on all 32 MUX input nets; D33/D34 clamp the two ADC nodes to 3V3 and D35 clamps the GPIO25 OneWire node. Their pin-to-rail topology has been checked against the BAT54S datasheet.
- The BAT54S clamp family uses the intended series-clamp orientation: pin 1 to GND, pin 3 to the protected signal, pin 2 to +5V. Verify the actual procured manufacturer/marking and module implementation.
- The adjustable ADC trimmers MT1/MT2 were removed. Fixed values are R46/R74 = 12 kΩ and R47/R75 = 10 kΩ; A00/A01 connect directly to the divider upper resistors.
- Corrected a critical BOM metadata mismatch: R46/R74 now specify UNI-ROYAL 1206W4F1202T5E (LCSC C17912, 12 kΩ), and R47/R75 specify UNI-ROYAL 1206W4F1002T5E (LCSC C17902, 10 kΩ). The prior metadata pointed to 1 kΩ and 4.02 kΩ parts respectively despite the schematic value labels. The CI resistor contract now checks these exact MPNs and LCSC identifiers separately from the 32 channel-series 1 kΩ resistors.
- Connected R46 pin 2 to schematic net A00 and R74 pin 2 to A01; KiCad ERC no longer reports these two divider pins/labels as dangling. The PCB pressure-clamp diode references were renumbered to match the schematic’s station-interleaved designators (upper D1/D3/…/D31; lower D2/D4/…/D32) without moving footprints or changing copper nets. The CI schematic/PCB net-parity check now passes across all 208 components/footprints and 690 connected pins.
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

### Connector interface — 4P4C confirmed by user

The user has explicitly confirmed that 4P4C is the intended interface decision for all 16 station connectors and both DS18B20 connectors. The presence of `Altium:RJ11-TH_616-PCB-4P4C-90` on ST1…ST16 and the two temperature connector positions is therefore not a footprint mismatch and is not, by itself, a fabrication blocker. The earlier 6P4C assumption in this review was incorrect and has been withdrawn. Remaining connector checks are limited to confirming the exact purchased 4P4C jack against the footprint drawing/physical dimensions and verifying harness contact numbering and pin-1 orientation; do not change these footprints to 6P4C.

### Pressure-input 24 V miswire limitation

D1…D32 clamp the MUX input nets to GND and +5V through BAT54S devices, with 1 kΩ series resistors R5…R36. This is suitable only for the documented low-voltage sensor-output envelope pending bench validation; it is **not a qualified 24 V miswire protector**. If 24 V is applied to a pressure signal while the clamp conducts near the 5 V rail, the 1 kΩ resistor can dissipate roughly 0.35 W (using about 5.3 V clamp level), exceeding a typical 1206 0.25 W rating, and the clamp can inject current into the +5V rail. Define whether 24 V miswire is a required fault case before release. If it is, redesign the series impedance/clamp/rail-energy path and recalculate settling and ADC gain; do not assume the existing 1 kΩ resistor makes this fault safe.

### PLC input resistor thermal margin

DR1…DR20 are 4.7 kΩ 1206 parts corresponding to the 250 mW UNI-ROYAL 1206W4F4701T5E family. Using the documented 30 V case, 2.6 V combined LED drop and −5% resistor tolerance gives approximately 6.14 mA and 0.168 W per resistor. Sixteen simultaneously active channels would dissipate approximately 2.69 W across the bank. The resistor is below its nominal 250 mW rating at room temperature, but derating, board ambient and aggregate heating have not been qualified. Measure with all inputs active; use a suitably rated package or redesign only after confirming the real operating envelope.

### Station-status output CTR

The current direct U4 PC817 path uses R52 = 1.5 kΩ and R49 = 330 Ω, resulting in approximately 2.08 mA LED current. The exact installed part is Sharp PC817X2NIP0F, rank B, with a datasheet minimum CTR of 130% at IF=5 mA and VCE=5 V. The 16 station optocouplers therefore have substantially more sink capability than a generic PC817 grade: at 24 V input, their LED current is approximately 4.55 mA, while the status-MUX pull-up requires about 3.33 mA. This is plausible but the datasheet minimum is specified at 5 mA, not 4.55 mA, so validate the selected channel LOW voltage under minimum PLC voltage and temperature. U4's 2.08 mA LED current is below the CTR test point; its GPIO27 load is about 0.33 mA with R50=10 kΩ. Verify U4's LOW voltage across temperature and ageing. A buffered HCT14/NPN alternative is documented but has not been added.

### Relay coil and contact budget

The selected BC JQC-3FB-S/005-1Z11 relay is listed as a 5 V coil with 70 Ω resistance and 360 mW nominal coil power. Nominal coil current is approximately 71.4 mA per relay; three energized simultaneously add about 214 mA and 1.08 W to the +5V rail. This load must be included in the deferred 5 V power budget; no regulator choice or power-stage value was changed. The part listing gives 10 A resistive contact ratings at 277 VAC / 28 VDC, but this is a relay-contact rating only—not a board-level output rating. The 3.5 mm output terminal blocks, copper routing (not yet present), clearances, enclosure and actual load type must independently support the intended current. Do not assume the board can switch 10 A until those items are designed and qualified. Source: https://www.lcsc.com/product-detail/C2856215.html.

### MUX address levels

The PC817 emitter-follower address stages must be measured at the actual CD74HC4067 S0–S3 pins. At 5.25 V supply, TI HC VIH(min) is 3.675 V; with 0.4 V design margin, the target is at least 4.075 V. The former 3.5 V criterion is insufficient at this rail. Verify actual module IC marking, rail maximum and all address patterns.

## PCB and release status

The current PCB contains 208 placed footprints but **zero copper tracks and zero vias**. It remains a placement-only board. Edge.Cuts, full routing, final ERC/DRC, creepage/clearance, connector/mechanical verification, power/thermal qualification and bench acceptance are still required. It is not ready for fabrication.

Latest ProtoFlow KiCad validation run **#89** (run ID 49721666918) now exports the schematic netlist successfully. The schematic-to-PCB pin/net parity gate passes (208 components and 208 footprints; 690 connected schematic pins), the 16-station pressure-channel map passes, the active-high PLC/opto/GPIO27 contract passes, the resistor BOM/footprint contract passes, and the ERC gate passes with only the two explicitly allowlisted intentional dangling labels D23 and GND12. The pressure-front-end gate was previously reported red due to an incorrect 6P4C assumption. Since the user has confirmed 4P4C as the intended interface, that connector-mismatch finding is invalid and must be removed from the release blockers. The corresponding CI gate/expectation should be updated to accept the approved 4P4C interface.

The same run reports 229 PCB DRC violations and 483 unconnected pads. The board has zero copper tracks and zero vias, so it remains a placement-only prototype and is not fabrication-ready. Firmware production compilation and the pressure-conversion unit test are passing on the latest successful firmware runs; safe startup initialization now configures DI1/DI2 with internal pull-ups, DI3 as input with its external pull-up, and forces all three relay outputs LOW before application tasks start.

## Explicitly unchanged

- Regulator selection and the direct 24 V converter-input stage.
- Regulator footprints and related BOM choices.
- Existing 24 V input power path.

These remain deferred until the user completes the regulator review.
