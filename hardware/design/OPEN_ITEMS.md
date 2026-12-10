# Open Engineering Items and Verification Plan

Status: open until evidenced by schematic review, calculations, or bench measurements.

## A. Resolve before schematic freeze
1. **Exact MUX IC marking:** confirm whether the stocked modules contain CD74HC4067, another HC4067-compatible device, or HCT variant. Record the top marking and module schematic if available.
2. **MUX VCC and signal range:** decide whether the three muxes run at 5 V or 3.3 V. If 5 V, prove address logic compatibility and keep ADC output safely below ESP32 limits. If 3.3 V, ensure every pressure input is attenuated before entering the mux.
3. **Address-line interface:** document the four PC817 stages, pull-up/pull-down rail, output polarity, and startup default. The MCU GPIO must never be exposed to 5 V.
4. **Pressure divider:** select fixed precision resistor values and tolerances; measure actual ratio. Do not use the two 10 kΩ trimmers as the production divider without a compelling test requirement.
5. **BAT54S protection:** verify exact pinout/topology. Select a valid clamp arrangement or use the stocked devices in a topology supported by their datasheet. Do not assume BAT54S is BAT54C.
6. **PLC input resistor/LED:** calculate at maximum PLC voltage and worst-case LED forward voltage; verify 0805 resistor power rating and PC817 CTR margin. If the 4.7 kΩ 0805 exceeds its derated power rating, use a suitable series resistor arrangement or a higher-power footprint/value using available stock.
7. **Power budget:** measure or obtain maximum current for ESP32 Wi-Fi peak, 32 pressure sensors, three mux modules, optocouplers, LEDs and DS18B20 probes. Confirm LM2596 module thermal capacity at 24 V input.
8. **External 3.3 V injection:** define DevKit 3V3 pin connection and USB programming/service procedure to avoid regulator contention or back-feed.
9. **Ground topology:** define sensor analog return, ESP32 analog ground, PLC isolated return, cable shield/chassis and any intentional single-point bonds.
10. **6P6C pin numbering:** confirm jack drawing/orientation and harness view; publish pin-1 marking.
11. **Fuse ratings:** choose main and rail fuse ratings from load current, wire gauge, inrush and module limits; do not assign nominal values by guess.
12. **PCB creepage/clearance:** determine based on actual installation environment, pollution degree, overvoltage category and required isolation rating. PC817 presence alone does not establish a certified isolation barrier.

## B. Verify against firmware
Current firmware file firmware/src/sensor_acquisition.h proposes:
- address GPIOs: 16, 17, 18, 19;
- upper pressure ADC: GPIO34;
- lower pressure ADC: GPIO35;
- station status input: GPIO27;
- DS18B20 data: GPIO25;
- four address lines optically isolated and inverted;
- pressure voltage reconstruction based on nominal 5.0/3.3 ratio.

Before wiring, compare finalized schematic net labels against these constants. If the hardware pin map changes, update firmware in a separately reviewed change.

## C. Bench validation sequence (before machine installation)
1. Power the board from a current-limited bench supply; verify no short and correct polarity.
2. Test each LM2596 module independently without ESP32 attached; adjust and measure output, ripple, startup and thermal rise.
3. Verify 3.3 V and 5 V rail behavior under representative load.
4. Test all four MUX address states with a logic analyzer or meter; verify channel 0–15 mapping and polarity.
5. Apply known safe voltages to each pressure channel; confirm no MUX or ADC pin exceeds its permitted range.
6. Verify analog readings at 0.5, 2.5 and 4.5 V per channel and across all 32 paths; check settling after channel switching.
7. Test each PLC input at 0 V and nominal 24 V, then at the specified maximum PLC output; verify active-low state and isolation.
8. Verify DS18B20 ROM mapping, CRC handling, disconnection behavior and shared-bus operation.
9. Run full 16-station scan with Wi-Fi active; confirm no ADC2 dependency and no missed channels.
10. Record measured divider ratios, ADC error, channel-to-channel crosstalk, noise and temperature.

## D. Release gate
Do not label the KiCad project fabrication-ready until:
- all items in section A are closed or explicitly accepted with evidence;
- schematic ERC has no unexplained errors;
- PCB DRC has no unexplained errors;
- connector pinout and polarity are reviewed;
- BOM footprints and package pinouts match stocked parts;
- generated Gerbers/drill files are inspected;
- a prototype has passed the bench validation sequence.
