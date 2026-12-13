# Physical Connector Pinout and Footprint Qualification Audit

Date: 2026-12-12  
Status: **logical mapping only; no connector footprint or physical pin assignment is released.**  
Scope: 20 × RJ11 6P4C, 2 × RJ45 8P8C and the PLC-return KF300-2Pin terminal.

## 1. Key distinction: positions, contacts and schematic identifiers

The current KiCad connector symbols intentionally use abstract identifiers A–D (RJ11) and A–H (RJ45), not physical contact numbers. This is correct until the exact delivered connector drawing and viewing convention are confirmed.

- **6P4C** means six physical positions with four installed contacts. In the standard modular arrangement, the four contacts occupy the four center positions (physical positions 2, 3, 4 and 5); positions 1 and 6 have no contacts. It does not mean a four-position connector.
- The center-contact arrangement does not, by itself, define which logical signal lands on which physical contact. The view (mating face versus solder side), latch orientation and cable wiring (straight-through versus reverse/rollover) determine the apparent order.
- **8P8C** has eight physical contacts. Standard contact numbering still needs to be translated through the exact jack's mating-face and PCB-tail drawing before assigning the A–H logical nets.
- Terminal pin numbers and footprint coordinates must come from the exact KF300 variant and its drawing, not just the family name.

## 2. RJ11 6P4C station pressure jacks (16 units)

Logical allocation per station remains:
- PRESSURE_UPPER_STxx
- PRESSURE_LOWER_STxx
- +5V_SYS
- GND_SENSOR

The 6P4C cable has four center contacts, but the exact Jahan Electronics right-angle PCB jack listing does not provide a verified mechanical drawing or pin-numbered solder-tail view in the evidence currently available. An unrelated generic 6P4C product listing is not sufficient to establish that it is the same jack.

**Do not map A–D to physical contacts 2–5 in the schematic yet.** First obtain the exact jack and mating cable, then:
1. Photograph the mating face with latch orientation visible and the PCB solder side.
2. Identify the four installed contacts and their solder tails with a continuity meter.
3. Record the manufacturer/contact numbering if marked; otherwise define a project convention with an explicit mating-face view.
4. Test the actual four-conductor cable end-to-end. Confirm straight-through or reverse wiring and document conductor colors only after measurement.
5. Confirm the cable pinout at both ends and verify that +5V_SYS cannot be swapped with either analog output or GND_SENSOR.
6. Measure contact resistance and temperature rise at the worst station current (two sensors, preliminary maximum 30 mA per station) using the actual cable and jack. This current is a preliminary load estimate, not a connector rating.
7. Check cable length, conductor gauge, ground offset, analog noise pickup and strain retention.

The two pressure outputs are analog signals and share +5V_SYS/GND_SENSOR. Keep the sensor return separate from GND_LOGIC except for the single intentional bond already defined in the power architecture.

## 3. RJ11 6P4C temperature and I²C jacks (4 units)

The logical assignments remain:
- Temperature: +3V3_LOGIC, GND_LOGIC, DS18B20_DATA, NC.
- I²C: +3V3_LOGIC, GND_LOGIC, I2C_SDA, I2C_SCL.

Apply the same exact-part and cable continuity process as the station jacks. Verify the unused two outer positions are physically uncontacted for the selected 6P4C jack, and confirm no cable adapter shifts the conductor order. Mark the ports as low-voltage project interfaces; never connect telephone service or an unknown modular cable.

For DS18B20, verify probe wiring by continuity and sensor datasheet; do not rely on wire colors. Keep OneWire pull-up at +3V3_LOGIC. For I²C, verify 3.3 V-only use, combined pull-up resistance and bus capacitance before attaching external devices.

## 4. RJ45 8P8C PLC input jacks (2 units)

The two ports carry only eight PLC active signals each. The separate PLC_RETURN_0V terminal remains the field return. Keep the prominent **PLC 24 V — NOT ETHERNET** warning on the PCB and in the wiring documentation.

The seller listing for the selected plastic RJ45 class advertises 8P8C, 2.54 mm pin pitch and electrical ratings, but it does not provide a complete verified solder-tail/hole-pattern drawing in the project evidence. A generic RJ45 footprint is not interchangeable across entry orientation, shield/no-shield, peg geometry and tail pattern.

Before footprint assignment:
1. Obtain the exact delivered part and identify its manufacturer/part marking.
2. Measure all eight signal-tail centers, tail diameter, row spacing, locating pegs and body outline.
3. Record the mating-face numbering and map each contact to the corresponding PCB tail by continuity.
4. Check the connector's actual voltage/current rating, insulation spacing and cable compatibility for the PLC environment.
5. Verify the board's silkscreen warning remains visible with the mating plug installed.
6. Verify that PLC_RETURN_0V remains isolated from GND_LOGIC and GND_SENSOR; do not use shield or mounting hardware as an undocumented return.

The vendor's headline contact rating is not proof of installation-level surge, creepage or isolation compliance.

## 5. KF300-2Pin PLC-return terminal

A dimensional conflict exists in the available seller evidence: the project listing advertises 5.0 mm pitch but also contains a seller response reporting 4.4 mm center-to-center spacing. Other manufacturer-family references describe a 5.00 mm KF300 series, but that does not prove the delivered ECA part is the same exact variant or revision.

**Do not create/select a 5.00 mm footprint solely from the family name.** Inspect the actual delivered terminal:
- measure center-to-center pin pitch with calipers;
- measure pin diameter, row position, body dimensions and PCB insertion depth;
- verify pin A/B continuity and the intended PLC_RETURN_0V assignment;
- record the exact manufacturer and part number;
- verify wire range, tightening torque, insulation and real current rating.

The terminal is currently logically assigned as A=PLC_RETURN_0V and B=NC/reserved. The number of physical terminal blocks remains a field-wiring decision; do not duplicate or parallel terminals without a defined wiring plan.

## 6. Footprint and PCB acceptance

For every connector footprint, require:
- dimensioned manufacturer drawing for the exact variant, or measured sample with recorded inspection evidence;
- mating-face and PCB-side views with consistent numbering;
- pad coordinates, drill diameter, annular ring and courtyard checked against the sample;
- mechanical keepout for plug insertion, latch release, cable bend radius and screw access;
- board-edge position and mounting/retention loads reviewed;
- electrical ratings and conductor size verified against actual load and environment;
- 1:1 paper plot or printed footprint overlay checked against the physical component before PCB fabrication.

Do not assign generic footprints from a library based only on the family name.

## 7. Release status

- [x] Logical connector count and signal allocation captured in the hierarchical schematic.
- [x] CI verifies logical net connectivity and root schematic ERC.
- [ ] Exact manufacturer/part numbers and revisions confirmed for all connector types.
- [ ] Physical contact-to-tail maps verified by continuity.
- [ ] Cable wiring orientation and conductor order verified at both ends.
- [ ] RJ11/RJ45/KF300 mechanical dimensions measured or obtained from exact drawings.
- [ ] Footprints and 1:1 fit checks completed.
- [ ] Current/temperature and insulation suitability validated.
- [ ] PCB silkscreen warnings and service access checked.

**Hold:** no physical connector footprint or pin mapping is approved by this audit. No schematic contact numbering has been changed.


### Additional manufacturer-family evidence found 2026-12-12

A KEFA manufacturer datasheet was located for the **KF300-5.0 / KF300R-5.0** family. It explicitly lists 5.0 mm pitch, two- and three-pole versions, M3 screws for the KF300 version, and 300 V / 16 A headline ratings. This supports the existence of a genuine 5.0 mm KF300 family variant; it does **not** prove that the delivered ECA item 2171012002 is that exact KEFA manufacturer variant. The ECA listing's seller Q&A still reports 4.4 mm for the item being sold, so the discrepancy is unresolved until the delivered part's marking and pin pitch are checked.

- Manufacturer-family datasheet: https://file.elecfans.com/web1/M00/9E/E3/pIYBAF06w7yANDZLAJgdi2ostwY790.pdf
- Independent catalog record for KEFA KF300-5.0-2P, manufacturer MPN C474885: https://www.lcsc.com/product-detail/New-Quadratic-Unclassified-Data_Cixi-Kefa-Elec-KF300-5-0-2P_C474885.html

**Disposition unchanged:** do not release a KF300 footprint for the ECA item until the physical sample confirms the exact manufacturer/variant and 5.0 mm versus 4.4 mm pitch. If the delivered part is positively identified as KEFA KF300-5.0-2P, use its matching manufacturer drawing and verify pin diameter, body outline, row offset and hole diameter before finalizing the footprint; do not substitute another family member based on pitch alone.
