#!/usr/bin/env python3
"""Independent census of SHRINCS 64-bit-width (S_64 / S_64+1) coverage at depths 33..255.

Reads public JSON vector files strictly as data using only the Python standard library.
Usage:
    python3 -I scan_vectors.py <test-vectors.json> <pq_script_assets.json> <shrincs_vectors.json>
"""
import json
import math
import sys


def s32(indicator: int) -> int:
    if indicator == 255:
        return 5777
    depth = 255 - indicator
    return 1 + 16 + math.ceil(min(depth, 32) / 8) + 2 + 512 + 16 * depth


def s64(indicator: int) -> int:
    if indicator == 255:
        return 5777
    depth = 255 - indicator
    return 1 + 16 + math.ceil(min(depth, 64) / 8) + 2 + 512 + 16 * depth


def parse_script_pushes(script: bytes):
    i, n, ops = 0, len(script), []
    while i < n:
        op = script[i]
        i += 1
        if 1 <= op <= 75:
            ops.append(("PUSH", op))
            i += op
        elif op == 0x4C and i + 1 <= n:
            length = script[i]
            i += 1
            ops.append(("PUSH", length))
            i += length
        elif op == 0x4D and i + 2 <= n:
            length = int.from_bytes(script[i : i + 2], "little")
            i += 2
            ops.append(("PUSH", length))
            i += length
        elif op == 0x4E and i + 4 <= n:
            length = int.from_bytes(script[i : i + 4], "little")
            i += 4
            ops.append(("PUSH", length))
            i += length
        else:
            ops.append(("OP", op))
    return ops


def scan_script_vectors(path: str, label: str):
    data = json.load(open(path, encoding="utf-8"))
    total_wit_items = 0
    s64_hits = []
    s64_plus1_hits = []
    deep_48_rows = []
    size_err_rows = []

    for idx, row in enumerate(data):
        comment = row.get("comment", "")
        err = row.get("error", "")
        for outcome in ("success", "failure", "final"):
            branch = row.get(outcome)
            if not isinstance(branch, dict):
                continue
            wit = [bytes.fromhex(h) for h in branch.get("witness", [])]
            for wi, item in enumerate(wit):
                total_wit_items += 1
                if not item:
                    continue
                b = item[0]
                if 0 <= b <= 222:
                    if len(item) == s64(b):
                        s64_hits.append((idx, outcome, wi, len(item), b, 255 - b, comment))
                    if len(item) == s64(b) + 1:
                        s64_plus1_hits.append((idx, outcome, wi, len(item), b, 255 - b, comment))

            eff = wit[:-1] if (len(wit) >= 2 and wit[-1] and wit[-1][0] == 0x50) else wit
            if len(eff) < 2:
                continue
            ctrl, leaf_script, stack = eff[-1], eff[-2], eff[:-2]
            leaf_ver = (ctrl[0] & 0xFE) if ctrl else None
            ops = parse_script_pushes(leaf_script)
            has_48 = any(k == "PUSH" and sz == 48 for k, sz in ops) or any(len(x) == 48 for x in stack)
            has_cs = any(k == "OP" and op in (0xAC, 0xAD, 0xBA) for k, op in ops)
            if leaf_ver == 0xC2 and has_48 and has_cs:
                if err == "Invalid SHRINCS signature size":
                    size_err_rows.append(
                        (idx, outcome, [(wi, len(x), x[0] if x else None) for wi, x in enumerate(stack)], comment)
                    )
                for wi, x in enumerate(stack):
                    if len(x) >= 500 and x[0] <= 222:
                        deep_48_rows.append(
                            (idx, outcome, wi, len(x), x[0], 255 - x[0], s32(x[0]), s64(x[0]), comment, err)
                        )

    print(f"=== {label}: rows={len(data)}, witness_items={total_wit_items} ===")
    print(f"  items at D in 33..255 with len == S64: {len(s64_hits)}")
    print(f"  items at D in 33..255 with len == S64+1: {len(s64_plus1_hits)}")
    print(f"  48B-key 0xc2 rows with item >=500B at D in 33..255 ({len(deep_48_rows)}):")
    for r in deep_48_rows:
        print(f"    row={r[0]} {r[1]} w[{r[2]}] len={r[3]} b={r[4]} D={r[5]} S32={r[6]} S64={r[7]} | {r[8]} | err={r[9]!r}")
    print(f"  48B-key 0xc2 rows with 'Invalid SHRINCS signature size' ({len(size_err_rows)}):")
    for r in size_err_rows:
        print(f"    row={r[0]} {r[1]} stack={r[2]} | {r[3]}")


def scan_unit_vectors(path: str):
    vecs = json.load(open(path, encoding="utf-8"))
    deep_rows = []
    depths_33_62 = []
    for i, v in enumerate(vecs):
        sig = bytes.fromhex(v["sig"])
        if not sig or sig[0] == 255:
            continue
        depth = 255 - sig[0]
        if 33 <= depth <= 62:
            depths_33_62.append((i, v["valid"], depth, len(sig)))
        if v["valid"] and depth >= 40:
            deep_rows.append((i, sig[0], depth, len(sig), len(sig) + 4, s64(sig[0])))
    print(f"=== shrincs_vectors.json: rows={len(vecs)} ===")
    print(f"  any rows (valid or invalid) at depths 33..62: {len(depths_33_62)}")
    print(f"  valid rows matched by leaf_index_of_four_bytes (depth>=40): {len(deep_rows)}")
    for r in deep_rows:
        print(f"    row={r[0]} b={r[1]} D={r[2]} len={r[3]} widened={r[4]} S64={r[5]} exact={r[4] == r[5]}")


def check_malformed_input_sweep():
    sizes = set()
    sz = 0
    while sz <= 5777 + 20:
        sizes.add(sz)
        sz += 1 if sz < 700 else 13
    print("=== malformed_input sweep ===")
    for ind in (0x00, 0x01, 0x7F, 0xBF, 0xC0, 0xFD, 0xFE, 0xFF):
        d = None if ind == 255 else 255 - ind
        print(f"  ind=0x{ind:02x} D={d} hit_S32={s32(ind) in sizes} hit_S64={s64(ind) in sizes} hit_S64+1={(s64(ind)+1) in sizes}")


def main():
    if len(sys.argv) != 4:
        print(__doc__, file=sys.stderr)
        sys.exit(2)
    regimes = {}
    for d in range(1, 256):
        b = 255 - d
        regimes.setdefault(s64(b) - s32(b), []).append(d)
    print("=== S64 - S32 regimes ===")
    for diff, ds in sorted(regimes.items()):
        print(f"  +{diff}: D={min(ds)}..{max(ds)} (count={len(ds)})")
    scan_script_vectors(sys.argv[1], "bip-tapscript-c2/test-vectors.json")
    scan_script_vectors(sys.argv[2], "src/test/data/pq_script_assets.json")
    scan_unit_vectors(sys.argv[3])
    check_malformed_input_sweep()


if __name__ == "__main__":
    main()
