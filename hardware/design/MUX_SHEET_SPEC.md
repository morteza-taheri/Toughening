# MUX Sheet Capture Specification

Status: **logical topology defined; exact module/IC and footprints not released**.

## Required mux devices

The firmware scan reads three independently selected 16-channel banks using the same four-bit station address:

| Ref group | Function | Inputs | Common output |
|---|---|---|---|
| U_MUX_UPPER | Upper pressure | PRESSURE_UPPER_ST01…ST16 | MUX_UPPER_OUT |
| U_MUX_LOWER | Lower pressure | PRESSURE_LOWER_ST01…ST16 | MUX_LOWER_OUT |
| U_MUX_STATUS | Station active state | MUX_S_CH01…CH16 | SIG-S |

**Total: three 16:1 mux devices.** There are two analog pressure muxes and one digital station-status mux. The “two muxes” shorthand refers only to pressure channels.

## Address control

- Shared address bits S0…S3 select station index 0…15 on all three muxes.
- Proposed ESP32 GPIO assignment: GPIO16=S0, GPIO17=S1, GPIO18=S2, GPIO19=S3, subject to verification against the actual DevKit and address optocoupler circuit.
- Existing firmware sets TM_MUX_OPTO_INVERTED=true. The schematic must preserve the matching active-low optocoupler LED drive and verify actual address polarity at the mux pins.
- Four address optocoupler stages are shared across the three muxes; they are not 12 separate stages.
- **Previously user-approved and frozen topology (do not redesign as an open choice):** each of the four PC817 address stages is an emitter follower. PC817 pin 4 (collector) connects to +5V_SYS; pin 3 (emitter) drives the corresponding MUX address input S0…S3; a 10 kΩ resistor pulls that emitter/address node down to GND_LOGIC. On the LED side, +3V3_LOGIC connects through 300 Ω to PC817 pin 1 (anode), and pin 2 (cathode) connects to its ESP32 GPIO. GPIO LOW turns the LED on and makes the MUX address output HIGH; GPIO HIGH turns it off and the 10 kΩ resistor makes the output LOW. Expected LED current is approximately 7 mA nominal, with a previously calculated minimum of about 5.3 mA. The design target is address HIGH ≥3.5 V. This is the agreed circuit topology and component values, not an invitation to substitute an open-collector or other interface. **Validation remains required:** measure LED current and HIGH/LOW levels on the actual parts, and confirm HIGH ≥3.5 V as well as exceeding the exact selected MUX IC's guaranteed VIH at maximum +5V_SYS, with margin. Confirm PC817 package pin numbering against its exact datasheet before footprint release.
- Provide an explicit common enable policy for all three muxes. Do not leave EN floating; default to disabled during reset and enable only after supplies/address pins are stable if the selected IC supports this safely.

## Analog signal path

- U_MUX_UPPER and U_MUX_LOWER are targeted for +5V_SYS operation, pending exact IC/module confirmation.
- Their inputs must stay within the selected mux's analog terminal range; the sensor nominal range is 0.5–4.5 V.
- The two common outputs feed GPIO34 and GPIO35 only through separately calculated ADC conditioning/protection networks.
- Never connect a 0–5 V mux output directly to an ESP32 ADC pin.
- Decide whether conditioning is per-channel or at each common output. A common-output divider reduces component count but its source impedance, ADC sample-and-hold settling, channel switching transients and clamp leakage must be verified. A per-channel divider changes sensor loading and requires 32 matched networks. The capture design must explicitly choose one topology and reflect its actual ratio in firmware.
- Add local decoupling at each mux IC/module supply pin and a controlled analog ground return. Exact capacitor values/placement follow the chosen IC datasheet and module layout.

## Station status path

- U_MUX_STATUS is the third 16:1 device; its channel inputs connect to the 16 PC817 collector outputs MUX_S_CH01…MUX_S_CH16.
- Each PC817 emitter connects to GND_LOGIC.
- One external 4.7 kΩ pull-up connects SIG-S to +3V3_LOGIC at the common output / GPIO27.
- **Logic-threshold clarification:** SIG-S is the MUX common analog terminal (Z), not a digital logic input of the 4067. Its 3.3 V pull-up is therefore evaluated against the analog switch terminal-voltage limits and ESP32 GPIO limits, not against the MUX VIH threshold. The VIH/VIL requirements apply to S0…S3 and E/EN. Keep the selected common-node voltage within 0…VCC and never allow it above the ESP32-safe input range. The 4.7 kΩ pull-up remains the single common pull-up; do not add 5 V pull-up.
- GPIO27 is digital INPUT; active station = LOW. Do not add a 5 V pull-up or per-channel pull-down.
- Keep PLC_RETURN_0V on the isolated PC817 input side; it must not cross the isolation barrier.

## Required net labels

MUX_ADDR_S0…MUX_ADDR_S3, MUX_UPPER_OUT, MUX_LOWER_OUT, SIG-S, MUX_S_CH01…MUX_S_CH16, +5V_SYS, +3V3_LOGIC, GND_LOGIC, GND_SENSOR.

## Release checks

1. Confirm exact mux IC marking and datasheet; confirm supply and analog input limits.
2. Confirm module pin mapping, including EN and common output.
3. Verify all 16 channel mappings on all three muxes.
4. Measure address HIGH/LOW at the actual IC pins under worst-case loading; compare HIGH against the exact selected part's VIH at maximum rail voltage, with margin.
5. Verify analog output conditioning ratio, ADC range and settling after channel changes.
6. Measure crosstalk, leakage, noise and scan repeatability.
7. No PCB footprint or fabrication release until exact module/IC and connector details are verified.
