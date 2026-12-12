# Component Reference Notes

This file records manufacturer/vendor facts checked during the first hardware review. Vendor module descriptions are not a substitute for the IC manufacturer's datasheet or physical inspection of the stocked modules.

## CD74HC4067 module

The ECA product page identifies the module as CD74HC4067 / HP4067, gives a 2–6 V supply range, and states that signal voltage must not exceed VCC:
https://eshop.eca.ir/سایر-ماژول-های-کاربردی/17679-ماژول-مالتی-پلکسر-16-کاناله-با-تراشه-cd74hc4067.html

The page identifies S0–S3 as four address inputs and EN as active-low. The design target is VCC=5 V for all three modules. Check the exact module pin labels and ensure EN is held in its enabled state.

Texas Instruments' CD74HC4067/CD74HCT4067 datasheet distinguishes the two logic families:
https://www.ti.com/lit/ds/symlink/cd74hc4067.pdf

For HC devices, VIH is specified as 3.15 V minimum at VCC=4.5 V and 4.2 V minimum at VCC=6 V. Do not assume a 3.3 V ESP32 GPIO directly drives a 5 V HC4067 with guaranteed margin. The stocked ECA module is advertised as HC, not HCT.

## PC817 SMD

The ECA listing identifies the stocked part as PC817C, phototransistor output, SMD SOIC-4:
https://eshop.eca.ir/تراشه-اپتوکوپلر-و-اپتوکانتر/1703-تراشه-اپتوکوپلر-pc817-پکیج-smd.html

The listing reports Vf around 1.2 V, VCEO 80 V, collector current 50 mA, and isolation voltage 5000 Vrms. Exact manufacturer/CTR grade and SMD pin numbering must be confirmed from the reel marking and corresponding datasheet.

A representative PC817C datasheet specifies CTR 200–400% at IF=5 mA and VCE=5 V, but that is a common-emitter test condition. It does not directly guarantee the HIGH voltage of the proposed emitter-follower connection at VCE around 1.5 V:
https://datasheet.lcsc.com/lcsc/PC817C_C115500.pdf

## Address optocoupler circuit

Four PC817s are used as emitter followers to shift the ESP32 3.3 V control domain to the 5 V HC4067 address domain:

- LED anode to +3V3_LOGIC through 300 Ω.
- LED cathode to ESP32 GPIO; LOW turns the LED on.
- Phototransistor collector to +5V_MUX.
- Phototransistor emitter to MUX S input.
- 10 kΩ from emitter/S input to GND_LOGIC.

Approximate LED current:
- At 3.3 V and Vf=1.2 V: (3.3−1.2)/300 ≈ 7.0 mA.
- At 3.0 V and Vf=1.4 V: (3.0−1.4)/300 ≈ 5.3 mA.

The 10 kΩ pull-down loads the emitter by 0.35 mA at 3.5 V. This is a preliminary margin check only. Verify at least 3.5 V at every S input under worst-case supply, temperature and all address patterns before attaching the HC4067. The 300 Ω resistor power is approximately 15 mW at 7 mA and should be checked against its actual footprint/rating.

Never connect the collector-side +5 V node to an ESP32 GPIO. Verify PC817 SMD pin numbering and package orientation before creating the symbol/footprint mapping.

## BAT54S

The supplied product page describes BAT54S as two Schottky diodes connected in series in SOT-23:
https://ickala.com/schottky-diode/28481-bat54s.html

This is not the same pin topology as BAT54C or BAT54A. The SOT-23 pinout and diode orientation must be taken from the exact manufacturer datasheet. Do not draw it as two independent clamps to opposite rails without confirming the topology.

## PLC input resistors and LEDs

The user confirms the real PLC output has already been tested: approximately +24 V when a station is active and approximately 0 V when inactive. Preserve the proven field-side circuit. Record the exact 4.7 kΩ resistor / indicator LED / PC817 LED arrangement from that tested circuit, and verify the 0805 resistor power rating against the actual measured voltage and current before schematic release.

## Status MUX output

The 16 PC817 station-status transistor outputs feed the third MUX. The selected common output must be referenced safely to the ESP32 3.3 V logic domain; do not pull SIG-S up to 5 V. Verify the station-active LOW truth table with firmware's digitalRead(GPIO27)==LOW behavior.

## MF563 5×20 mm fuse holder — provisional footprint

The ECA listing identifies item **2190001265**, model **MF563**, as an open (no-cover) 5×20 mm fuse holder and advertises 22 mm lead spacing and 10 A / 110–220 VAC:
https://eshop.eca.ir/جا-فیوزی-/21492-جافیوز-بدون-درب-5x20-مشکی-مدل-mf563.html

The supplied product drawing was interpreted as the following nominal mechanical dimensions:

- Lead centre-to-centre: 22.0 mm.
- Main body plan: 25.0 × 9.9 mm.
- Body height: 11.8 mm.
- Rectangular lead section: 1.25 × 0.4 mm.
- The 15.4 mm dimension is an overall vertical envelope from the body-top datum to the lead end; it is not the PCB body height.
- The Ø3 mm feature belongs to the holder body drawing and is not a PCB mounting hole.

A project-local footprint, `Toughening:FuseHolder_MF563_5x20`, is assigned to F1–F3. It uses 22 mm pad pitch, nominal 25 × 9.9 mm body outline and a **provisional** 1.5 × 0.6 mm plated slot. This slot is a CAD starting point only: inspect the actual delivered holder and obtain the PCB fabricator's plated-slot limits/tolerances before release. Check pad copper annulus, solder fillet access, body clearance and lead orientation against a 1:1 print or measured sample.

The advertised 10 A and AC voltage rating do **not** establish a DC interrupt rating for the 24 VDC system. Select fuse type/current rating and DC voltage/breaking capacity from the actual load, inrush, wiring and fault-current analysis; do not infer them from the holder listing. F1–F3 fuse values remain TBD. This footprint assignment is provisional and does not release the PCB for fabrication.
