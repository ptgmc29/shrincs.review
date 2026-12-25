#!/usr/bin/env python3
"""Verify vector coverage gaps in libshrincs-full test/spec/vectors/shrincs.kat.

Usage: python3 verify_shrincs_kat_gap.py /path/to/libshrincs-full
"""
import collections
import pathlib
import re
import sys


def parse_kat(path: pathlib.Path):
    text = path.read_text()
    blocks = re.split(r"\n\s*\n", text.strip())
    cases = []
    for block in blocks:
        lines = block.splitlines()
        label = next((l for l in lines if l.startswith("# ") and ":" in l), "")
        fields = {}
        for line in lines:
            if " = " in line and not line.startswith("#"):
                key, value = line.split(" = ", 1)
                fields[key] = value
        if "function" in fields:
            cases.append((label, fields))
    return cases


def main():
    repo = pathlib.Path(sys.argv[1])
    kat_dir = repo / "test/spec/vectors"
    all_counts = {}
    for name in ("wots_c.kat", "fxmss.kat", "shrincs.kat"):
        cases = parse_kat(kat_dir / name)
        counts = collections.Counter(f["function"] for _, f in cases)
        all_counts[name] = counts
        print(f"{name}: {len(cases)} cases")
        for fn, cnt in counts.items():
            print(f"  {fn}: {cnt}")

    gen_src = (repo / "test/spec/gen_shrincs_vectors.py").read_text()
    generated_calls = sorted(set(re.findall(r'\b(?:case|record)\([^,]+,\s*"([a-z0-9_]+)"', gen_src)))
    committed_shrincs = set(all_counts["shrincs.kat"].keys())
    committed_all = set().union(*(c.keys() for c in all_counts.values()))

    print("\nFunctions constructed in gen_shrincs_vectors.py but absent from shrincs.kat:")
    for fn in generated_calls:
        if fn not in committed_shrincs:
            in_other = " (also absent from wots_c.kat and fxmss.kat)" if fn not in committed_all else ""
            print(f"  - {fn}{in_other}")

    shrincs_cases = parse_kat(kat_dir / "shrincs.kat")
    print("\nshrincs.kat verify cases:")
    stateless_pos_nonempty_ctx = 0
    for label, f in shrincs_cases:
        fn = f["function"]
        if fn in ("shrincs_verify", "slh_dsa_verify"):
            sig = f.get("signature", "")
            siglen = 0 if sig == "empty" else len(sig) // 2
            ind = sig[:2] if siglen else "-"
            ctx = f.get("ctx", "")
            out = f.get("output", "")
            reuse = f.get("slh_dsa_case", "-")
            if out == "1" and ctx != "empty" and (fn == "slh_dsa_verify" or ind == "ff"):
                stateless_pos_nonempty_ctx += 1
            print(f"  {label} | fn={fn} | len={siglen} | ind={ind} | ctx={ctx} | out={out} | slh_dsa_case={reuse}")
    print(f"\nPositive stateless verify cases with nonempty ctx: {stateless_pos_nonempty_ctx}")


if __name__ == "__main__":
    main()
