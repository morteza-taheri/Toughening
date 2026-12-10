# TEMPERATURE Sheet Capture Specification

Status: **two shared DS18B20 channels are implemented in firmware; physical probe wiring and ROM identities are not yet commissioned**.

## Functional architecture
- Two temperature probes total for the machine:
  - upper-side shared nozzle temperature;
  - lower-side shared nozzle temperature.
- They are not per-station sensors. Do not add 32 temperature inputs or show 32 temperature channels in the rebuilt hardware.
- Firmware currently defines one shared OneWire data bus on GPIO25 and two explicit 8-byte ROM arrays: `TM_DS18B20_UPPER_ROM` and `TM_DS18B20_LOWER_ROM`.
- Both ROM arrays are currently all-zero placeholders. Upper/lower identity is therefore not configured until the physical probes are discovered and their ROMs are entered.

## Electrical capture
- Use a single shared OneWire data net `DS18B20_DATA` from GPIO25 to both probes, subject to confirmation that the actual cable topology and length are suitable.
- Provide a pull-up from `DS18B20_DATA` to +3V3_LOGIC. Do not pull the data line to 5 V.
- Each probe requires its specified supply and common reference. Capture the actual three-wire connection only after confirming probe cable colors/pinout from its datasheet or continuity measurement; never rely on wire color alone.
- The probes share GND_LOGIC reference. Keep the sensor bus return out of the isolated PLC_RETURN_0V domain.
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

Do not release the temperature sheet as electrically validated until both ROM IDs are programmed and the physical upper/lower mapping test passes.
