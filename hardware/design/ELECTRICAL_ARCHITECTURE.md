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

## PLC optocoupler input — user-confirmed topology, polarity conflict open

The user supplied the exact field/input topology used in the tested installation. Preserve this topology rather than substituting a different transistor arrangement:

**PLC / isolated input side (per station):**
- PLC PNP output: approximately +24 V when the station is active and approximately 0 V when inactive.
- Series path: PLC +24 V → 4.7 kΩ resistor → red indicator LED → PC817 pin 1 (anode).
- PC817 pin 2 (cathode) → PLC 0 V / return.
- The indicator LED and PC817 input LED are in the same series current path, as drawn by the user.
- Keep PLC_RETURN_0V isolated from ESP32 / logic ground.

**PC817 output side (per station), exactly as drawn:**
- PC817 pin 4 (collector) → +3V3_LOGIC.
- PC817 pin 3 (emitter) → station-status signal node.
- 10 kΩ pull-down from that signal node to GND_LOGIC.
- The station-status signal node is routed to its corresponding MUX-S channel.

**Electrical polarity consequence:** with this emitter-follower output, an active PLC signal turns on the PC817 and drives the emitter/signal node HIGH; an inactive PLC signal leaves the transistor off and the 10 kΩ resistor pulls the node LOW. Therefore the physical status signal is **active-HIGH**. This is not compatible with the currently documented firmware behavior `digitalRead(GPIO27) == LOW` meaning station active, unless the status polarity is inverted elsewhere in the MUX/firmware path. Do not silently relabel this as active-low and do not change the user's proven field-side wiring.

Before freezing the status sheet, trace the full MUX-S path and decide/document the required polarity handling. If the MUX is a transparent 16:1 channel selector, its common output preserves the selected channel's HIGH/LOW state; in that case firmware must interpret HIGH as active (or an explicit inverter must be added). Confirm whether GPIO27's internal pull-up should remain enabled; the per-channel 10 kΩ pull-downs already define the inactive state. Do not add a 5 V pull-up to SIG-S.

**Electrical checks still required:** calculate the actual series current from the measured LED forward voltages and PLC high voltage; verify the 4.7 kΩ resistor's continuous power and voltage rating, especially for the stocked 0805 part. The nominal resistor dissipation is approximately 0.10 W for a 21 V drop, so a low-rated 0805 may have inadequate margin. Confirm PC817 LED current, CTR at the actual current, MUX input leakage, and signal settling. Verify PC817 SMD pin numbering against the exact purchased package.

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
