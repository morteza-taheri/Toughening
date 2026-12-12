# Station-status MUX output interface — design note

Status: **proposed circuit for schematic capture; not approved for fabrication**.

## 1. Required signal behavior

The station-status chain is:

`PLC +24 V → station PC817 input → U_MUX_STATUS channel → U3 COM → logic buffer/driver → output PC817 LED → output PC817 transistor → ESP32 GPIO27`

Required polarity:

| Selected station | U3 COM | HCT14 output | NPN driver | Output PC817 LED | GPIO27 |
|---|---|---|---|---|---|
| Active | LOW | HIGH | ON | ON | LOW |
| Inactive | HIGH (pulled up) | LOW | OFF | OFF | HIGH |

GPIO27 remains a digital input. Use the external 4.7 kΩ pull-up on the ESP32 side; do not rely on the ESP32 internal pull-up.

## 2. Why a buffer is required

U_MUX_STATUS is a CD74HC4067 analog switch. Its COM pin is a signal node, not a specified LED-current output. Do not connect a PC817 LED directly to COM. The ±25 mA absolute-maximum output-current rating in the CD74HC4067 datasheet is not a permissible operating-current target.

The existing status MUX signal is pulled up to +3V3_LOGIC through one 4.7 kΩ resistor. Therefore its HIGH level is approximately the 3.3 V rail, not +5 V. This level is suitable for the proposed HCT input, but it is not suitable for turning a PNP high-side switch off when that PNP emitter is at +5 V. **The earlier PNP high-side proposal is withdrawn.**

## 3. Candidate interface topology

Use one gate of a 5 V SN74HCT14 Schmitt-trigger inverter followed by an NPN low-side LED driver:

1. U3 COM / STATION_STATUS_SIG → one SN74HCT14 input.
2. SN74HCT14 VCC → +5V_SYS; GND → GND_LOGIC. Add a local 100 nF ceramic bypass capacitor at the IC supply pins.
3. HCT14 output → 2.2 kΩ base resistor → NPN base.
4. NPN emitter → GND_LOGIC.
5. NPN collector → PC817 output optocoupler LED cathode.
6. +5V_SYS → 560 Ω LED series resistor → PC817 LED anode.
7. PC817 output transistor emitter → GND_LOGIC; collector → GPIO27.
8. GPIO27 → 4.7 kΩ pull-up → +3V3_LOGIC.
9. Add 100 kΩ from NPN base to emitter as a default-OFF bias. Tie all unused HCT14 inputs to a defined logic level; leave unused outputs unconnected.

The inverter restores the active-low polarity: U3 LOW produces HCT14 HIGH, which turns on the NPN and the PC817 LED. U3 HIGH produces HCT14 LOW, turning the LED off.

The SN74HCT14 is selected as a candidate because TI specifies a 4.5–5.5 V supply range and TTL-compatible Schmitt inputs. Its positive-going threshold maximum is 1.9 V at VCC=4.5 V and 2.1 V at VCC=5.5 V; its negative-going threshold maximum is 1.2 V and 1.4 V respectively. A 3.0 V minimum pull-up level and a verified low below 0.4 V provide useful input margin. Confirm exact operating limits and thresholds against the chosen manufacturer and grade before release.

## 4. Preliminary component values and checks

These are starting values for schematic capture and bench verification, not released BOM values.

| Ref / function | Candidate | Reason / check |
|---|---|---|
| U_STATUS_BUF | SN74HCT14, one gate | TTL-compatible input accepts the 3.3 V U3 COM HIGH; powered from 5 V |
| Q_STATUS_LED | MMBT3904 NPN | Low-side LED current switch |
| R_BASE | 2.2 kΩ | Approx. 0.85–1.3 mA base drive for HCT14 output HIGH; verify at rail/temperature corners |
| R_BE | 100 kΩ | Holds NPN OFF during power-up or a floating driver output |
| R_OPTO_LED | 560 Ω, 1% | Preliminary PC817 LED current target about 5.6–7.5 mA over the stated rail range and assumed LED/driver drops |
| U_STATUS_OPTO | PC817C only if grade is traceable | Sharp PC817C CTR bin is specified 200–400% at IF=5 mA, VCE=5 V; do not substitute ungraded PC817 |
| R_GPIO27_PU | 4.7 kΩ | ESP32-side pull-up to +3V3_LOGIC; asserted sink current about 0.6–0.7 mA |
| C_STATUS_BUF | 100 nF ceramic | Local HCT14 supply bypass |

### LED current estimate

Using the provisional assumptions +5V_SYS = 4.75–5.25 V, PC817 LED Vf = 1.0–1.4 V and NPN saturation drop = 0.1–0.2 V:

- Low-current corner: (4.75 − 1.4 − 0.2) / 560 ≈ 5.6 mA.
- High-current corner: (5.25 − 1.0 − 0.1) / 560 ≈ 7.4 mA.
- Resistor dissipation at 7.4 mA: I²R ≈ 31 mW. An 0805 resistor is a reasonable candidate, subject to its actual voltage/power/temperature derating.

The 1.0 V low Vf assumption is a conservative estimate for calculation, not a guaranteed minimum from every PC817 supplier. Verify the actual procured PC817 manufacturer's datasheet and measure the LED current. The CTR grade must be traceable.

### GPIO27 sink current

With 4.7 kΩ pull-up:

- At 3.0 V: approximately (3.0 − 0.2) / 4.7 kΩ = 0.60 mA.
- At 3.3 V: approximately (3.3 − 0.2) / 4.7 kΩ = 0.66 mA.

A PC817C with a guaranteed CTR minimum of 200% at IF=5 mA has substantial nominal current-transfer margin for this load at the specified test condition. Still verify the actual device grade, temperature, collector voltage, and GPIO LOW voltage. Do not rely on CTR values from an unmarked or mixed-grade part.

## 5. Important ground-domain limitation

This output PC817 provides the requested optical signal-transfer stage, but **it does not create a galvanic isolation barrier in the present architecture**: the MUX/HCT14/NPN LED side uses GND_LOGIC, and the ESP32-side transistor emitter also uses GND_LOGIC. The existing GND_SENSOR-to-GND_LOGIC bond further prevents claiming isolation between those domains.

If the requirement is optical signal transfer only, this topology meets that functional requirement. If true galvanic isolation between U3 and the ESP32 is required, the ESP32-side PC817 transistor must use a separate isolated supply/return and have no conductive connection to GND_LOGIC. That would require a separately designed isolated power domain and a revised grounding architecture.

## 6. Schematic corrections required

The current KiCad draft is **not yet compliant** with the user's confirmed requirement. It still documents/connects U_MUX_STATUS COM / STATION_STATUS_SIG directly to GPIO27 and shows the 4.7 kΩ pull-up at the MUX common output. Before the schematic can be considered updated:

- Insert the HCT14 + NPN + output-PC817 chain between U3 COM and GPIO27.
- Keep the 4.7 kΩ pull-up only on the ESP32-side GPIO27 net.
- Rename the U3-side net (for example `STATUS_MUX_COM`) and the ESP32-side net (for example `STATION_STATUS_GPIO`) so they cannot be accidentally shorted.
- Update the ESP32 sheet, MUX sheet, PLC input sheet, hierarchy interface matrix, netlist contract and BOM.
- Add explicit HCT14 unused-input handling, local bypass, NPN default-OFF bias, test points and power-rail loads.
- Verify the exported hierarchical netlist has no direct net continuity from U3 COM to GPIO27.

## 7. Bench acceptance

1. Test at +5V_SYS = 4.75 V and 5.25 V, and +3V3_LOGIC minimum/nominal/maximum.
2. Force U3 COM to a valid LOW and HIGH using a current-limited fixture before connecting the complete PLC input bank.
3. Confirm the polarity table in Section 1 for all 16 selected station channels.
4. Measure U3 COM voltage, HCT14 input/output, NPN base/collector, PC817 LED current and GPIO27 LOW/HIGH.
5. Verify no false active state during power-up, power-down, unplugged PLC, unpowered MUX, or floating connector conditions.
6. Verify GPIO27 never exceeds ESP32 input limits and never receives +5V.
7. Check status scan timing against PC817 rise/fall/storage behavior and firmware sampling.
8. Re-run KiCad ERC and the custom netlist assertions after actual circuit capture.

## References

- TI SN74HCT14 product page and datasheet: https://www.ti.com/product/SN74HCT14 and https://www.ti.com/lit/ds/symlink/sn74hct14.pdf
- TI CD74HC4067 datasheet: https://www.ti.com/lit/ds/symlink/cd74hc4067.pdf
- Sharp PC817 series datasheet reference: https://www.sharp-world.com/products/device/lineup/data/pdf/datasheet/pc817x_e.pdf
