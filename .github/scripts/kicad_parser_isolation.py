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

def first_failing_prefix(forms, make_candidate, name_prefix):
    # Parse the complete section first. If it fails, binary-search the shortest
    # prefix that reproduces the failure instead of launching one KiCad process
    # for every symbol/form (the previous O(N) subprocess loop was very slow).
    if run_test(f"{name_prefix}_all", make_candidate(forms)):
        return None
    low, high = 1, len(forms)
    while low < high:
        middle = (low + high) // 2
        if run_test(f"{name_prefix}_prefix_{middle}", make_candidate(forms[:middle])):
            low = middle + 1
        else:
            high = middle
    return low

def make_library_candidate(symbols):
    lib = "(lib_symbols\\n" + "\\n".join(symbols) + "\\n)"
    return header + [lib, tail, embedded]

failed_index = first_failing_prefix(
    lib_children, make_library_candidate, "library_symbols"
)
if failed_index is not None:
    symbol = lib_children[failed_index - 1]
    symbol_name = symbol.split('"', 2)[1] if '"' in symbol else tag(symbol)
    print(f"FIRST FAILING LIBRARY SYMBOL (prefix {failed_index}): {symbol_name}")
    isolated_lib = "(lib_symbols\\n" + symbol + "\\n)"
    run_test("isolated_failing_symbol", header + [isolated_lib, tail, embedded])
else:
    print("\\nAll custom library symbols accepted.")
    excluded = set(required + ["lib_symbols", "sheet_instances", "embedded_fonts"])
    root_forms = [form for form in top if tag(form) not in excluded]
    lib = "(lib_symbols\\n" + "\\n".join(lib_children) + "\\n)"

    def make_root_candidate(forms):
        return header + [lib] + forms + [tail, embedded]

    failed_root = first_failing_prefix(
        root_forms, make_root_candidate, "root_forms"
    )
    if failed_root is not None:
        print("FIRST FAILING ROOT SCHEMATIC FORM")
        print(root_forms[failed_root - 1][:1500])
    else:
        print("\\nAll root schematic forms accepted by KiCad parser/ERC.")
