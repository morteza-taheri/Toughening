# Electrical Architecture — Draft

## Block-level signal flow

    24 V DC IN
       |
       +-- Main fuse / input protection
       |
       +-- LM2596 #1 --> +5 V --> 16 station pressure-sensor supplies
       |                         +--> all three MUX VCC pins
       |
       +-- LM2596 #2 --> +3.3 V --> ESP32 logic / DS18B20 bus pull-up
                                   |
    ESP32 GPIO16..19 -- 4 × PC817 active-low LED inputs
                       -- emitter-follower outputs --> S0..S3 (5 V domain)
                                   |
    16 upper pressure outputs --> MUX-U --> analog conditioning --> ADC1 GPIO34
    16 lower pressure outputs --> MUX-L --> analog conditioning --> ADC1 GPIO35
    16 PLC PNP +24 V signals --> 16 × PC817 --> MUX-S --> GPIO27
                                   |
    2 × DS18B20 (shared OneWire bus) --------------------> GPIO25

## MUX allocation

| MUX | Channels | Common output | MCU destination |
|---|---|---|---|
| MUX-U | 16 upper pressure outputs | SIG-U | ESP32 ADC1 input GPIO34 (firmware proposal) |
| MUX-L | 16 lower pressure outputs | SIG-L | ESP32 ADC1 input GPIO35 (firmware proposal) |
| MUX-S | 16 optocoupler status outputs | SIG-S | ESP32 digital input GPIO27 (firmware proposal) |

All three multiplexers share four address bits S0–S3. The present firmware pin map proposes GPIO16–GPIO19. All three MUX modules are designed for +5 V VCC, subject to confirming exact module pin labels and board revision.

## 5 V MUX address interface — PC817 emitter follower

The selected ECA module is advertised as CD74HC4067 / HP4067, not HCT. Its address inputs must not be driven directly by ESP32 3.3 V GPIOs. The four allocated PC817 devices are used as 3.3-to-5 V level interfaces, with the phototransistor on the MUX side.

For each address channel, the intended topology is:

- PC817 LED anode: +3V3_LOGIC through the existing 300 Ω series resistor.
- PC817 LED cathode: ESP32 address GPIO (GPIO16, GPIO17, GPIO18 or GPIO19). MCU output is active-low: GPIO LOW turns the optocoupler LED on; GPIO HIGH turns it off.
- PC817 phototransistor collector: +5V_MUX.
- PC817 phototransistor emitter: corresponding MUX address net S0/S1/S2/S3.
- 10 kΩ resistor: from that emitter/address net to GND_LOGIC (pull-down).
- The collector-side +5 V node remains entirely on the MUX side; no 5 V node may connect to an ESP32 GPIO.

This is an emitter-follower arrangement, not the conventional open-collector pull-up arrangement. When the optocoupler LED is illuminated, the emitter is expected to rise to a logic HIGH; when it is off, the 10 kΩ resistor pulls the address input LOW. With the LED driven active-low, this matches the current firmware's TM_MUX_OPTO_INVERTED=true setting: the physical MUX address bit follows the requested channel bit.

### First-order design check

At nominal 3.3 V logic and PC817 LED forward voltage around 1.2 V:

    IF = (3.3 V - 1.2 V) / 300 Ω ≈ 7.0 mA

At a 3.0 V logic rail and LED Vf of 1.4 V:

    IF ≈ (3.0 V - 1.4 V) / 300 Ω ≈ 5.3 mA

The 10 kΩ emitter pull-down requires 0.35 mA at the minimum desired 3.5 V HIGH level, and 0.5 mA at 5 V. The ECA-listed PC817C grade is reported as CTR 200–400% at IF=5 mA and VCE=5 V. This suggests useful current margin, but CTR is specified in common-emitter test conditions; it does not by itself guarantee the emitter-follower HIGH voltage at the actual VCE, temperature, device lot, and pull-down load.

**Therefore 3.5 V at each MUX address input is a bench acceptance requirement, not an assumed datasheet guarantee.** Measure all four channels at worst-case 3.0 V logic supply and across all four address combinations. If any channel fails to reach 3.5 V with margin, do not connect it to the HC4067; revise the interface rather than lowering the HC input threshold assumption.

**Reference requirement:** the LM2596 modules are non-isolated buck converters. Their output 0 V references must be intentionally common: +5V_MUX return, GND_LOGIC and the ESP32 ground must share a defined 0 V reference for the emitter-follower address stages to work. GND_SENSOR must also have a deliberate single-point reference to the ESP32 ADC ground because the pressure outputs are single-ended. PLC_RETURN_0V remains isolated and must not be bonded to this common logic/sensor 0 V.

Verify PC817 SMD pin numbering against the exact package datasheet and PCB footprint.

## Pressure analog conditioning

The pressure sensors produce nominally 0.5–4.5 V. A 5 V MUX supply is the selected starting point, with each mux common output attenuated and protected before the ESP32 ADC input.

Firmware currently assumes a nominal 5.0 V full-scale MUX signal is scaled to a nominal 3.3 V ADC full scale and reconstructs voltage by multiplying ADC volts by 5/3.3. The two post-MUX resistor dividers need fixed, known values and a tolerance budget. The previously discussed 5.6 kΩ / 10 kΩ example is preliminary and is not a released value.

A potentiometer is not recommended as the production calibration element for this divider. Use fixed precision resistors; calibration belongs in the sensor calibration procedure, not by adjusting the ADC protection ratio.

For each analog path, schematic design must show:
1. sensor connector input and series/current-limiting impedance;
2. mux channel pin;
3. mux common output;
4. divider location and actual ratio;
5. ADC-side RC filter and acquisition settling;
6. clamp/protection topology and rail-current path;
7. test points before and after the divider.

The 32 BAT54S devices must not be assigned as if each package were two independent common-rail clamp diodes. Confirm package pinout and diode arrangement from the exact manufacturer datasheet before drawing the protection network.

## PLC optocoupler input

The user confirms the PLC output has already been tested in the installed configuration: station active presents approximately +24 V; station inactive is approximately 0 V. Treat the field signal as PNP sourcing / active-high. Do not redesign the proven PLC field-side behavior without a demonstrated need.

Each PLC output drives one PC817 LED through its allocated 4.7 kΩ input resistor and indicator LED arrangement, with the PC817 transistor side feeding one channel of MUX-S. The transistor output is intended to make the selected status signal LOW while the station is active, matching the firmware's digitalRead(GPIO27)==LOW behavior.

The exact indicator LED and resistor connection should reproduce the previously tested field circuit. Confirm the resistor package power rating and actual voltage across it from the tested configuration before releasing the schematic. Do not assume the 4.7 kΩ 0805 rating without checking its manufacturer specification.

The selected MUX-S common output is pulled up only to +3V3_LOGIC (the current firmware enables the ESP32 GPIO27 internal pull-up). Each PC817 status phototransistor is wired open-collector on its selected channel: collector to that MUX-S channel input, emitter to the isolated-side logic ground reference. When a station is active, the PC817 conducts and the selected SIG-S node is LOW; when inactive, the transistor is open and the common-output pull-up makes SIG-S HIGH. Because the 16:1 mux connects only the selected channel to SIG-S, a single pull-up at the common output is sufficient in principle; confirm leakage and settling on the actual module. Never pull SIG-S up to 5 V.

## Power and grounding domains

Use explicit net names:
- +24V_FIELD, PLC_RETURN_0V — PLC field side;
- +5V_SENSOR / +5V_MUX, GND_SENSOR — pressure sensor and mux supply;
- +3V3_LOGIC, GND_LOGIC — ESP32 and OneWire side.

The analog pressure output requires a defined reference path between sensor return and ADC ground. Document whether GND_SENSOR and GND_LOGIC are intentionally bonded at one point. PLC_RETURN_0V must remain isolated from GND_LOGIC through the PC817 field-input barriers. Avoid unintended joins through USB, shield, mounting hardware, or test equipment.

## PCB partitioning

- Put 24 V input protection and PLC-side LED/resistor circuits near their field connector boundary.
- Keep PLC optocoupler isolation slots/clearance and distinct copper domains where required by the final safety/EMC review.
- Keep high-current buck switching loops compact and away from ADC inputs.
- Keep pressure analog paths short, grouped by upper/lower bank, with continuous analog reference return.
- Place ADC divider/filter/protection close to ESP32 ADC pins.
- Place the four address optocouplers between the 3.3 V MCU domain and 5 V MUX address domain; maintain clear net labels and test points on both sides.
- Place OneWire pull-up near the MCU connector/bus source and provide labeled probe connectors.
- Provide test points for 24 V, 5 V, 3.3 V, GND, SIG-U, SIG-L, SIG-S, S0–S3 and all four optocoupler emitter outputs.
