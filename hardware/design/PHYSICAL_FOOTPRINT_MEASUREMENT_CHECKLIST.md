# Physical Connector and Module Measurement Checklist

Status: logical connector symbols and root-netlist mapping are complete. **No physical connector or ESP32 footprint is released.** Record measurements from the exact delivered parts, not from a visually similar catalogue image.

## 1. RJ11 6P4C right-angle PCB jack — 20 pieces

User-supplied listing: https://jahan-electronic.ir/product/سوکت-تلفنی-روبوردی-6p4c-رایت

The Jahan listing could not be read by the web reader and no manufacturer drawing was available. A separate RoboChip listing uses code `C-E-Conn-6P4C-OnBoard`, but reports dimensions as unknown and is not confirmed to be the same exact part. Do not borrow dimensions or pin numbering from generic RJ11 drawings.

Measure / photograph:
- Front mating face, latch direction, side profile, top and PCB solder side.
- Identify which four of the six positions are loaded and their physical contact order.
- Trace each mating contact to its PCB solder tail with a continuity meter; record pin-1 orientation from the mating-face view.
- Solder-tail centre-to-centre pitch, row spacing, total row span, tail diameter/width and tail offset from the housing datum.
- Locating peg count, peg diameter and peg centre-to-centre spacing.
- Housing width, depth and height; panel-stop geometry; distance from front mating face to PCB datum.
- Confirm through-hole vs SMT construction and board-entry orientation.

Never connect a telephone line or unknown external voltage to any RJ11 port; these are low-voltage sensor/I/O ports only. The PCB silkscreen must carry a clear warning.\n\nLogical net assignment is already captured as A=upper pressure, B=lower pressure, C=+5V_SYS, D=GND_SENSOR for pressure ports; A=+3V3_LOGIC, B=GND_LOGIC, C=DS18B20_DATA, D=NC for temperature; and A=+3V3_LOGIC, B=GND_LOGIC, C=I2C_SDA, D=I2C_SCL for I²C. These letters are schematic-only identifiers, not physical contact numbers.

## 2. RJ45 plastic PCB jack — ECA item 2171013002

Listing: https://eshop.eca.ir/کانکتور-فیش-شبکه-و-تلفن/994-کانکتور-شبکه-rj45-پلاستیکی.html

The listing specifies 8P8C, 0.1 inch (2.54 mm) pin pitch, −40 to +85 °C, 125 V AC/DC and 1.5 A. Product images show eight through-hole tails and two locating pegs, but do not provide a complete hole-pattern drawing or contact numbering.

Measure / photograph:
- Pin-row centre coordinates and total span; confirm the advertised 2.54 mm pitch on the actual part.
- Locating peg centre-to-centre spacing, peg diameter and any polarity/keying features.
- Pin diameter, solder-tail length and row offset relative to the housing.
- Housing width/depth/height, mating-face orientation, latch direction and board datum.
- Trace physical contacts 1–8 from the mating face to the solder tails; identify pin 1 from the actual connector orientation.

Use only for isolated PLC 24 V station-active signals. Keep the silkscreen warning **PLC 24 V — NOT ETHERNET**. Do not assume the advertised 1.5 A rating removes the need to verify insulation and creepage for the actual board.

## 3. KF300-2Pin terminal — ECA item 2171012002

Listing: https://eshop.eca.ir/ترمینال-پیچی-و-کشویی/380-ترمینال-پیچی-مدل-kf300-2pin-رنگ-آبی.html

The listing headline specifies 5.0 mm pitch, 300 V AC, 16 A nominal, AWG14–22, −30 to +120 °C, PBT UL94V-0 and PCB mounting. However, a seller response in the same page states 4.4 mm centre-to-centre pin spacing. The seller also says the 16 A rating is nominal and has not been practically tested.

**Hard stop:** measure the delivered terminal's actual pin pitch before creating a footprint. Also record pin diameter/width, pin length, body width/height/depth, screw access direction, wire-entry direction and pin-1/position orientation. Do not use 5.0 mm merely because it is the headline specification.

The logical schematic assigns contact A to PLC_RETURN_0V and marks contact B NC/reserved. This does not determine physical terminal quantity or field wiring.

## 4. ESP32 DevKit V1 30-pin board

Record exact manufacturer, seller SKU and board revision. Photograph both sides and measure:
- PCB outline, thickness, header-row spacing, pad pitch, pin-1 location and USB connector position.
- Physical header pin numbering from the exact board drawing; map GPIO16–19, GPIO25, GPIO27, GPIO34, GPIO35, 3V3 and GND.
- 3V3 regulator and USB 5 V power path; determine whether externally driving 3V3 can back-feed the onboard regulator or USB.
- Mounting holes, antenna keep-out, component height and programming/reset access.

The current ESP32 symbol is a logical interface only. Its pin numbers 1–10 are abstract schematic identifiers, not physical DevKit header numbers. Do not create a footprint from a generic DevKit drawing.

## Measurement record

For each delivered part, record: manufacturer/marking, seller SKU, measured dimensions, contact-to-tail continuity map, pin-1 orientation, photographs (front/top/side/underside with caliper), date and person who measured it. Only then create and validate the KiCad footprint and connector-to-harness pin map.


### Additional RJ45 listing detail found 2026-12-12

The live ECA product page for item 2171013002 now exposes a support reply giving the body dimensions as **15 × 12.8 × 17.7 mm**. The same listing confirms 8P8C, 0.1 inch (2.54 mm) pin pitch and seller-listed electrical limits. This is useful envelope information, but the dimensions are not accompanied by a fully dimensioned pin/peg coordinate drawing, and the page does not identify the exact manufacturer MPN. Therefore it does not yet support a production footprint.

Before creating the footprint, still measure/confirm the eight solder-tail centre coordinates and row arrangement, locating peg coordinates/diameters, tail diameter, pin-1/contact numbering and body datum on the delivered part. Keep the 15 × 12.8 × 17.7 mm envelope as a seller-provided reference only, not a verified mechanical drawing.
