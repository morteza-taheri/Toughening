# Analog grounding, MUX return-current and ADC reference audit

Date: 2026-12-12  
Status: **schematic review complete; PCB implementation and bench validation remain open.**  
Scope: GND_SENSOR, GND_LOGIC, R_GND_SENSOR_BOND, the three CD74HC4067 banks, pressure dividers and ESP32 ADC reference.

## 1. Evidence reviewed

Reviewed the active hierarchical design pages:
- `hardware/kicad/POWER-MUX-Address.kicad_sch`
- `hardware/kicad/MUX.kicad_sch`
- `hardware/kicad/PRESSURE_INPUTS.kicad_sch`
- `hardware/kicad/Toughening-Controller.kicad_sch`

The schematic explicitly states:
- all three MUX devices use +5V_SYS and GND_LOGIC; their /E pins are tied low (enabled);
- the two pressure MUX COM outputs feed separate 12 kΩ / 10 kΩ candidate dividers;
- the lower divider resistors terminate at GND_SENSOR and their ADC nodes go to GPIO34/GPIO35;
- a single 0 Ω link, R_GND_SENSOR_BOND, joins GND_SENSOR to GND_LOGIC;
- PLC_RETURN_0V is intended to remain isolated through optocouplers.

This is a logical net topology. The repository has no released PCB layout, copper zones, track geometry, placement or return-current paths. Therefore the physical star point, Kelvin routing, plane impedance and separation from switching currents cannot yet be verified.

## 2. Confirmed schematic-level findings

### 2.1 One intentional sensor-to-logic bond

The single R_GND_SENSOR_BOND 0 Ω link is consistent with a controlled reference connection and should remain the only intentional GND_SENSOR/GND_LOGIC bond unless a measured redesign proves otherwise. Do not add a second ground bond at a connector, MUX, ESP32 header, USB shield or test instrument.

The bond is not galvanic isolation: the sensor and logic grounds are intentionally connected through this link. PLC_RETURN_0V is the separate isolated field-return domain.

### 2.2 MUX supply/ground reference differs from the divider return net

The three MUX devices are shown powered from +5V_SYS and GND_LOGIC. The pressure divider bottom resistors are returned to GND_SENSOR. Consequently, the analog signal path crosses between the sensor-ground reference and the MUX/ESP32 logic-ground reference through the single bond and the actual copper/harness impedances.

This is not automatically an ERC fault, but it makes PCB topology and ground-current control important. The analog output measured at the ADC can contain:
- sensor local-ground rise caused by the shared station cable return;
- GND_SENSOR copper drop between connector returns and the bond/divider reference;
- GND_LOGIC drop between the bond and MUX/ESP32 ground;
- MUX channel resistance/leakage and switching transients;
- coupled digital/address/ESP32 supply noise.

A single board-level 5 V rail measurement does not remove these ground-reference errors.

### 2.3 MUX decoupling is not explicitly captured on the MUX sheet

The current MUX sheet documents VCC and GND connections but does not show per-device local bypass capacitors. Do not assume that generic MUX modules contain adequate local decoupling. The exact purchased module layout and capacitor population are not yet verified.

Before PCB freeze, add/verify local high-frequency bypass at each MUX VCC/GND pair according to the exact IC/module datasheet and layout guidance. A 100 nF ceramic close to each IC is a common starting point, not a released value here; verify whether the module already has it and whether additional local bulk capacitance is needed. Keep the capacitor return short to the corresponding MUX GND pin/quiet logic return.

### 2.4 No PCB-level current path can yet be approved

Because the schematic is net-based, it cannot establish:
- whether the ESP32 Wi-Fi burst current shares a narrow segment with the ADC reference;
- whether LM2596 switching-current loops cross the analog area;
- whether MUX decoupling current returns through the ADC ground path;
- whether sensor connector returns are daisy-chained;
- whether the 0 Ω bond is physically located at the correct reference point;
- whether USB/PC connection introduces another unintended ground path.

These remain placement/routing review items, not conclusions about an existing board.

## 3. Recommended PCB grounding strategy for the first layout

These are layout requirements to evaluate in PCB design; they do not authorize changing the schematic net names or adding components yet.

1. **Define the bond location deliberately.** Place R_GND_SENSOR_BOND at the boundary between the sensor analog-return region and the logic/ESP32 reference region, close to the pressure ADC reference/divider return point. Avoid placing it near the 24 V input, buck switching node or high-current output connectors.
2. **Use a quiet Kelvin reference branch.** Route the lower ends of the two ADC divider resistors and the ADC reference return to the sensor-side pad of the single bond using a short, low-impedance quiet branch. Do not let station power-return current flow through a narrow trace shared with these divider returns.
3. **Return sensor connector currents deliberately.** Route each station's GND_SENSOR return to a low-impedance sensor-return collection region. Prefer separate radial branches to a broad return region over a daisy-chain path that makes upstream connector traces carry downstream station currents. The 16 station branches and the shared 5 V distribution must be sized for the measured maximum current and connector/wire resistance.
4. **Keep analog input paths compact.** Place each MUX COM output and its 12 kΩ / 10 kΩ candidate divider close together; keep the ADC node short and away from address lines, ESP32 antenna keep-out, buck SW nodes and high-current loops. Route the divider bottom to the quiet sensor-reference branch, not through a noisy MUX supply return segment.
5. **Keep MUX digital/control return local.** Address-line optocoupler/MUX switching return currents should flow in the logic region and should not share a narrow neck with the divider reference. Keep the three MUX devices' local VCC bypass loops compact.
6. **Control buck-converter loops.** Keep LM2596 input-switching and output-current loops compact and physically separated from pressure MUX COM, divider and ADC traces. Do not route analog signals under inductors or switch nodes. Use the actual module layout and switching waveform when placing the power modules.
7. **Respect ESP32 RF/current behavior.** Preserve the module antenna keep-out. Do not route sensitive analog nodes below/adjacent to the antenna. Measure ADC disturbance during Wi-Fi transmit bursts; average filtering is not a substitute for fixing a poor return path.
8. **Keep PLC isolation boundary intact.** Maintain the separate PLC_RETURN_0V domain and required clearance/creepage based on the actual installation category. Do not connect PLC return to either sensor or logic copper pour. Check optocoupler package spacing and PCB isolation after the exact package/footprint is chosen.
9. **Avoid multiple plane bonds.** If separate pours are used, connect GND_SENSOR and GND_LOGIC only at R_GND_SENSOR_BOND. Check that footprints, mounting holes, USB shield, programming headers, test pads and connector shells do not create unintended copper bridges.

A split-ground-plane strategy is not automatically superior to a continuous plane. The final copper partition/return geometry must be chosen from actual placement and current paths; do not create a slot that forces MUX/ADC return currents into long detours. A carefully partitioned placement with a continuous, controlled reference plane may outperform arbitrary plane splitting.

## 4. Critical shared-return limitation from the station harness

Each station cable uses one GND_SENSOR conductor for both sensor supply returns and both analog signal references. The two sensors' combined current therefore causes a local sensor-ground offset along that conductor and its contacts. The earlier harness audit calculates illustrative cable drops but the actual cable length/gauge/contact resistance remain unknown.

This field offset is upstream of the PCB ground strategy. A perfect board star point cannot remove voltage drop in the remote cable return. Measure the sensor output locally relative to the sensor's own ground and compare it with the same signal at the MUX input/ADC reference. If the offset exceeds the pressure-error allocation, a harness/connector architecture change or remote signal-conditioning architecture may be required.

## 5. Bench tests and measurements

Perform these tests on a prototype with the exact MUX, ESP32, regulators, harness and sensors:

### Static ground/reference measurements
- Measure R_GND_SENSOR_BOND resistance (four-wire/Kelvin method if practical) and verify no other intentional or accidental low-resistance bond exists.
- Measure voltage between GND_SENSOR at each station connector and the sensor-side bond pad at no load, one station, eight stations and all 16 stations.
- Measure voltage between the sensor-side bond pad and GND_LOGIC at the MUX ground pin and ESP32 ADC ground under the same load states.
- Measure each sensor output locally relative to its local ground and again at the MUX input relative to MUX GND_LOGIC.
- Measure both divider bottom/reference points relative to ESP32 ADC ground during steady operation and Wi-Fi bursts.

### Dynamic/noise measurements
- Scope +5V_SYS, GND_LOGIC, GND_SENSOR and the two ADC nodes during ESP32 Wi-Fi transmit bursts, MUX address transitions and maximum sensor load.
- Compare ADC noise with Wi-Fi disabled/enabled and with the MUX address static/switching.
- Measure crosstalk by holding one channel at a stable precision voltage while switching all other channels through minimum/maximum values.
- Measure settling after worst-case channel-to-channel voltage steps; verify the current firmware acquisition delay separately, without changing firmware as part of this hardware audit.
- Inspect MUX VCC/GND directly at each IC during switching; verify local bypass performance and absence of ground bounce.

### Instrumentation caution
A grounded oscilloscope probe can unintentionally connect board ground to protective earth or another instrument ground. Use differential probes or a deliberately reviewed single-point measurement setup. Do not clip multiple earth-referenced probe grounds to different nominal ground domains; this can bypass R_GND_SENSOR_BOND or PLC optocoupler isolation.

## 6. Proposed acceptance gates

These are proposed engineering gates, not measured results:
- exactly one intentional GND_SENSOR-to-GND_LOGIC bond is present;
- no unintended connection exists between PLC_RETURN_0V and either logic/sensor ground;
- station return-current drops and GND_LOGIC drops are measured at worst-case load and fit the approved pressure-error budget;
- no ADC reference shift or MUX ground bounce produces a pressure error beyond the approved accuracy budget during Wi-Fi/MUX activity;
- local MUX bypassing is verified on the exact IC/module;
- ADC noise, channel crosstalk and settling pass the defined pressure measurement error budget across all 32 channels;
- the PCB layout review confirms quiet analog paths, controlled return currents, compact buck loops, RF keep-out and isolation spacing.

The project currently treats 0.1 bar as display resolution, not a demonstrated accuracy target. Establish a formal pressure accuracy/error budget before assigning numeric millivolt acceptance limits.

## 7. Release decision

**HOLD.** The logical single-point bond is retained as the current architecture, but no physical ground-plane split, copper geometry, Kelvin route, extra capacitor or additional bond is approved from schematic-only evidence. Complete PCB placement/routing review and the measurements above before changing the ground topology or releasing fabrication.

Related records:
- `PRESSURE_STATION_HARNESS_GROUND_AND_VOLTAGE_DROP_AUDIT.md`
- `POWER_BUDGET_AND_REGULATOR_QUALIFICATION.md`
- `MUX_SHEET_SPEC.md`
- `OPEN_ITEMS.md` H25 and H26.
