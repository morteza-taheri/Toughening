# ESP32 DevKit External 3.3 V Feed — Hardware Interface Audit

Status: **design hold; external 3.3 V injection is not approved for PCB release.**
Scope: U2 LM2596 module, +3V3_LOGIC distribution, ESP32 DevKit V1 3V3 header, USB/VIN/5V power paths, and power sequencing.

## 1. Present design intent

The current power sheet documents:
- U1 LM2596 module: +24V input to +5V_SYS.
- U2 LM2596 module: +24V input to +3V3_LOGIC.
- ESP32 DevKit V1 is intended to receive external +3V3_LOGIC at its 3V3 header pin.
- The two buck modules are non-isolated; their grounds are part of GND_LOGIC.
- +3V3_LOGIC also powers the four address-optocoupler LED input circuits, DS18B20 pull-ups/logic and other 3.3 V loads.

The schematic labels the module generically as “LM2596 #2 / 3V3”; it does not identify the actual module PCB, connector polarity, regulator variant, trim range, output protection, or the DevKit board revision.

## 2. Main unresolved hazard: two sources can drive the 3V3 rail

The DevKit USB connector can supply its onboard 5 V path, which may feed an onboard 3.3 V regulator. Applying an external regulated 3.3 V directly to the 3V3 header can create an unintended interaction with:
- the onboard 3.3 V regulator output,
- the USB 5 V supply and any onboard diode/MOSFET or jumper path,
- external USB-UART circuitry,
- attached programmer/debugger equipment,
- the ESP32's own power and GPIO protection structures.

The exact path differs among DevKit manufacturers and board revisions. “DevKit V1” is not a sufficiently precise electrical specification. Do not assume that the 3V3 header is isolated from USB or that the onboard regulator safely accepts reverse current.

Potential failure modes include regulator reverse-current stress, back-feeding USB 5 V or the host port, one supply forcing current into another, uncontrolled startup sequencing, and partial powering through GPIO/USB-UART pins.

## 3. Required identification before selecting a solution

Record the actual board before designing its footprint or power interface:
1. Photograph both sides, including PCB revision, USB-UART IC marking, regulator marking and all power-selection components.
2. Record the exact ESP32 module/SoC marking.
3. With the board unpowered, map continuity/resistance between USB VBUS, 5V/VIN header, regulator input/output, 3V3 header and ground.
4. With a current-limited bench supply, characterize the onboard 3.3 V rail under USB-only and 5V-header-only power.
5. Determine whether the 3V3 header can source current into the onboard regulator output when external 3.3 V is applied.
6. Verify USB enumeration and UART operation with the proposed external-power arrangement, while measuring VBUS and 3V3 current.
7. Repeat all tests with USB absent, USB connected, external 3V3 absent/present, and board reset/brownout states.

Do not use resistance/continuity readings alone to infer safe reverse-current behavior; confirm with the actual board and current-limited measurements.

## 4. Candidate hardware approaches

### A. Use the DevKit's onboard regulator
Power the board through its specified 5 V/VIN input and remove the external 3.3 V feed. This avoids driving the 3V3 regulator output externally, but only qualifies if the onboard regulator has sufficient current/thermal margin for ESP32 Wi-Fi peaks and all board loads. The actual regulator and copper/thermal design must be identified and tested.

### B. External 3.3 V with a hard source-selection jumper
Provide a clearly labelled, mutually exclusive selection between onboard-regulator 3V3 and external +3V3_LOGIC. The jumper must not permit both sources to be connected simultaneously. The USB/5V path still needs analysis; a 3V3 source selector alone does not automatically prevent USB VBUS back-feed.

### C. External 3.3 V with a reverse-blocking power mux/load switch
Use a component explicitly specified for the required source arrangement, reverse-current blocking, inrush, output current and startup sequence. Verify that it protects both directions relevant to the actual DevKit power tree. Do not select a part or set resistor values until the board's 5V/3V3 topology and peak load are measured.

### D. Replace the DevKit with a defined ESP32 module/carrier design
A custom carrier can provide a controlled 3.3 V regulator, USB-UART power arrangement, power mux and test points. This is the most deterministic route if the DevKit's onboard power topology cannot be qualified, but it changes the mechanical and assembly scope.

## 5. Rail requirements and measurement plan

- Determine the ESP32 module's exact 3.3 V operating limits from its datasheet and the exact carrier's allowed input range.
- Establish +3V3_LOGIC minimum/maximum including regulator tolerance, ripple, cable/PCB drop, load transients and temperature.
- Measure ESP32 Wi-Fi transmit peaks with the actual antenna/module and firmware operating.
- Add all external loads: four PC817 address LEDs, DS18B20 pull-up/bus, status interface, indicators, and any future sensor/control circuitry.
- Measure at the U2 output and at the ESP32 3V3 pin simultaneously. Capture startup, reset, Wi-Fi bursts, brownout and shutdown with an oscilloscope.
- Verify regulator current limit, thermal rise, output capacitor stability and transient response for the actual LM2596 module, not only the LM2596 IC datasheet.
- Confirm the external 3.3 V source cannot energize USB VBUS or the onboard regulator output when the relevant source is absent.
- Add a dedicated test point for +3V3_LOGIC and GND_LOGIC near the ESP32 supply pins.

The 5 V and 3.3 V buck modules share a common input source and ground. They are not isolated supplies. Their outputs must not be described as galvanically isolated from one another.

## 6. PCB capture and release rules

Before PCB layout:
- Replace generic LM2596 blocks with exact module/connector representations or a documented through-hole module footprint and pin-1/polarity drawing.
- Provide a clear power-source selection or approved reverse-blocking circuit.
- Mark USB/debug power restrictions on the board and assembly/test documentation.
- Provide fuse/protection coordination for the 24 V input and each downstream rail.
- Provide test points for +24V_TO_BUCK, +5V_SYS, +3V3_LOGIC, GND_LOGIC, ESP32 3V3 and USB VBUS where accessible.
- Ensure the external 3.3 V rail cannot be connected to the DevKit until the source-selection method is physically configured.
- Verify connector current rating, copper width, return path, decoupling placement and thermal performance against measured peak load.

## 7. Decision

**Do not connect external +3V3_LOGIC directly to the DevKit 3V3 pin in the released schematic/BOM yet.** First identify and measure the exact DevKit revision and USB power path. Then select either onboard 5 V powering, mutually exclusive source selection, reverse-blocking power mux, or a custom carrier implementation.

No regulator values, fuse values, PCB footprints or firmware power assumptions are changed by this audit.
