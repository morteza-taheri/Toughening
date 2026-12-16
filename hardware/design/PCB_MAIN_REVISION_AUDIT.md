# Main-branch KiCad revision audit

Date: 2026-12-16  
Reference revision: `main` at `16dc6ad1f6fc322459890d4d244c73d5f0f407c6`  
Scope: uploaded KiCad 10 schematic/PCB and firmware acquisition mapping.

## Authority and scope

This record is derived from the KiCad 10 netlist exported by the CI run for the reference revision and cross-checked against the PCB net assignments. It supersedes the older hierarchical-design station map for the current `hardware/Kicad/Toughening.kicad_sch` and `Toughening.kicad_pcb` files. It does not approve fabrication.

## Confirmed station connector pinout

For each station connector ST1–ST16, the schematic netlist assigns:

- pin 1: +5V
- pin 2: upper pressure signal
- pin 3: GND
- pin 4: lower pressure signal

ST2 is consistent with ST1 and ST3: ST2 pin 2 is AI3 and ST2 pin 4 is AI4. The input series resistors and MUX channels then carry AI3 to M3 and AI4 to M4.

## Confirmed three-MUX channel map

All three CD74HC4067 devices share S0–S3. The two pressure MUXes do not represent “upper bank” and “lower bank” across all sixteen stations. Instead, each pressure MUX carries eight stations, with upper/lower channels interleaved per station:

- MUT1: M1–M16 = ST1–ST8, two channels per station (upper then lower).
- MUT2: M17–M32 = ST9–ST16, two channels per station (upper then lower).
- MUT3: DIN1–DIN16 = station-active status for ST1–ST16, one channel per station.

The MUX common outputs are distinct:
- MUT1 COM (A00) → MT1 → R46 → GPIO34.
- MUT2 COM (A01) → MT2 → R74 → GPIO35.
- MUT3 COM (DO_COM) → U4 optocoupler → GPIO27, with R50 pull-up to +3V3.

For station index (s=0\ldots15):
- pressure bank = MUT1 if (s<8), otherwise MUT2;
- local pressure MUX channel for upper = (2(s\bmod8));
- local pressure MUX channel for lower = (2(s\bmod8)+1);
- ADC = GPIO34 for MUT1, GPIO35 for MUT2;
- status MUX3 channel = (s).

The canonical CSV `STATION_CHANNEL_MAP.csv` has been updated to encode this exact mapping.

## Firmware changes in this branch

- Acquisition selects the upper and lower pressure channels from the correct pressure-bank ADC and samples MUT3 independently by station index.
- Compile-time assertions cover ST1, ST2, ST9 and ST16 edge cases.
- The status LED is restricted to GPIO2 in firmware and web settings.
- The imported PCB's O20/O21/O23 LED inputs are GPIO-to-anode and therefore active-HIGH. O22 is reversed and cannot conduct. Firmware now drives S0/S1/S3 active-HIGH, holds S2 low, and refuses to publish pressure readings for channels requiring S2=1. It marks status unavailable where the MUT3 station channel requires S2=1. This is a safety accommodation only; O22 still requires a physical schematic/PCB correction.
- Pressure channels blocked by S2 are ST3, ST4, ST7, ST8, ST11, ST12, ST15 and ST16. Status channels blocked by S2 are ST5–ST8 and ST13–ST16.
- The first ADC conversion after each MUX address change is discarded before averaging to reduce residual sample/hold charge.

No changes were made to:
- LM2596 module model/footprint selection or regulator topology;
- RX2/TX2 assignments;
- the physical O20–O23 wiring or polarity.

## Reserved GPIO16–GPIO19 / optocoupler correction

The current netlist still connects ESP32 GPIO16–GPIO19 to the four address optocouplers O20–O23, while the agreed future UART2 assignment uses GPIO16/GPIO17 for RX2/TX2. This is a pin-resource conflict until the user-owned RX2/TX2 and S0–S3 reassignment is completed. This branch intentionally does not change those pins.

The current O20–O23 LED input wiring is also not uniform: O20, O21 and O23 use GPIO-to-anode with cathode at GND, while O22 has its LED pins reversed (GPIO18 through R3 to the cathode, anode to GND). The O22 LED cannot forward-bias in that orientation. The physical O20–O23 wiring remains unchanged. Firmware has been adapted to the imported schematic's present polarity: S0/S1/S3 are driven active-HIGH, while S2 is held LOW because O22 cannot conduct. Channels requiring S2=1 are deliberately treated as unavailable rather than returning readings from the wrong MUX input. After the physical O22 correction, restore S2 control and rerun the address/settling tests before enabling all 16 channels.

## Analog scaling: not yet approved

The uploaded schematic uses adjustable MT1/MT2 common-output dividers before the ADCs. The actual trimmer settings and measured transfer ratios are not established by the schematic/netlist. Therefore the existing nominal (5.0/3.3) reconstruction multiplier remains provisional and must not be treated as a verified calibration factor.

Before production use:
1. Measure each MUX-output-to-ADC transfer ratio at several known voltages, including both ends of the sensor operating range.
2. Record the actual MT1 and MT2 settings and verify that ADC pins remain within ESP32 limits at maximum normal and fault voltages.
3. Update the two bank-specific reconstruction/calibration factors if the measured ratios differ.
4. Verify channel settling, cross-talk and ADC accuracy with the exact MUX modules, harness and sensors.

## Electrical and PCB release blockers

The latest CI run for the reference revision reports:
- ERC: 747 violations (primarily missing Protoflow symbol/footprint library resolution, plus connectivity/grid warnings).
- PCB DRC: 361 violations.
- Schematic/PCB parity: 597 issues.
- Unconnected PCB items: 0.

The zero-unconnected-item count does not make the board fabrication-ready. The parity findings and missing local library resolution must be addressed; silkscreen overlap/height/edge issues also require correction. Do not silence DRC/ ERC severities or add blanket exclusions to obtain a green workflow.

Other items that remain measurement- or component-dependent:
- validate BAT54S exact pinout and clamp orientation; calculate aggregate fault current into +5V;
- define reverse-polarity and transient protection for the 24 V input from the real supply/surge environment;
- choose fuse ratings from measured load/inrush, wire gauge and fault current;
- verify regulator module input/output limits, current, ripple and thermal performance without changing the user's selected models or footprints;
- verify USB/3V3 back-feed behavior;
- verify RJ11 4P4C footprints against the exact purchased connectors and cable orientation;
- measure the PC817 address-stage HIGH level against the exact HC4067 VIH at maximum +5V rail;
- complete physical isolation/creepage review for the PLC 24 V interface.

## Physical validation required

The following cannot be closed by source inspection or CI:
- exact connector and module footprint fit against purchased components;
- MUX channel selection 0–15 on all three physical modules;
- PC817 address voltage and timing;
- pressure analog transfer, accuracy, noise, crosstalk and settling;
- PLC active/inactive status at GPIO27;
- 24 V input protection, fuse coordination and regulator thermal/ripple tests.

Until these are recorded, this revision remains **engineering prototype / not approved for fabrication**.
