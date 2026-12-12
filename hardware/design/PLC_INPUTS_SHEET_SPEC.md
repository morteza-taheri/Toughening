# PLC_INPUTS Sheet Capture Specification

Status: **electrical topology frozen for schematic capture; KiCad sheet and ERC still pending**

This document is the authoritative capture specification for the 16 isolated station-active inputs. It does not claim that a native KiCad sheet has already been created or electrically validated. The PLC status harness is separate from the RJ11 pressure-sensor harness: sixteen PLC active signals arrive through two RJ45 connectors (eight per connector), and the shared field-side return arrives through KF300 screw terminal(s).

## Per-channel circuit (repeat for stations 01–16)

### PLC / isolated field side

```
PLC_STxx_ACTIVE (+24 V when active)
    |
R_STxx 4.7 kΩ, 1206, >=0.25 W
    |
D_STxx red indicator LED, 0805
    |
U_STxx PC817C pin 1 (anode)
U_STxx PC817C pin 2 (cathode)
    |
PLC_RETURN_0V
```

- The resistor, indicator LED, and PC817 input LED are in series, matching the user's tested arrangement.
- Keep PLC_RETURN_0V on the isolated field side; do not connect it to GND_LOGIC.
- R_STxx remains 4.7 kΩ. Only its package changes from 0805 to 1206.
- Select the exact resistor only after checking continuous power, working-voltage rating, and derating. For a conservative upper-bound check that ignores the LED and optocoupler LED forward-voltage drops, a 4.7 kΩ resistor dissipates approximately 0.123 W at 24 V, 0.167 W at 28 V, and 0.191 W at 30 V. Therefore a 1206 / 0.25 W part is only a provisional minimum, not an automatic approval: verify its actual power derating at the maximum enclosure ambient, working-voltage rating, pulse/surge rating, and temperature rise. Recalculate if PLC voltage can exceed 30 V. The actual LED string will reduce resistor dissipation, but do not use that reduction as the sole design margin.

### Logic / MUX side

```
U_STxx PC817 pin 4 (collector) ---> MUX_S_CHxx
U_STxx PC817 pin 3 (emitter)   ---> GND_LOGIC

MUX-S common output SIG-S ---> ESP32 GPIO27
SIG-S ---> R_PULL_STATUS 4.7 kΩ 0805 ---> +3V3_LOGIC
```

- No per-channel pull-down resistor.
- No 5 V pull-up on SIG-S.
- GPIO27 is configured as `INPUT`; the external resistor establishes the idle HIGH state.
- Active PLC output turns the PC817 on and pulls the selected MUX channel LOW.
- Inactive PLC output turns the PC817 off and the common-node pull-up makes SIG-S HIGH.
- Firmware interpretation remains `LOW = station active`.

## PLC connector interface (two RJ45 signal ports plus KF300 return)

The PLC active signals do not use the station pressure RJ11 connectors. Use two RJ45 connectors:

| Connector | Contacts/signals | Nets |
|---|---|---|
| J_PLC_A | 8 active signal contacts | PLC_ST01_ACTIVE … PLC_ST08_ACTIVE |
| J_PLC_B | 8 active signal contacts | PLC_ST09_ACTIVE … PLC_ST16_ACTIVE |

The common field-side return is connected through KF300-2Pin screw terminal(s) and named `PLC_RETURN_0V`. Exact terminal quantity is TBD until the cabinet/field wiring plan is finalized. The PLC return remains isolated from `GND_SENSOR` and `GND_LOGIC`; do not route it through RJ11 pressure connectors or bond it to sensor ground.

Do not assign RJ45 physical contact numbers until the exact connector drawing and cable convention are verified. Mark both RJ45 ports **PLC 24 V — NOT ETHERNET**. They carry industrial PLC signals, not Ethernet; accidental connection to network equipment can damage equipment and create a hazardous fault.

## Net naming

| Signal | Meaning |
|---|---|
| PLC_ST01_ACTIVE … PLC_ST16_ACTIVE | Individual PNP PLC active outputs (+24 V when active) |
| PLC_RETURN_0V | Isolated PLC-side common return |
| +3V3_LOGIC | ESP32 logic supply |
| GND_LOGIC | PC817 output-side / ESP32 ground |
| MUX_S_CH01 … MUX_S_CH16 | Individual PC817 collector outputs to MUX-S channels |
| SIG-S | MUX-S common output to GPIO27 |

## BOM delta

| Ref range | Part | Qty | Package / rating |
|---|---|---:|---|
| R_ST01–R_ST16 | 4.7 kΩ | 16 | 1206, >=0.25 W; verify working voltage and derating |
| D_ST01–D_ST16 | Red indicator LED | 16 | 0805; verify Vf/current |
| U_ST01–U_ST16 | PC817C | 16 | SMD package/footprint must match purchased part |
| R_PULL_STATUS | 4.7 kΩ | 1 | 0805, +3V3_LOGIC to SIG-S |

## Capture / review checklist

1. Draw all 16 identical channels, with unique references and explicit channel net names.
2. Draw the single common SIG-S pull-up exactly once, after the MUX-S common output.
3. Show the isolation boundary graphically; do not join PLC_RETURN_0V and GND_LOGIC.
4. Verify PC817 pin numbering against the exact purchased SMD part and its footprint.
5. Verify the LED polarity and exact series path.
6. Run KiCad ERC and inspect the generated schematic in the target KiCad version.
7. Bench-test all 16 channels: PLC inactive must read HIGH; active must read LOW.
8. Test worst-case cable length, MUX leakage, pull-up voltage, and SIG-S settling before connecting the field harness.

No fabrication release is permitted until these checks and the remaining hardware release gates are complete.
