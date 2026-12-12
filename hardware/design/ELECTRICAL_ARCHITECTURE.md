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
    16 PLC PNP +24 V signals --> 16 × PC817 --> MUX-S --> HCT14 --> NPN driver --> PC817 #21 --> GPIO27
                                   |
    2 × DS18B20 (shared OneWire bus) --------------------> GPIO25

## MUX allocation

| MUX | Channels | Common output | MCU destination |
|---|---|---|---|
| MUX-U | 16 upper pressure outputs | SIG-U | ESP32 ADC1 input GPIO34 (firmware proposal) |
| MUX-L | 16 lower pressure outputs | SIG-L | ESP32 ADC1 input GPIO35 (firmware proposal) |
| MUX-S | 16 optocoupler status outputs | STATUS_MUX_COM | HCT14/NPN/PC817 output stage, then ESP32 GPIO27 |

All three multiplexers share four address bits S0–S3. The present firmware pin map proposes GPIO16–GPIO19. All three MUX modules are designed for +5 V VCC, subject to confirming exact module pin labels and board revision.

## 5 V MUX address interface — PC817 emitter follower

The selected ECA module is advertised as CD74HC4067 / HP4067, not HCT. Its address inputs must not be driven directly by ESP32 3.3 V GPIOs. The four allocated PC817 devices are used as 3.3-to-5 V level interfaces, with the phototransistor on the MUX side.

For each address channel, the intended topology is:

- PC817 LED anode: +3V3_LOGIC through the existing 300 Ω series resistor.
- PC817 LED cathode: ESP32 address GPIO (GPIO16, GPIO17, GPIO18 or GPIO19). MCU output is active-low: GPIO LOW turns the optocoupler LED on; GPIO HIGH turns it off.
- PC817 phototransistor collector: +5V_SYS.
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

**Reference / grounding requirement:** the LM2596 modules are non-isolated buck converters. The +5V_SYS return and GND_LOGIC must share the defined logic 0 V reference used by the ESP32 and PC817 MUX address emitter-follower stages. The pressure sensors return on GND_SENSOR; because their outputs are single-ended, GND_SENSOR must connect to GND_LOGIC at exactly one intentional star/reference bond on the POWER sheet. Do not silently rename GND_SENSOR to GND_LOGIC or create additional bonds through connectors, shields, mounting hardware, USB, or test equipment. The MUX analog signal reference and return-current path must be checked against the actual selected MUX module schematic before PCB release. PLC_RETURN_0V remains galvanically isolated and must not be bonded to either logic or sensor ground.

Verify PC817 SMD pin numbering against the exact package datasheet and PCB footprint.

## Pressure analog conditioning

The pressure sensors produce nominally 0.5–4.5 V. The common +5V_SYS rail powers the pressure sensors and all three MUX devices, with each mux common output attenuated and protected before the ESP32 ADC input.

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

## PLC optocoupler input — confirmed active-low topology

The user has corrected and confirmed the intended output-side topology. Preserve the field-side arrangement and use a conventional open-collector PC817 output:

**PLC / isolated input side (per station):**
- PLC PNP output: approximately +24 V when the station is active and approximately 0 V when inactive.
- Series path: PLC +24 V → 4.7 kΩ resistor → red indicator LED → PC817 pin 1 (anode).
- PC817 pin 2 (cathode) → PLC 0 V / return.
- The indicator LED and PC817 input LED are in the same series current path, as drawn by the user.
- Keep PLC_RETURN_0V isolated from ESP32 / logic ground.

**PC817 output side (per station):**
- PC817 pin 4 (collector) → corresponding MUX-S channel signal.
- PC817 pin 3 (emitter) → GND_LOGIC.
- The 16 PC817 collector outputs feed the 16 MUX-S channels.
- The MUX-side common net `STATUS_MUX_COM` has one 4.7 kΩ pull-up to +3V3_LOGIC and feeds a 5 V SN74HCT14 input. The HCT14 output drives an NPN low-side driver, which sinks current through the LED of the 21st PC817.
- The output PC817 transistor side is a separate ESP32-side net `STATION_STATUS_GPIO`; its collector connects to GPIO27 and its emitter to GND_LOGIC. A separate 4.7 kΩ pull-up connects GPIO27 to +3V3_LOGIC. Configure GPIO27 as `INPUT`.
- Never connect `STATUS_MUX_COM` directly to GPIO27.

**Confirmed polarity:** PLC active (+24 V) illuminates the selected station PC817 input LED; its output transistor pulls the selected MUX-S channel LOW. U3 COM therefore goes LOW, the HCT14 output goes HIGH, the NPN turns on, and the 21st PC817 LED illuminates. Its transistor pulls GPIO27 LOW. Inactive station yields GPIO27 HIGH. Thus `LOW = station active`, matching firmware. Configure GPIO27 as `INPUT`; use the external ESP32-side pull-up, not the internal pull-up.

**Electrical checks still required:** calculate the actual series current from the measured LED forward voltages and PLC high voltage; verify the selected 1206 resistor's continuous power, working-voltage rating, and derating; the previous 0805 package is no longer specified for these 16 field resistors. The tested 4.7 kΩ series value is retained, but the field resistor package is upgraded to 1206. Specify a part rated at least 0.25 W with a working-voltage rating comfortably above the measured resistor drop; verify its derating curve and actual PLC voltage / LED forward voltages against the selected manufacturer datasheet. At an estimated 21 V resistor drop, dissipation is about 0.094 W. Confirm PC817 LED current and CTR at the actual series current. The MUX-S common node uses one external 4.7 kΩ 0805 pull-up to +3V3_LOGIC instead of relying on ESP32's internal pull-up. With the selected PC817 on, the pull-up current is approximately 0.70 mA; verify the optocoupler sink voltage and MUX signal settling on the assembled hardware. Do not add a 5 V pull-up to SIG-S.

## Power and grounding domains

Use explicit net names:
- +24V_FIELD, PLC_RETURN_0V — PLC field side;
- +5V_SYS, GND_SENSOR — common 5 V rail for pressure sensors and all three MUX modules;
- +3V3_LOGIC, GND_LOGIC — ESP32 and OneWire side.

The analog pressure output requires a defined reference path between sensor return and ADC ground. GND_SENSOR and GND_LOGIC are intentionally bonded at exactly one documented star/reference point on the POWER sheet; do not leave this as an unresolved choice. Show the net-tie/bond explicitly and add test points on both sides for continuity verification. The MUX analog ground/reference connection must be explicitly captured and reviewed so that the selected mux can measure the sensor signal without creating an unintended second bond. PLC_RETURN_0V must remain isolated from both GND_SENSOR and GND_LOGIC through the PC817 field-input barriers. Avoid unintended joins through USB, shield, mounting hardware, or test equipment.

## PCB partitioning

- Put 24 V input protection and PLC-side LED/resistor circuits near their field connector boundary.
- Keep PLC optocoupler isolation slots/clearance and distinct copper domains where required by the final safety/EMC review.
- Keep high-current buck switching loops compact and away from ADC inputs.
- Keep pressure analog paths short, grouped by upper/lower bank, with continuous analog reference return.
- Place ADC divider/filter/protection close to ESP32 ADC pins.
- Place the four address optocouplers between the 3.3 V MCU domain and 5 V MUX address domain; maintain clear net labels and test points on both sides.
- Place OneWire pull-up near the MCU connector/bus source and provide labeled probe connectors.
- Provide test points for 24 V, 5 V, 3.3 V, GND, SIG-U, SIG-L, SIG-S, S0–S3 and all four optocoupler emitter outputs.


## Status MUX output interface — mandatory correction

The prior direct `MUX-S → GPIO27` drawing is obsolete and must not be used for PCB fabrication. The required chain is `U3 COM / STATUS_MUX_COM → SN74HCT14 inverter → NPN LED driver → PC817 #21 LED → PC817 transistor → STATION_STATUS_GPIO / GPIO27`. The HCT14 + NPN stage is required because the CD74HC4067 COM is not an LED-current driver and its HIGH level is only the 3.3 V pull-up. The output optocoupler provides optical signal transfer; it is not a true galvanic barrier while both sides share GND_LOGIC. See `STATUS_OUTPUT_INTERFACE.md` for candidate values and tests.
