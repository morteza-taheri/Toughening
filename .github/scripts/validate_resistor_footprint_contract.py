#!/usr/bin/env python3
"""Check that resistor BOM package metadata matches the 1206 PCB footprints."""
from __future__ import annotations
import re
import sys
from pathlib import Path

def blocks(source: str, token: str):
    result=[]
    pos=0
    while True:
        pos=source.find(token,pos)
        if pos<0: break
        depth=0; quote=False; escape=False
        for i in range(pos,len(source)):
            c=source[i]
            if quote:
                if escape: escape=False
                elif c=="\\": escape=True
                elif c=='"': quote=False
                continue
            if c=='"': quote=True
            elif c=="(": depth+=1
            elif c==")":
                depth-=1
                if depth==0:
                    result.append(source[pos:i+1]);pos=i+1;break
    return result

def prop(block: str, name: str) -> str:
    match=re.search(r'\(property "'+re.escape(name)+r'" "([^"]*)"',block)
    return match.group(1) if match else ""

def main() -> int:
    if len(sys.argv)!=3:
        raise SystemExit("usage: validate_resistor_footprint_contract.py <schematic> <pcb>")
    schematic=Path(sys.argv[1]).read_text(encoding="utf-8")
    pcb=Path(sys.argv[2]).read_text(encoding="utf-8")
    refs={}
    for block in blocks(schematic,"(symbol (lib_id"):
        ref=prop(block,"Reference")
        if ref: refs[ref]=block
    board_refs={}
    for block in blocks(pcb,"(footprint "):
        match=re.search(r'\(fp_text reference "([^"]+)"',block)
        if match: board_refs[match.group(1)]=block
    errors=[]
    old_1k_refs=[f"R{i}" for i in range(5,37)]
    for ref in old_1k_refs:
        block=refs.get(ref,"")
        if not block:
            errors.append(f"{ref}: missing schematic resistor")
            continue
        if prop(block,"ManufacturerPart")!="1206W4F1001T5E" and prop(block,"Symbol")!="1206W4F1001T5E" and prop(block,"Device")!="1206W4F1001T5E":
            errors.append(f"{ref}: manufacturer/symbol part is not 1206W4F1001T5E")
        if prop(block,"Supplier Footprint")!="1206":
            errors.append(f"{ref}: supplier package is not 1206")
        if prop(block,"SupplierPart")!="C4410":
            errors.append(f"{ref}: LCSC part is not C4410")
        board=board_refs.get(ref,"")
        if not board or "Altium:R1206" not in board:
            errors.append(f"{ref}: PCB footprint is not Altium:R1206")

    divider_parts = {
        "R46": ("12kΩ", "1206W4F1202T5E", "C17912"),
        "R74": ("12kΩ", "1206W4F1202T5E", "C17912"),
        "R47": ("10kΩ", "1206W4F1002T5E", "C17902"),
        "R75": ("10kΩ", "1206W4F1002T5E", "C17902"),
    }
    for ref, (value, mpn, lcsc) in divider_parts.items():
        block=refs.get(ref,"")
        if not block:
            errors.append(f"{ref}: missing ADC divider resistor")
            continue
        if prop(block,"Value")!=value:
            errors.append(f"{ref}: schematic value is not {value}")
        if prop(block,"MPN")!=mpn:
            errors.append(f"{ref}: MPN is not {mpn}")
        if prop(block,"Distributor Part")!=lcsc:
            errors.append(f"{ref}: LCSC part is not {lcsc}")
        if prop(block,"Manufacturer")!="UNI-ROYAL(厚声)":
            errors.append(f"{ref}: manufacturer is not UNI-ROYAL")
        if prop(block,"Supplier Footprint")!="1206":
            errors.append(f"{ref}: supplier package is not 1206")
        board=board_refs.get(ref,"")
        if not board or "Altium:R1206" not in board:
            errors.append(f"{ref}: PCB footprint is not Altium:R1206")
    if errors:
        print("Resistor BOM/footprint contract: FAIL")
        for error in errors: print(" - "+error)
        return 1
    print("Resistor BOM/footprint contract: PASS (32 × 1 kΩ channel resistors; 2 × 12 kΩ and 2 × 10 kΩ ADC divider resistors; all 1206)")
    return 0

if __name__=="__main__":
    raise SystemExit(main())
