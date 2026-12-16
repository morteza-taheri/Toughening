from pathlib import Path
import subprocess
import sys

source_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("hardware/kicad/Toughening-Hardware.kicad_sch")
source = source_path.read_text(encoding="utf-8")
print(f"Isolating KiCad parser input: {source_path}")

def child_forms(text, root_tag):
    marker = "(" + root_tag
    root = text.find(marker)
    if root < 0:
        return []
    out, start, depth = [], None, 1
    quoted = escaped = False
    for i, ch in enumerate(text[root + len(marker):], root + len(marker)):
        if quoted:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                quoted = False
            continue
        if ch == '"':
            quoted = True
        elif ch == "(":
            if depth == 1:
                start = i
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0:
                return out
            if depth == 1 and start is not None:
                out.append(text[start:i + 1])
                start = None
    raise SystemExit(f"Unbalanced {root_tag} section")

def tag(form):
    return form[1:].lstrip().split(None, 1)[0].split(")", 1)[0]

top = child_forms(source, "kicad_sch")
by_tag = {}
for form in top:
    by_tag.setdefault(tag(form), []).append(form)

required = ["version", "generator", "uuid", "paper", "title_block"]
header = [by_tag[t][0] for t in required]
lib_children = child_forms(by_tag["lib_symbols"][0], "lib_symbols")
tail = by_tag["sheet_instances"][0]
embedded = by_tag.get("embedded_fonts", ["(embedded_fonts no)"])[0]

def run_test(name, forms):
    candidate = "(kicad_sch\n" + "\n".join(forms) + "\n)"
    path = Path(f"/tmp/{name}.kicad_sch")
    path.write_text(candidate)
    result = subprocess.run(
        ["kicad-cli", "sch", "erc", "-o", f"/tmp/{name}.rpt", str(path)],
        text=True, capture_output=True
    )
    print(f"\n=== {name}: exit={result.returncode} ===")
    print((result.stdout + result.stderr).strip() or "(no diagnostic text)")
    return result.returncode == 0

lib_accumulated = []
for index, symbol in enumerate(lib_children, 1):
    lib_accumulated.append(symbol)
    lib = "(lib_symbols\n" + "\n".join(lib_accumulated) + "\n)"
    if not run_test(f"library_symbol_{index}_{tag(symbol)}", header + [lib, tail, embedded]):
        symbol_name = symbol.split('"', 2)[1] if '"' in symbol else tag(symbol)
        print(f"FIRST FAILING LIBRARY SYMBOL: {symbol_name}")
        isolated_lib = "(lib_symbols\\n" + symbol + "\\n)"
        run_test(f"isolated_symbol_{index}", header + [isolated_lib, tail, embedded])
        break
else:
    print("\nAll custom library symbols accepted.")
    excluded = set(required + ["lib_symbols", "sheet_instances", "embedded_fonts"])
    root_accumulated = []
    for index, form in enumerate(top, 1):
        form_tag = tag(form)
        if form_tag in excluded:
            continue
        root_accumulated.append(form)
        lib = "(lib_symbols\n" + "\n".join(lib_children) + "\n)"
        if not run_test(f"root_form_{index}_{form_tag}", header + [lib] + root_accumulated + [tail, embedded]):
            print("FIRST FAILING ROOT SCHEMATIC FORM")
            print(form[:1500])
            break
    else:
        print("\nAll root schematic forms accepted by KiCad parser/ERC.")
