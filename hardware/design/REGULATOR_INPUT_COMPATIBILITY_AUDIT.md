# Regulator Input Compatibility Audit — MP1584EN vs 24 V Cabinet Rail

Date: 2026-12-12  
Branch: `hardware/complete-hierarchical-design`  
Status: **engineering hold — MP1584EN is not approved for direct connection to the current J1 supply envelope.**

## 1. Executive finding

The later MP1584EN proposal conflicts with the power source already identified in the project. The Siemens SITOP PSE202U 6EP1961-3BA21 has a stated 24–28.8 V input range and an output approximately 0.5 V below its input. The derived planning envelope at Toughening board J1 is therefore approximately **23.5–28.3 V DC**, before any cabinet transients, wiring spikes or switching events. This is a calculated planning envelope, not a measured J1 range.

MPS specifies the MP1584 recommended operating input range as **4.5–28 V**. Its absolute-maximum VIN rating is **30 V**. The 28.3 V planning high end is already 0.3 V above the recommended operating maximum and leaves only 1.7 V to the absolute maximum. Absolute maximum is a stress limit, not a usable operating target or transient allowance. Consequently, an MP1584EN module connected directly to J1 is **not qualified and must not be selected for this design**.

The MPS product page also marks MP1584 as **not recommended for new designs**. This is an additional lifecycle/design-in concern, independent of the input-voltage mismatch.

## 2. Distinguish the two 28–30 V values

- The user's reported **28–30 V PLC station-active signal** belongs to the isolated PLC input circuits. It is not the board's buck-converter input supply.
- The board's own supply is downstream of the Siemens SITOP redundancy module. Its derived normal planning envelope is 23.5–28.3 V at J1.
- These are separate electrical paths and must not be conflated. The PLC signal range does not establish the J1 supply range, and vice versa.

## 3. Regulator decision status

| Candidate | Published input information | Decision |
|---|---|---|
| MP1584EN IC / module | 4.5–28 V recommended operating; 30 V absolute maximum | **Rejected for direct J1 input** under the present 23.5–28.3 V planning envelope. Reconsider only if a separately engineered upstream pre-regulator/clamp guarantees VIN within operating limits with transient margin, and the complete module is qualified. |
| ECA LM2596 CV/CC module, item 3011015038 | Seller advertises 5–35 V input; exact module component ratings and continuous thermal capability are not established | Remains the current documented baseline candidate, not a released or bench-qualified selection. Verify both physical modules, especially input capacitors, catch diode, IC marking, inductor and thermal performance. The 35 V seller claim does not establish transient immunity. |
| Alternative industrial buck | Not selected | If the exact LM2596 modules fail qualification, choose a converter/module with a guaranteed operating input range above the measured J1 maximum plus the defined transient envelope. Do not pick solely by headline current rating. |

The architecture register, hardware baseline, power budget and BOM continue to list the two LM2596 modules as the current candidate baseline. The MP1584EN proposal is recorded here as evaluated and rejected for direct J1 connection; it must not silently replace the LM2596 baseline in the schematic or BOM.

## 4. Required next checks

1. Measure J1 minimum/maximum during normal operation, startup, load steps and SITOP redundancy switchover. Capture fast transients with an appropriately rated oscilloscope probe and defined bandwidth.
2. Identify the upstream SITOP power-supply models and obtain their output tolerance, startup and transient specifications.
3. Inspect both actual LM2596 modules and record both-side photographs, PCB revision, IC, diode, inductor and capacitor markings.
4. Confirm the module's complete-board input rating from the weakest component, not only the controller IC rating or seller headline.
5. Qualify 5 V and 3.3 V branches separately at measured maximum loads; capture ripple, startup overshoot, load-step response, efficiency and thermal rise at maximum enclosure ambient.
6. Complete reverse-polarity and transient protection design and coordinate it with F1, downstream limits and the defined surge envelope.
7. If replacing LM2596, prefer a documented industrial buck with operating input margin above the measured normal maximum and specified transients. Recalculate dissipation, input current, fuse coordination and thermal design.

## 5. References

- MPS MP1584 datasheet, recommended operating VIN 4.5–28 V and absolute maximum VIN 30 V: https://www.monolithicpower.com/en/documentview/productdocument/index/version/2/document_type/Datasheet/lang/en/sku/MP1584EN-LF-Z/document_id/204/
- MPS MP1584 product page; marked “NOT RECOMMENDED FOR NEW DESIGNS”: https://www.monolithicpower.com/en/products/power-management/mp1584.html
- Project upstream supply analysis: `24V_INPUT_PROTECTION_REQUIREMENTS.md`
- Project module qualification: `POWER_BUDGET_AND_REGULATOR_QUALIFICATION.md`

No schematic, footprint, fuse value, regulator rating or fabrication release is approved by this audit.
