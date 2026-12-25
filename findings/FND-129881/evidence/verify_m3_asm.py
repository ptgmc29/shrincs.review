#!/usr/bin/env python3
"""Static ARM Cortex-M3 assembly instruction counter & call-graph verifier.

Stdlib-only script (compatible with `python3 -I`). Parses GAS/LLVM ARM Thumb
assembly (`.s`) files per function symbol, counts early-terminating long
multiply instructions (`umull`, `umlal`, `smull`, `smlal`, plus `umaal`,
`udiv`, `sdiv`, and `__aeabi_*` helper calls), and partitions functions by
exact static call-graph reachability from secret-key entrypoints vs public
verification entrypoints.
"""

from collections import Counter, deque
import hashlib
import json
import pathlib
import re
import sys

# Mnemonics of interest (base forms, before optional .w/.n or IT condition)
LONG_MUL_BASES = ("umull", "umlal", "smull", "smlal")
EXTRA_BASES = ("umaal", "udiv", "sdiv")
ALL_TRACKED_BASES = LONG_MUL_BASES + EXTRA_BASES

# ARM condition codes (for IT-block predicated forms like umullne, smulleq)
ARM_CONDS = (
    "", "eq", "ne", "cs", "hs", "cc", "lo", "mi", "pl",
    "vs", "vc", "hi", "ls", "ge", "lt", "gt", "le", "al",
)

INSN_PAT = re.compile(
    r"^\s*([a-z][a-z0-9_]*)(?:\.[wn])?\b(.*)$",
    re.IGNORECASE,
)

# Match branch/call instructions to a symbol (not local .L* labels)
BRANCH_OPS = {
    "bl", "blx", "b",
    "beq", "bne", "bcs", "bhs", "bcc", "blo", "bmi", "bpl",
    "bvs", "bvc", "bhi", "bls", "bge", "blt", "bgt", "ble", "bal",
}

# Arithmetic __aeabi_* helpers of interest (excluding memory ops like __aeabi_memcpy4)
AEABI_ARITH_SYMS = {
    "__aeabi_lmul",
    "__aeabi_uidiv",
    "__aeabi_idiv",
    "__aeabi_uidivmod",
    "__aeabi_idivmod",
    "__aeabi_uldivmod",
    "__aeabi_ldivmod",
}

# Functions whose only umull/udiv is public loop-index arithmetic (verified manually: x % 5 in Keccak-f1600)
PUBLIC_INDEX_ARITH_ONLY = {"p521_keccak_f1600"}

TYPE_FUNC_RE = re.compile(r"^\s*\.type\s+([A-Za-z0-9_.$]+)\s*,\s*[%@]function\b")
SIZE_FUNC_RE = re.compile(r"^\s*\.size\s+([A-Za-z0-9_.$]+)\s*,")
LABEL_RE = re.compile(r"^([A-Za-z0-9_.$]+):\s*(?:@.*|//.*)?$")


def match_tracked_mnemonic(op: str):
    op_l = op.lower()
    for base in ALL_TRACKED_BASES:
        if op_l == base:
            return base
        if op_l.startswith(base):
            rem = op_l[len(base):]
            if rem in ARM_CONDS or rem == "s":
                return base
    return None


def parse_asm_file(path: pathlib.Path):
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    funcs = {}
    pending_func = None
    cur_func = None

    for lineno, raw in enumerate(lines, start=1):
        # Strip comments for parsing
        code = raw.split("@", 1)[0].split("//", 1)[0].strip()
        if not code:
            continue

        m_type = TYPE_FUNC_RE.match(code)
        if m_type:
            pending_func = m_type.group(1)
            continue

        m_size = SIZE_FUNC_RE.match(code)
        if m_size:
            sym = m_size.group(1)
            if cur_func == sym:
                funcs[cur_func]["end_line"] = lineno
                cur_func = None
            continue

        m_lbl = LABEL_RE.match(code)
        if m_lbl:
            lbl = m_lbl.group(1)
            if lbl == pending_func:
                cur_func = lbl
                pending_func = None
                funcs[cur_func] = {
                    "name": cur_func,
                    "start_line": lineno,
                    "end_line": lineno,
                    "counts": Counter(),
                    "aeabi_calls": Counter(),
                    "callees": set(),
                    "matches": [],
                }
            continue

        if cur_func is None:
            continue

        # Skip directives
        if code.startswith("."):
            continue

        m_insn = INSN_PAT.match(code)
        if not m_insn:
            continue
        op = m_insn.group(1).lower()
        rest = m_insn.group(2).strip()

        base = match_tracked_mnemonic(op)
        if base is not None:
            funcs[cur_func]["counts"][base] += 1
            funcs[cur_func]["matches"].append((lineno, base, raw.strip()))

        # Check branch / call targets (excluding register-indirect like bx lr / blx r3)
        if op in BRANCH_OPS:
            target = rest.split(",", 1)[0].strip()
            # Clean optional (PLT) suffix
            if target.endswith("(PLT)"):
                target = target[:-5]
            if target and not target.startswith(".") and re.match(r"^[A-Za-z_][A-Za-z0-9_.$]*$", target):
                if target not in {"r0", "r1", "r2", "r3", "r4", "r5", "r6", "r7",
                                  "r8", "r9", "r10", "r11", "r12", "sp", "lr", "pc", "ip", "fp"}:
                    funcs[cur_func]["callees"].add(target)
                    if target in AEABI_ARITH_SYMS:
                        funcs[cur_func]["aeabi_calls"][target] += 1
                        funcs[cur_func]["matches"].append((lineno, f"call:{target}", raw.strip()))

    # Convert callee sets to sorted lists
    for f in funcs.values():
        f["callees"] = sorted(f["callees"])
    return funcs


def bfs_reachability(funcs: dict, roots: list, stop_at: set = None):
    """Return dict mapping reachable func_name -> shortest path from one of roots."""
    stop_at = stop_at or set()
    paths = {}
    q = deque()
    for r in roots:
        if r in funcs and r not in paths and r not in stop_at:
            paths[r] = [r]
            q.append(r)
    while q:
        u = q.popleft()
        for v in funcs[u]["callees"]:
            if v in funcs and v not in paths and v not in stop_at:
                paths[v] = paths[u] + [v]
                q.append(v)
    return paths


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def analyze_file(path: pathlib.Path):
    funcs = parse_asm_file(path)

    public_verify_boundaries = {
        "secp521r1_ecdsa_verify",
        "secp521r1_schnorrsig_verify",
        "secp521r1_adaptor_preverify",
        "p521_selftest_passes",
    }
    pubkey_create_reach = bfs_reachability(funcs, ["secp521r1_ec_pubkey_create"], stop_at=public_verify_boundaries)
    other_secret_roots = [
        "secp521r1_ecdsa_sign",
        "secp521r1_schnorrsig_sign",
        "secp521r1_adaptor_presign",
        "secp521r1_adaptor_adapt",
        "secp521r1_adaptor_extract",
        "secp521r1_context_randomize",
        "secp521r1_context_create",
        "secp521r1_context_preallocated_create",
        "secp521r1_ec_seckey_tweak_mul",
        "secp521r1_ec_seckey_tweak_add",
        "secp521r1_ec_pubkey_tweak_mul",
        "secp521r1_keypair_create",
        "secp521r1_keypair_tweak_add",
    ]
    other_secret_reach = bfs_reachability(funcs, other_secret_roots, stop_at=public_verify_boundaries)
    verify_roots = [
        "secp521r1_ecdsa_verify",
        "secp521r1_schnorrsig_verify",
        "secp521r1_adaptor_preverify",
        "secp521r1_ec_pubkey_parse",
    ]
    verify_reach = bfs_reachability(funcs, verify_roots)

    categories = {
        "pubkey_create_reachable": [],
        "other_secret_only": [],
        "public_index_only_on_secret_path": [],
        "public_verify_only": [],
        "unclassified_other": [],
    }

    for name, f in sorted(funcs.items()):
        c = f["counts"]
        lm_total = sum(c[m] for m in LONG_MUL_BASES)
        extra_total = sum(c[m] for m in EXTRA_BASES)
        aeabi_total = sum(f["aeabi_calls"].values())
        if lm_total == 0 and extra_total == 0 and aeabi_total == 0:
            continue

        entry = {
            "func": name,
            "start_line": f["start_line"],
            "end_line": f["end_line"],
            "umull": c["umull"],
            "umlal": c["umlal"],
            "smull": c["smull"],
            "smlal": c["smlal"],
            "long_mul_total": lm_total,
            "umaal": c["umaal"],
            "udiv": c["udiv"],
            "sdiv": c["sdiv"],
            "aeabi_calls": dict(f["aeabi_calls"]),
            "pubkey_create_path": pubkey_create_reach.get(name),
            "other_secret_path": other_secret_reach.get(name),
            "verify_path": verify_reach.get(name),
        }

        if name in PUBLIC_INDEX_ARITH_ONLY:
            categories["public_index_only_on_secret_path"].append(entry)
        elif name in pubkey_create_reach:
            categories["pubkey_create_reachable"].append(entry)
        elif name in other_secret_reach:
            categories["other_secret_only"].append(entry)
        elif name in verify_reach:
            categories["public_verify_only"].append(entry)
        else:
            categories["unclassified_other"].append(entry)

    def summarize(items):
        return {
            "func_count": len(items),
            "umull": sum(x["umull"] for x in items),
            "umlal": sum(x["umlal"] for x in items),
            "smull": sum(x["smull"] for x in items),
            "smlal": sum(x["smlal"] for x in items),
            "long_mul_total": sum(x["long_mul_total"] for x in items),
            "umaal": sum(x["umaal"] for x in items),
            "udiv": sum(x["udiv"] for x in items),
            "sdiv": sum(x["sdiv"] for x in items),
            "aeabi_total": sum(sum(x["aeabi_calls"].values()) for x in items),
        }

    all_items = (
        categories["pubkey_create_reachable"]
        + categories["other_secret_only"]
        + categories["public_index_only_on_secret_path"]
        + categories["public_verify_only"]
        + categories["unclassified_other"]
    )
    all_secret_limb_items = categories["pubkey_create_reachable"] + categories["other_secret_only"]

    return {
        "file": str(path),
        "sha256": sha256_file(path),
        "bytes": path.stat().st_size,
        "total_defined_functions": len(funcs),
        "pubkey_create_reachable_all_syms": sorted(pubkey_create_reach.keys()),
        "categories": categories,
        "subtotals": {
            "pubkey_create_reachable": summarize(categories["pubkey_create_reachable"]),
            "other_secret_only": summarize(categories["other_secret_only"]),
            "all_secret_limb_combined": summarize(all_secret_limb_items),
            "public_index_only_excluded": summarize(categories["public_index_only_on_secret_path"]),
            "public_verify_only_excluded": summarize(categories["public_verify_only"]),
            "unclassified_other": summarize(categories["unclassified_other"]),
            "grand_total_all_funcs": summarize(all_items),
        },
    }


def print_report(rep: dict):
    print("=" * 96)
    print(f"FILE: {rep['file']}")
    print(f"SHA256: {rep['sha256']}  BYTES: {rep['bytes']}  FUNCS: {rep['total_defined_functions']}")
    print("=" * 96)

    def print_cat(title, key, sub_key=None):
        items = rep["categories"][key]
        sub = rep["subtotals"][sub_key or key]
        print(f"\n--- {title} (funcs={sub['func_count']}, long_mul={sub['long_mul_total']} "
              f"[umull={sub['umull']}, umlal={sub['umlal']}, smull={sub['smull']}, smlal={sub['smlal']}], "
              f"udiv={sub['udiv']}, sdiv={sub['sdiv']}, aeabi={sub['aeabi_total']}) ---")
        if not items:
            print("  (none)")
            return
        print(f"  {'FUNCTION':45s} {'LINES':13s} {'UMULL':>5s} {'UMLAL':>5s} {'SMULL':>5s} {'SMLAL':>5s} {'TOTAL':>5s} {'AEABI/DIV'}")
        for x in items:
            extra = []
            if x["udiv"]:
                extra.append(f"udiv={x['udiv']}")
            if x["sdiv"]:
                extra.append(f"sdiv={x['sdiv']}")
            if x["umaal"]:
                extra.append(f"umaal={x['umaal']}")
            for k, v in sorted(x["aeabi_calls"].items()):
                extra.append(f"{k}={v}")
            extra_s = ",".join(extra) if extra else "-"
            lines_s = f"L{x['start_line']}-L{x['end_line']}"
            print(f"  {x['func']:45s} {lines_s:13s} {x['umull']:5d} {x['umlal']:5d} {x['smull']:5d} {x['smlal']:5d} {x['long_mul_total']:5d} {extra_s}")
            path_to_show = x["pubkey_create_path"] or x["other_secret_path"] or x["verify_path"]
            if path_to_show:
                print(f"      call_path: {' -> '.join(path_to_show)}")

    print_cat("A. REACHABLE FROM secp521r1_ec_pubkey_create (SECRET-LIMB PATH)", "pubkey_create_reachable")
    print_cat("B. OTHER SECRET-KEY / SIGNING / BLINDING PATHS (NOT REACHABLE FROM pubkey_create)", "other_secret_only")
    print_cat("C. PUBLIC LOOP-INDEX ARITHMETIC ONLY (EXCLUDED FROM SECRET-LIMB TOTALS)", "public_index_only_on_secret_path", "public_index_only_excluded")
    print_cat("D. PUBLIC-VERIFY-ONLY FUNCTIONS (EXCLUDED FROM SECRET-LIMB TOTALS)", "public_verify_only", "public_verify_only_excluded")
    print_cat("E. UNCLASSIFIED / OTHER FUNCTIONS", "unclassified_other")

    print("\nSUMMARY SUBTOTALS:")
    for k, v in rep["subtotals"].items():
        print(f"  {k:26s}: funcs={v['func_count']:2d}  umull={v['umull']:3d}  umlal={v['umlal']:3d}  "
              f"smull={v['smull']:3d}  smlal={v['smlal']:3d}  LONG_MUL={v['long_mul_total']:3d}  "
              f"udiv={v['udiv']:2d}  sdiv={v['sdiv']:2d}  aeabi={v['aeabi_total']:2d}")


def main():
    if len(sys.argv) < 2:
        print("Usage: verify_m3_asm.py [--json out.json] <file1.s> [file2.s ...]", file=sys.stderr)
        sys.exit(2)

    json_out = None
    files = []
    it = iter(sys.argv[1:])
    for arg in it:
        if arg == "--json":
            json_out = pathlib.Path(next(it))
        else:
            files.append(pathlib.Path(arg))

    reports = []
    for p in files:
        rep = analyze_file(p)
        reports.append(rep)
        print_report(rep)

    if json_out is not None:
        json_out.write_text(json.dumps(reports, indent=2) + "\n", encoding="utf-8")
        print(f"\nWrote JSON report to {json_out}")


if __name__ == "__main__":
    main()
