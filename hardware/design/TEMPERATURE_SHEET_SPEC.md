# TEMPERATURE Sheet Capture Specification

Status: **shared DS18B20_DATA bus and one 4.7 kΩ pull-up are now captured on the TEMPERATURE child sheet; selected RJ11 6P4C probe connectors; physical probe wiring and ROM identities are not yet commissioned**.

## Functional architecture
- Two temperature probes total for the machine:
  - upper-side shared nozzle temperature;
  - lower-side shared nozzle temperature.
- They are not per-station sensors. Do not add 32 temperature inputs or show 32 temperature channels in the rebuilt hardware.
- Firmware currently defines one shared OneWire data bus on GPIO25 and two explicit 8-byte ROM arrays: `TM_DS18B20_UPPER_ROM` and `TM_DS18B20_LOWER_ROM`.
- Both ROM arrays are currently all-zero placeholders. Upper/lower identity is therefore not configured until the physical probes are discovered and their ROMs are entered.

## Selected probe connectors
Use two right-angle PCB-mount RJ11 6P4C female jacks:
- J_TEMP_UPPER — upper DS18B20 probe.
- J_TEMP_LOWER — lower DS18B20 probe.

Each jack has four contacts, with the following logical assignments (physical contact numbers remain TBD pending the exact jack drawing):
1. +3V3_LOGIC — DS18B20 supply;
2. GND_LOGIC — probe return;
3. DS18B20_DATA — shared OneWire data bus;
4. NC / reserved — leave unconnected unless a future documented revision assigns it.

The OneWire pull-up is from DS18B20_DATA to +3V3_LOGIC only. Do not pull the data line to +5 V. Confirm the actual probe's three-wire pinout and cable colors from its datasheet or continuity test; never rely on wire color alone.

## Electrical capture
- Use a single shared OneWire data net `DS18B20_DATA` from GPIO25 to both probes, subject to confirmation that the actual cable topology and length are suitable.
- Provide one appropriately sized pull-up from `DS18B20_DATA` to +3V3_LOGIC at the controller/bus source. Do not add an independent pull-up at each connector unless the total parallel resistance is recalculated.
- Both probes share GND_LOGIC reference. Keep the sensor bus return out of the isolated PLC_RETURN_0V domain.
- The fourth RJ11 contact remains NC; do not repurpose it as +5 V.
- Place local decoupling only if required by the selected probe/cable design; avoid adding unsupported capacitors to the OneWire data line.

## Firmware behavior and timing
- Current firmware uses a 750 ms DS18B20 conversion allowance and a 3000 ms stale-data threshold.
- These are firmware settings, not guaranteed physical bus timings for every resolution/power mode. Confirm configured resolution and actual conversion behavior.
- Firmware must map temperatures by ROM identity, not by enumeration order. Preserve this behavior.
- Missing/zero ROM addresses must remain reported as unconfigured; never silently assign the first discovered device as upper or lower.

## Commissioning checklist
1. Record each probe manufacturer, part number, cable length and wiring/pinout.
2. Scan the bus and capture both unique 8-byte ROM IDs.
3. Warm one probe at a time and confirm the correct upper/lower channel changes.
4. Check CRC/error handling, disconnect detection, stale-data behavior and recovery.
5. Verify bus rise time and signal integrity with both probes connected at final cable length.
6. Confirm temperature readings against a traceable reference at representative operating points.
7. Verify the shared bus remains reliable during simultaneous mux scanning and Wi-Fi transmission.
8. Confirm the RJ11 pinout and continuity for each probe connector before plugging in probes.

Do not release the temperature sheet as electrically validated until both ROM IDs are programmed and the physical upper/lower mapping test passes.


## KiCad capture status

- TEMPERATURE child page now contains one 4.7 kΩ pull-up from DS18B20_DATA to +3V3_LOGIC.
- The two physical RJ11 connectors remain owned by CONNECTORS and will share +3V3_LOGIC, GND_LOGIC and DS18B20_DATA; fourth contacts remain NC.
- The sheet deliberately does not add a disconnected GND_LOGIC label or extra pull-up at either probe.
- Probe test pads and physical pin numbers remain pending until the exact connector and harness are verified.
