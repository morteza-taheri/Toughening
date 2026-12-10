# Electrical Architecture — Draft

## Block-level signal flow

    24 V DC IN
       |
       +-- Main fuse / input protection
       |
       +-- LM2596 #1 --> +5 V --> 16 station pressure-sensor supplies
       |                         +--> MUX analog supply, if confirmed
       |
       +-- LM2596 #2 --> +3.3 V --> ESP32 logic / DS18B20 bus pull-up
                                   |
    ESP32 address GPIOs -- isolated address interface -- S0..S3 (shared)
                                   |
    16 upper pressure outputs --> MUX-U --> analog conditioning --> ADC1
    16 lower pressure outputs --> MUX-L --> analog conditioning --> ADC1
    16 PLC PNP +24 V signals --> 16 × PC817 --> MUX-S --> GPIO status input
                                   |
    2 × DS18B20 (shared OneWire bus) --------------------> GPIO25 (proposed)

## MUX allocation

| MUX | Channels | Common output | MCU destination |
|---|---|---|---|
| MUX-U | 16 upper pressure outputs | SIG-U | ESP32 ADC1 input GPIO34 (firmware proposal) |
| MUX-L | 16 lower pressure outputs | SIG-L | ESP32 ADC1 input GPIO35 (firmware proposal) |
| MUX-S | 16 optocoupler status outputs | SIG-S | ESP32 digital input GPIO27 (firmware proposal) |

All three multiplexers share four address bits S0–S3. The present firmware pin map proposes GPIO16–GPIO19 for these lines. Firmware also currently assumes the address interface is optically isolated and inverted (TM_MUX_OPTO_INVERTED = true). These are existing software assumptions, **not yet a verified electrical schematic**.

## Key compatibility issue: 3.3 V MCU and 5 V mux
The exact stocked module is described as CD74HC4067. If its VCC is 5 V, a 3.3 V ESP32 output is not guaranteed to meet the HC input HIGH threshold in all conditions. Also, analog terminals must remain within the mux's permitted analog range and the mux output must never exceed the ESP32 ADC absolute maximum.

Do not connect 5 V-powered HC4067 address pins directly to ESP32 GPIOs. The selected ECA module is advertised as CD74HC4067 / HP4067, not HCT. The current firmware already assumes four PC817 address stages with inverted logic. The candidate circuit is therefore: ESP32 GPIO drives the PC817 LED; the PC817 phototransistor is on the mux side; a 10 kΩ resistor pulls each collector/address node up to the 5 V mux rail. With this arrangement the MCU GPIO is not electrically connected to the 5 V address node. The four 10 kΩ parts are therefore expected to be pull-ups, not pull-downs, if this firmware convention is retained. Verify the exact polarity and startup state in the schematic.

Do not pull any ESP32-connected node up to 5 V. The PC817 interface is a level/polarity interface; it does not create system-wide galvanic isolation if the mux and ESP32 grounds are already common through the analog signal path.

## Pressure analog conditioning
The firmware currently assumes a nominal 5.0 V full-scale mux signal is scaled to a nominal 3.3 V ADC full scale and reconstructs voltage by multiplying ADC volts by 5/3.3. The proposed two post-mux resistor dividers therefore need fixed, known values and a tolerance budget. The previously discussed 5.6 kΩ / 10 kΩ example is only a preliminary ratio and is not a released value.

A potentiometer is not recommended as the production calibration element for this divider. Use fixed precision resistors; calibration belongs in the sensor calibration procedure, not by adjusting the ADC protection ratio.

For each analog path, schematic design must show:
1. sensor connector input and series/current-limiting impedance;
2. mux channel pin;
3. mux common output;
4. divider location and actual ratio;
5. ADC-side RC filter and acquisition settling;
6. clamp/protection topology and rail-current path;
7. test points before and after the divider.

The 32 BAT54S devices must not be assigned as if each package were two independent common-rail clamp diodes. Confirm the package pinout and diode arrangement from the exact manufacturer datasheet before drawing the protection network.

## PLC optocoupler input
For a PNP output, a positive PLC output relative to PLC_RETURN_0V drives the PC817 LED through a current-limiting resistor. The PC817 transistor side is on the isolated logic domain. A transistor conducting on an active station can pull its mux input low, matching active-low firmware semantics.

The existing 4.7 kΩ 0805 resistor and red LED allocation must be checked for:
- maximum PLC output voltage and tolerance;
- LED forward voltage and current;
- resistor dissipation and package power rating;
- PC817 LED current and CTR at temperature/aging;
- indicator LED current and whether it is series or parallel;
- PC817 transistor saturation with the mux input/pull-up network.

A nominal 24 V calculation alone is insufficient to release the resistor wattage.

## Power and grounding domains
Use explicit net names and keep domains visually distinct:
- +24V_FIELD, PLC_RETURN_0V — PLC field side;
- +5V_SENSOR, GND_SENSOR — pressure sensor side;
- +3V3_LOGIC, GND_LOGIC — ESP32 and OneWire side.

Whether GND_SENSOR and GND_LOGIC are common is an intentional analog-reference decision to document. PLC_RETURN_0V must remain isolated from GND_LOGIC through PC817s. Avoid unintended joins through USB, shield, mounting hardware, or test equipment.

## PCB partitioning
- Put 24 V input protection and PLC-side LED/resistor circuits near their field connector boundary.
- Keep optocoupler isolation slots/clearance and distinct copper domains where required by the final safety/EMC review.
- Keep high-current buck switching loops compact and away from ADC inputs.
- Keep pressure analog paths short, grouped by upper/lower bank, with continuous analog reference return.
- Place ADC divider/filter/protection close to ESP32 ADC pins.
- Place OneWire pull-up near the MCU connector/bus source and provide labeled probe connectors.
- Provide test points for 24 V, 5 V, 3.3 V, GND, SIG-U, SIG-L, SIG-S, and address lines.
