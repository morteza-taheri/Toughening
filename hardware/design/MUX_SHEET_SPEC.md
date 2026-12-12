# MUX Sheet — Three CD74HC4067 Banks

Status: **hierarchical capture and channel-map validation complete; exact module marking, address-level margin, electrical limits, footprint and bench validation remain open**.

## Architecture

Three 16:1 CD74HC4067 multiplexers share one 4-bit station address so the upper-pressure, lower-pressure and PLC-status channels for the same station are selected together:

- U_MUX_UPPER: 16 upper pressure signals; COM = MUX_UPPER_OUT.
- U_MUX_LOWER: 16 lower pressure signals; COM = MUX_LOWER_OUT.
- U_MUX_STATUS: 16 isolated PLC optocoupler collector signals; COM = STATUS_MUX_COM.

All three devices are shown powered from +5V_SYS and GND_LOGIC. Their active-low `/E` inputs are tied to GND_LOGIC (permanently enabled). Address nets MUX_ADDR_S0…MUX_ADDR_S3 are shared across all devices. This simultaneous selection is intentional: one station index selects all three corresponding channels.

## Channel mapping

| MUX channel | Upper pressure | Lower pressure | PLC status |
|---:|---|---|---|
| 0 | PRESSURE_UPPER_ST01 | PRESSURE_LOWER_ST01 | MUX_S_CH01 |
| 1 | PRESSURE_UPPER_ST02 | PRESSURE_LOWER_ST02 | MUX_S_CH02 |
| 2 | PRESSURE_UPPER_ST03 | PRESSURE_LOWER_ST03 | MUX_S_CH03 |
| 3 | PRESSURE_UPPER_ST04 | PRESSURE_LOWER_ST04 | MUX_S_CH04 |
| 4 | PRESSURE_UPPER_ST05 | PRESSURE_LOWER_ST05 | MUX_S_CH05 |
| 5 | PRESSURE_UPPER_ST06 | PRESSURE_LOWER_ST06 | MUX_S_CH06 |
| 6 | PRESSURE_UPPER_ST07 | PRESSURE_LOWER_ST07 | MUX_S_CH07 |
| 7 | PRESSURE_UPPER_ST08 | PRESSURE_LOWER_ST08 | MUX_S_CH08 |
| 8 | PRESSURE_UPPER_ST09 | PRESSURE_LOWER_ST09 | MUX_S_CH09 |
| 9 | PRESSURE_UPPER_ST10 | PRESSURE_LOWER_ST10 | MUX_S_CH10 |
| 10 | PRESSURE_UPPER_ST11 | PRESSURE_LOWER_ST11 | MUX_S_CH11 |
| 11 | PRESSURE_UPPER_ST12 | PRESSURE_LOWER_ST12 | MUX_S_CH12 |
| 12 | PRESSURE_UPPER_ST13 | PRESSURE_LOWER_ST13 | MUX_S_CH13 |
| 13 | PRESSURE_UPPER_ST14 | PRESSURE_LOWER_ST14 | MUX_S_CH14 |
| 14 | PRESSURE_UPPER_ST15 | PRESSURE_LOWER_ST15 | MUX_S_CH15 |
| 15 | PRESSURE_UPPER_ST16 | PRESSURE_LOWER_ST16 | MUX_S_CH16 |

The channel order is the intended station order and must remain identical in firmware, the station map, the schematic and the test fixture.

## CD74HC4067 package pin assignment

The embedded symbol uses the TI CD74HC4067 pin numbering:

| Pin | Signal | Pin | Signal |
|---:|---|---:|---|
| 1 | COM | 13 | S3 |
| 2 | I7 | 14 | S2 |
| 3 | I6 | 15 | /E |
| 4 | I5 | 16 | I15 |
| 5 | I4 | 17 | I14 |
| 6 | I3 | 18 | I13 |
| 7 | I2 | 19 | I12 |
| 8 | I1 | 20 | I11 |
| 9 | I0 | 21 | I10 |
| 10 | S0 | 22 | I9 |
| 11 | S1 | 23 | I8 |
| 12 | GND | 24 | VCC |

Reference: Texas Instruments, CD74HC4067/CD74HCT4067 datasheet, pin configuration and functions. https://www.ti.com/lit/ds/symlink/cd74hc4067.pdf

## Analog and logic interfaces

- U_MUX_UPPER COM must connect to the upper divider/protection network on PRESSURE_INPUTS, then to ESP32 GPIO34.
- U_MUX_LOWER COM must connect to the lower divider/protection network on PRESSURE_INPUTS, then to ESP32 GPIO35.
- Never connect either 5 V MUX COM output directly to an ESP32 ADC pin.
- U_MUX_STATUS COM is a MUX-side signal only; it must not connect directly to ESP32 GPIO27.
- U3 COM net STATUS_MUX_COM is pulled up to +3V3_LOGIC by R_STATUS_MUX_PU = 4.7 kΩ and feeds the SN74HCT14 gate 1 input. The HCT14 output drives the MMBT3904LT1G low-side LED stage (R_BASE=2.2 kΩ, R_BE=100 kΩ), which sinks the PC817C #21 LED through R_STATUS_LED=560 Ω from +5V_SYS. The PC817 transistor collector drives STATION_STATUS_GPIO; its emitter returns to GND_LOGIC and a separate R_STATUS_GPIO_PU=4.7 kΩ pulls GPIO27 to +3V3_LOGIC.
- Required polarity: selected station active → U3 COM LOW → HCT14 output HIGH → NPN ON → output PC817 LED ON → GPIO27 LOW. Inactive → GPIO27 HIGH.
- The proposed values and exact topology are specified in `STATUS_OUTPUT_INTERFACE.md`; they remain subject to schematic capture, datasheet qualification and bench verification.
- The pressure divider candidate remains 12.0 kΩ upper / 10.0 kΩ lower, 1%, on each pressure COM output. It is not a fabrication release until sensor, rail, MUX, ADC and protection limits are measured.
- GND_SENSOR must be referenced to GND_LOGIC/ESP32 ADC ground at exactly one documented point. PLC_RETURN_0V remains galvanically isolated and must not connect to either ground.

## Address-drive acceptance gate

The four PC817 output stages are retained on POWER_MUX_ADDRESS. Do not assume a valid HIGH level from the optocoupler CTR alone.

**TI datasheet reference (Rev. D, Dec 2024):**
- CD74HC4067 (HC) has VIH(min) = 3.15 V at VCC = 4.5 V and 4.2 V at VCC = 6 V; VIL(max) = 1.35 V at 4.5 V. This is a CMOS-threshold part. At a nominal 5.0 V rail, the implied 0.7×VCC HIGH threshold is about 3.5 V.
- CD74HCT4067 is a different input-threshold variant: VIH(min) = 2.0 V and VIL(max) = 0.8 V at VCC = 4.5 V. Do not assume the module uses HCT unless the chip marking confirms it.
- For CD74HC4067, TI lists 70 Ω typical and 200 Ω maximum switch on-resistance at VCC = 4.5 V over −40 to +85 °C. Module clones and breakout-board layouts may differ.
- TI lists the HC device operating supply range as 2 V to 6 V; the HCT variant is 4.5 V to 5.5 V.

**Acceptance test:** identify the exact IC marking first. With all three devices connected and the 10 kΩ address pull-downs installed, test at both the minimum and maximum permitted MUX VCC and measure all 16 address patterns directly at S0–S3. Require at least 0.4 V margin beyond the exact part's guaranteed VIH/VIL at each rail extreme. For CD74HC4067, VIH(min)=0.7×VCC and VIL(max)=0.3×VCC: at VCC=4.5 V require HIGH ≥3.55 V and LOW ≤0.95 V; at VCC=5.25 V require HIGH ≥4.075 V and LOW ≤1.175 V. Recalculate these thresholds from the actual measured rail extremes and datasheet; 5.25 V is an example, not an assumed regulator limit. Verify rise/fall time and address settling over the operating temperature range. The 10 kΩ pull-down draws about 0.45 mA at 4.5 V and 0.525 mA at 5.25 V, which the PC817 output stage must source.

## Physical and electrical items still open

1. Confirm whether the installed parts are bare CD74HC4067 ICs or breakout modules. The schematic currently uses the IC-level symbol and intentionally leaves the footprint blank.
2. Confirm the exact manufacturer part, package, footprint, pin-1 orientation and whether all three devices are the same variant.
3. Verify MUX VCC operating range, analog input range, on-resistance, leakage, charge injection and powered-off behavior against the selected part datasheet.
4. Confirm that all 16 sensor outputs and all 16 optocoupler outputs remain within the allowed input range under normal, transient and unpowered conditions.
5. Verify that all three /E pins are intentionally LOW and all three address buses are correctly shared.
6. Confirm the upper/lower/status channel map using an exported root netlist and a station-by-station continuity fixture.
7. Add local decoupling at each physical MUX IC/module after the actual package/module layout is selected.
8. Verify analog settling, crosstalk and full 32-pressure-channel scan with Wi-Fi active.
9. Do not release PCB footprints, Gerbers or drill files until the physical implementation is confirmed.


## Status output interface — captured in hierarchy, bench gate open

The output stage is now captured on `STATUS_OUTPUT.kicad_sch` and included in the `Toughening-Controller` hierarchy. The root netlist validator checks the two separate status nets, all HCT14/NPN/PC817 connections and the two independent pull-ups. The interface remains a draft until the selected physical parts/footprints are verified, the ERC and PDF/SVG review are clean, and the full 16-channel bench test passes. See [STATUS_OUTPUT_INTERFACE.md](STATUS_OUTPUT_INTERFACE.md).
