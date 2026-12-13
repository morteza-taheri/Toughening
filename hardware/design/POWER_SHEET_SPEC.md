# POWER Sheet Capture Specification

Status: **power architecture defined at block level; ratings, protection parts and exact module pinout remain TBD**.

## Purpose and scope

The POWER sheet distributes the motherboard 24 V input to the external 5 V and 3.3 V regulators and establishes the grounding/isolation strategy. It must not imply that the converter modules are isolated.

## Input and protection

- Motherboard input: nominal 24 V DC. User-identified upstream device is Siemens SITOP PSE202U redundancy module 6EP1961-3BA21. Its data sheet specifies 24–28.8 V input and output approximately Vin − 0.5 V, giving a preliminary calculated output/J1 planning envelope of approximately 23.5–28.3 V DC. This must be confirmed by measurement at J1; it is not a surge/transient specification.
- Selected ECA LM2596 CV/CC module listing (item 3011015038) advertises 5–35 V input, 1.25–30 V output and 3 A maximum. The calculated 23.5–28.3 V normal input envelope is inside the advertised range, but transient headroom and the actual module component ratings remain open.
- Provide a correctly polarized two-pin input connector and a main fuse in the positive lead.
- The current schematic's +24V_PROTECTED label is only the post-F1 node; reverse-polarity and transient protection are not yet implemented. Follow `24V_INPUT_PROTECTION_REQUIREMENTS.md` before selecting parts or calling this rail fully protected.
- Define the actual continuous input range and transient environment before choosing a TVS, series diode/MOSFET, capacitors or fuse ratings.
- Split the post-F1 24 V bus into independently fused branches for the 5 V and 3.3 V converter modules.
- Fuse values, voltage ratings, inrush behavior, wire gauge and thermal derating remain TBD pending a measured load budget.
- LM2596 modules are non-isolated. Confirm the purchased module's actual terminal order; do not infer it from generic module photos.

## Rails

Use a single named 5 V system rail, `+5V_SYS`, for both:
- the pressure sensor supply distributed to station connectors; and
- the three 16:1 mux modules.

The connector role may be documented as sensor supply (+5 V), but it is electrically the same `+5V_SYS` rail unless a later load/noise study justifies a separate regulator. Do not create separate net names `+5V_SENSOR` and `+5V_MUX` and leave them accidentally unconnected.

Generate `+3V3_LOGIC` using a separate external regulator with sufficient peak-current and thermal margin for ESP32 Wi-Fi operation and the optocoupler/address circuitry. Do not rely on the DevKit onboard regulator for system load.

The ESP32 DevKit 3V3 pin is powered from the external rail only after the exact board revision and USB-programming/back-feed procedure are verified. The schematic must include a clear warning/test point for this interface; do not connect two regulator outputs together.

## Ground and isolation domains

- `GND_LOGIC`: ESP32 ground, mux logic reference, 3.3 V regulator return, and non-isolated buck returns.
- `GND_SENSOR`: pressure-sensor return. Bond to `GND_LOGIC` at one explicit, documented star/reference point so the ADC has a defined reference. Do not hide this bond inside connector symbols.
- `PLC_RETURN_0V`: isolated PLC field-side return. It must remain separate from both `GND_LOGIC` and `GND_SENSOR` throughout the motherboard. Its only intended path is through the field-side PC817 LED loop.
- Do not use a net-tie between PLC field return and logic/sensor ground.
- Cable shield/chassis bonding is a separate EMC decision and must not be used as an undocumented signal return.

## Required test points

Provide accessible test points for:
- +24V_PROTECTED
- +5V_SYS
- +3V3_LOGIC
- GND_LOGIC
- GND_SENSOR (on the sensor side of the intentional reference bond)

## Power budget and validation gates

See `POWER_BUDGET_AND_REGULATOR_QUALIFICATION.md` for the mandatory worksheet and staged qualification sequence. See `24V_INPUT_PROTECTION_REQUIREMENTS.md` for the reverse-polarity, transient-suppression and fuse-coordination gates. The two LM2596 modules remain provisional until that evidence is completed. The 5 V branch must additionally follow `5V_RAIL_OVERVOLTAGE_PROTECTION.md`: LM2596 output → TPS25940L-Q1 latch-off eFuse source disconnect → protected `+5V_SYS`, with a precision active shunt across the protected rail to absorb downstream pressure-clamp injection. TPS25940L-Q1 is the selected latch-off device candidate (20-pin WQFN); its OVP/current-limit/dVdT settings and the active-shunt circuit remain unselected pending measured rail/load data, tolerance calculations and package/thermal review.

Before selecting fuses or approving regulators, calculate and then measure:
1. ESP32 Wi-Fi peak and average current.
2. 32 pressure sensor supply current at worst-case load.
3. Three mux module supply currents.
4. Four address optocoupler stages, sixteen PLC optocouplers and indicator LEDs.
5. Two DS18B20 probes and pull-up network.
6. Converter efficiency, thermal rise and ripple at 24 V input.
7. Startup sequencing, brownout behavior and back-feed paths when USB is connected.

Acceptance checks:
- 5 V and 3.3 V remain within each selected device's datasheet limits at startup and peak load.
- No regulator/module exceeds its thermal rating in the intended enclosure.
- ESP32 does not brown out during Wi-Fi transmit bursts or simultaneous sensor scan.
- USB programming does not back-feed or contend with the external 3.3 V regulator.
- PLC_RETURN_0V remains electrically isolated from GND_LOGIC and GND_SENSOR.

## Capture restrictions

Do not assign fuse values, regulator module footprints, connector footprints, or transient-protection part numbers without the corresponding datasheet and load/thermal calculation. This sheet is a design specification, not a fabrication approval.
