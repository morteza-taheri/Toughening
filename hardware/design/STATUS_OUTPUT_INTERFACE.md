> **Implementation-status note — 2026-12-15**
>
> This document describes a buffered HCT14/NPN/PC817 alternative. That circuit is **not present** in the current ProtoFlow board at `hardware/kicad/Toughening`.
> The current ProtoFlow schematic instead uses the direct U4 PC817 path: MUX3 COM is pulled up by R52 (1.5 kΩ to +5V), then drives U4's input LED through R49 (330 Ω); U4's transistor output is pulled up by R50 (10 kΩ to 3V3) and feeds GPIO27.
>
> Consequently, the current hardware logic is **active-high at GPIO27**: an active selected PLC input pulls MUX3 COM low, turns U4 off, and lets R50 pull GPIO27 high. Firmware on the ProtoFlow review branch is kept consistent with this polarity.
>
> The direct path remains a validation item: U4 LED current is approximately 2 mA, below the 5 mA CTR test condition commonly used for optocoupler minimum-CTR specifications. Verify GPIO27 low-level margin on the actual assembled board across all 16 channels and operating temperature. If margin is inadequate, implement the buffered HCT14/NPN topology below before fabrication. Do not treat the buffered alternative as already implemented.
>
> ---
>
# Station-status MUX output interface — design note

Status: **captured in the hierarchical KiCad draft and covered by root-netlist assertions; not approved for fabrication**.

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

The captured MUX-side net STATUS_MUX_COM is pulled up to +3V3_LOGIC through R_STATUS_MUX_PU = 4.7 kΩ. The ESP32-side STATION_STATUS_GPIO has its own separate R_STATUS_GPIO_PU = 4.7 kΩ. Therefore its HIGH level is approximately the 3.3 V rail, not +5 V. This level is suitable for the proposed HCT input, but it is not suitable for turning a PNP high-side switch off when that PNP emitter is at +5 V. **The earlier PNP high-side proposal is withdrawn.**

## 3. Candidate interface topology

Use one gate of a 5 V SN74HCT14D Schmitt-trigger inverter followed by an NPN low-side LED driver:

1. U3 COM / STATUS_MUX_COM → SN74HCT14D gate 1 input (pin 1).
2. SN74HCT14D VCC → +5V_SYS; GND → GND_LOGIC. Add a local 100 nF ceramic bypass capacitor at the IC supply pins.
3. HCT14 gate 1 output (pin 2) → R_STATUS_BASE 2.2 kΩ → MMBT3904LT1G base (pin 1).
4. MMBT3904LT1G emitter (pin 2) → GND_LOGIC; R_STATUS_BE 100 kΩ from base to emitter.
5. MMBT3904LT1G collector (pin 3) → PC817C #21 LED cathode.
6. +5V_SYS → R_STATUS_LED 560 Ω → PC817C #21 LED anode.
7. PC817 output transistor emitter → GND_LOGIC; collector → GPIO27.
8. STATION_STATUS_GPIO / GPIO27 → R_STATUS_GPIO_PU 4.7 kΩ pull-up → +3V3_LOGIC. R_STATUS_MUX_PU is a separate 4.7 kΩ component on STATUS_MUX_COM.
9. The 100 kΩ base-emitter resistor holds the NPN OFF by default. All unused SN74HCT14D inputs (pins 3, 5, 9, 11, 13) are tied to GND_LOGIC; unused outputs (pins 4, 6, 8, 10, 12) are left unconnected.

The inverter restores the active-low polarity: U3 LOW produces HCT14 HIGH, which turns on the NPN and the PC817 LED. U3 HIGH produces HCT14 LOW, turning the LED off. With R_STATUS_BASE = 2.2 kΩ, a first-order base-current estimate is roughly 1.3–2.0 mA across plausible logic/output and VBE values; at a 7.4 mA LED current this gives a forced beta around 3.7–5.7. This is ample NPN saturation drive in principle, but confirm the HCT14 output voltage and collector-emitter saturation voltage on the bench.

The SN74HCT14D is selected as a candidate because TI specifies a 4.5–5.5 V supply range and TTL-compatible Schmitt inputs. Its positive-going threshold maximum is 1.9 V at VCC=4.5 V and 2.1 V at VCC=5.5 V; its negative-going threshold maximum is 1.2 V and 1.4 V respectively. A 3.0 V minimum pull-up level and a verified low below 0.4 V provide useful input margin. Confirm exact operating limits and thresholds against the chosen manufacturer and grade before release.

## 4. Preliminary component values and checks

These are starting values for schematic capture and bench verification, not released BOM values.

| Ref / function | Candidate | Reason / check |
|---|---|---|
| U_STATUS_BUF | SN74HCT14D, one gate | TTL-compatible input accepts the 3.3 V U3 COM HIGH; powered from 5 V |
| Q_STATUS_LED | onsemi MMBT3904LT1G, SOT-23 | Low-side LED current switch; pin 1=B, 2=E, 3=C |
| R_BASE | 2.2 kΩ | Approx. 1.3–2.0 mA first-order base-drive estimate (using VBE around 0.65–0.95 V and HCT14 HIGH around 3.8–5.0 V); verify the actual output voltage at this load and rail/temperature corners. This is well below TI's ±4 mA output-drive test point. |
| R_BE | 100 kΩ | Holds NPN OFF during power-up or a floating driver output |
| R_OPTO_LED | 560 Ω, 1% | Preliminary PC817 LED current target about 5.6–7.5 mA over the stated rail range and assumed LED/driver drops |
| U_STATUS_OPTO | PC817C SMD candidate; manufacturer/order code not yet frozen | ECA item 2101009006 describes PC817C SMD SOIC-4 and names Sharp, but omits a complete MPN and dimensioned land pattern. Do not claim a Sharp CTR bin or apply a Sharp package drawing to this stock without identity proof. See `PC817_SMD_IDENTIFICATION.md`. |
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

A C-rank PC817 may offer substantial nominal current-transfer margin, but the actual stock's CTR grade and manufacturer are not established by the ECA listing. Do not use the 200% minimum in a guaranteed design calculation until the exact MPN/datasheet is confirmed. Verify temperature, collector voltage, and GPIO LOW voltage on the actual part.

## 5. Important ground-domain limitation

This output PC817 provides the requested optical signal-transfer stage, but **it does not create a galvanic isolation barrier in the present architecture**: the MUX/HCT14/NPN LED side uses GND_LOGIC, and the ESP32-side transistor emitter also uses GND_LOGIC. The existing GND_SENSOR-to-GND_LOGIC bond further prevents claiming isolation between those domains.

If the requirement is optical signal transfer only, this topology meets that functional requirement. If true galvanic isolation between U3 and the ESP32 is required, the ESP32-side PC817 transistor must use a separate isolated supply/return and have no conductive connection to GND_LOGIC. That would require a separately designed isolated power domain and a revised grounding architecture.

## 6. Schematic corrections required

The status output is now captured in `STATUS_OUTPUT.kicad_sch` and included in the root hierarchy. The root netlist validator checks the required component pins and two distinct nets. The following release tasks remain:

- Verify the captured schematic visually in KiCad and confirm exact package/footprint mapping for the selected manufacturer parts. PC817C footprint remains intentionally blank until the actual SMD part is identified; do not assign a generic SOP-4 footprint by name alone. The PC817 symbol's datasheet field must remain unassigned or point to a clearly labelled family reference only; it must not imply Sharp is the confirmed manufacturer of the ECA stock.
- Verify both 4.7 kΩ pull-ups are separate parts on their intended nets.
- Confirm there is no direct copper continuity between `STATUS_MUX_COM` and `STATION_STATUS_GPIO` in the exported root netlist.
- Keep the hierarchy interface matrix, architecture decisions and BOM synchronized with the captured circuit.
- Add dedicated probe pads/test points for STATUS_MUX_COM, HCT14 pin 2 / STATUS_BUF_OUT, Q_STATUS_LED base, Q_STATUS_LED collector / STATUS_OPTO_K, and STATION_STATUS_GPIO. Prefer accessible pads (e.g. 1.0–1.5 mm exposed copper or a defined test-point footprint), provide nearby GND_LOGIC reference pads, and keep them outside the isolation/creepage geometry of the PLC field side. Add these to the schematic/BOM once exact test-point geometry is selected. Include HCT14/LED current in the final power budget.
- Run full ERC, root netlist validation, visual PDF/SVG review and the 16-station bench sequence.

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

- onsemi MMBT3904LT1G datasheet (SOT-23 Style 6: pin 1 base, pin 2 emitter, pin 3 collector): https://www.onsemi.com/download/data-sheet/pdf/mmbt3904lt1-d.pdf

- TI SN74HCT14D product page and datasheet: https://www.ti.com/product/SN74HCT14D and https://www.ti.com/lit/ds/symlink/sn74hct14.pdf
- TI CD74HC4067 datasheet: https://www.ti.com/lit/ds/symlink/cd74hc4067.pdf
- ECA listing, item 2101009006: https://eshop.eca.ir/تراشه-اپتوکوپلر-و-اپتوکانتر/1703-تراشه-اپتوکوپلر-pc817-پکیج-smd.html. The linked PDF filename is `PC817XxNSZ1B_07Oct16_Sp.pdf`, but its match to the sold stock has not been independently verified. See `PC817_SMD_IDENTIFICATION.md`; do not apply Sharp CTR or package specifications until the exact MPN is established.


## ProtoFlow board check — 2026-12-16

The current ProtoFlow PCB uses Sharp PC817X2NIP0F on the status channel. This is the Sharp rank-B device: the manufacturer listing specifies a minimum CTR of 130% at IF=5 mA and VCE=5 V. The existing direct topology has R52=1.5 kΩ to +5V, R49=330 Ω in series with U4's LED, and R50=10 kΩ pull-up on GPIO27. It produces about 2.08 mA U4 LED current and requires about 0.33 mA from U4's output transistor. Because 2.08 mA is below the CTR test current, U4's output LOW level still requires a bench check; do not assume generic PC817 CTR curves apply.

The 16 station input optocouplers also use PC817X2NIP0F. At 24 V nominal and Vf≈1.2 V, each 4.7 kΩ input resistor gives about 4.55 mA LED current. The status-MUX 1.5 kΩ pull-up draws about 3.33 mA when a selected optocoupler is on. The rank-B 130% minimum at 5 mA suggests adequate current transfer, but the guaranteed test point is slightly above the nominal 24 V LED current. Validate the selected MUX channel LOW voltage at the minimum actual PLC active voltage and temperature.

O20…O23 address stages are emitter followers with collector at +5V and 10 kΩ pull-downs; R1…R4 are 330 Ω from 3V3. Their expected high level is VCC−VBE, not a logic-level pull-up. Measure S0…S3 at the MUX pins with the real +5V rail; target at least 4.075 V at a 5.25 V rail (VIH(min)+0.4 V margin).
