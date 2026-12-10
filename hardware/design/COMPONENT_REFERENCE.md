# Component Reference Notes

This file records manufacturer/vendor facts checked during the first hardware review. Vendor module descriptions are not a substitute for the IC manufacturer's datasheet or physical inspection of the stocked modules.

## CD74HC4067 module

The ECA product page identifies the module as CD74HC4067 / HP4067, gives a 2–6 V supply range, and states that signal voltage must not exceed VCC:
https://eshop.eca.ir/سایر-ماژول-های-کاربردی/17679-ماژول-مالتی-پلکسر-16-کاناله-با-تراشه-cd74hc4067.html

The page also identifies S0–S3 as the four address inputs and EN as active-low. The physical board's VCC, GND, SIG, S0–S3, EN and channel pin labels must be checked before wiring.

Texas Instruments' CD74HC4067/CD74HCT4067 datasheet distinguishes the two logic families:
https://www.ti.com/lit/ds/symlink/cd74hc4067.pdf

For HC devices, VIH is specified as 3.15 V minimum at VCC=4.5 V and 4.2 V minimum at VCC=6 V. A 3.3 V ESP32 GPIO must therefore not be assumed to drive an HC4067 powered at 5 V with guaranteed margin. HCT devices have TTL-compatible input thresholds (VIH 2.0 V minimum at VCC=4.5 V), but the stocked ECA module is advertised as HC, not HCT. The current design therefore retains the four PC817 address interface as the candidate level/polarity interface, subject to schematic validation.

The mux analog signal must remain within its supply rails. For pressure paths, the sensor output can reach 4.5 V, so a 5 V mux supply is the natural initial candidate. Its common output must be attenuated and protected before ESP32 ADC pins.

## PC817 SMD

The ECA listing identifies the stocked part as PC817C, phototransistor output, SMD SOIC-4:
https://eshop.eca.ir/تراشه-اپتوکوپلر-و-اپتوکانتر/1703-تراشه-اپتوکوپلر-pc817-پکیج-smd.html

The listing reports Vf about 1.2 V, VCEO 80 V, collector current 50 mA, and isolation voltage 5000 Vrms. Confirm the exact manufacturer and CTR grade/temperature data from the reel marking and its datasheet before final resistor and pull-up calculations.

## BAT54S

The supplied product page describes BAT54S as two Schottky diodes connected in series in SOT-23:
https://ickala.com/schottky-diode/28481-bat54s.html

This is not the same pin topology as BAT54C or BAT54A. The SOT-23 pinout and diode orientation must be taken from the exact manufacturer datasheet. Do not draw it as two independent clamps to opposite rails without confirming the topology.

## Design consequences

1. The four 10 kΩ address-line resistors are expected to be pull-ups on the mux-side PC817 collector nodes, not pull-downs, if the firmware's optically isolated/inverted address convention is retained. Confirm against the actual assembled circuit before finalizing the schematic.
2. The station-status PC817 outputs are open-collector. The selected status MUX common output needs a defined safe pull-up to the ESP32 logic rail (or an explicitly designed level-shifting interface); do not pull that node to 5 V.
3. The 4.7 kΩ 0805 PLC input resistors need a worst-case power calculation. At a 24 V input and 1.2 V PC817 LED drop, a single 4.7 kΩ resistor dissipates approximately 0.11 W. Check the actual resistor power rating and maximum PLC voltage/tolerance before approving this footprint.
4. A 5 V-powered HC4067 requires an address interface that meets HC VIH requirements. The PC817 output collector may be pulled up to the mux's 5 V domain only if that node is not directly connected to any ESP32 GPIO.
