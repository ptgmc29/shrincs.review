#!/usr/bin/env python3
"""Verify vector-coverage gaps in SHRINCS/libshrincs at 8d3798fe (PIN-R4-libshrincs-full).

Checks committed test/spec/vectors/shrincs.kat, test/spec/gen_shrincs_vectors.py,
test/spec/kat_to_v.awk, and proof/theorem.v at commit 8d3798fe60f03e12ad71669e55e1e993d7737029.

Usage:
    python3 repro.py --repo /path/to/libshrincs
"""
import argparse
import re
import subprocess
import sys
from collections import Counter

PINNED_COMMIT = "8d3798fe60f03e12ad71669e55e1e993d7737029"


def read_pinned(repo: str, relpath: str) -> str:
    return subprocess.check_output(
        ["git", "-C", repo, "show", f"{PINNED_COMMIT}:{relpath}"],
        text=True,
    )


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True, help="Path to local SHRINCS/libshrincs git clone")
    args = ap.parse_args()

    kat = read_pinned(args.repo, "test/spec/vectors/shrincs.kat")
    gen = read_pinned(args.repo, "test/spec/gen_shrincs_vectors.py")
    awk = read_pinned(args.repo, "test/spec/kat_to_v.awk")
    thm = read_pinned(args.repo, "proof/theorem.v")

    # 1. Parse all cases in test/spec/vectors/shrincs.kat
    blocks = [b for b in kat.strip().split("\n\n") if "function = " in b]
    fn_counts = Counter()
    verify_cases = []
    for b in blocks:
        fn = re.search(r"^function = (.+)$", b, re.M).group(1)
        fn_counts[fn] += 1
        lbl = re.search(r"^# (\d+:.+)$", b, re.M)
        ctx = re.search(r"^ctx = (.*)$", b, re.M)
        out = re.search(r"^output = (.*)$", b, re.M)
        if fn in ("shrincs_verify", "slh_dsa_verify"):
            verify_cases.append((lbl.group(1) if lbl else "?", fn, ctx.group(1) if ctx else None, out.group(1) if out else None))

    print(f"Pinned commit: {PINNED_COMMIT}")
    print(f"shrincs.kat total cases: {len(blocks)}")
    print(f"shrincs.kat function counts: {dict(sorted(fn_counts.items()))}")

    # Assert zero signing / keygen / hypertree / xmss_node cases in shrincs.kat
    absent_fns = ["shrincs_keygen", "shrincs_sign", "slh_dsa_sign", "hypertree_sign", "hypertree_verify", "fors_sign", "xmss_sign", "xmss_node"]
    for fn in absent_fns:
        assert fn_counts[fn] == 0, f"Expected 0 cases for {fn}, found {fn_counts[fn]}"
    print(f"CONFIRMED absent functions in shrincs.kat (0 cases each): {absent_fns}")

    # Assert zero stateless cryptographic tamper vectors & zero accepting non-empty ctx
    stateless_tamper_labels = [
        "stateless: wrong context",
        "stateless: flipped R",
        "stateless: wrong partner root",
        "stateless: flipped FORS",
        "stateless: flipped hypertree",
        "SLH-DSA: wrong context",
        "SLH-DSA: flipped R",
        "SLH-DSA: flipped FORS",
        "SLH-DSA: flipped hypertree",
    ]
    all_labels = [lbl for lbl, _, _, _ in verify_cases]
    for dropped in stateless_tamper_labels:
        assert not any(dropped in lbl for lbl in all_labels), f"Unexpectedly present: {dropped}"
    print(f"CONFIRMED dropped stateless/SLH-DSA tamper cases ({len(stateless_tamper_labels)}): {stateless_tamper_labels}")

    accepting_nonempty_ctx = [c for c in verify_cases if c[3] == "1" and c[2] not in (None, "", "empty")]
    oversized_ctx = [c for c in verify_cases if c[2] not in (None, "", "empty") and len(c[2]) > 510]
    assert len(accepting_nonempty_ctx) == 0, f"Unexpected accepting non-empty ctx: {accepting_nonempty_ctx}"
    assert len(oversized_ctx) == 0, f"Unexpected ctx>255 case: {oversized_ctx}"
    print(f"CONFIRMED accepting non-empty ctx cases in shrincs.kat: {len(accepting_nonempty_ctx)} (of {len(verify_cases)} verify cases)")
    print(f"CONFIRMED ctx > 255 verify rejection cases in shrincs.kat: {len(oversized_ctx)}")

    # 2. Verify costly filter in gen_shrincs_vectors.py lines 92-113
    gen_lines = gen.splitlines()
    costly_block = "\n".join(gen_lines[91:113])
    assert 'costly = function in {"shrincs_keygen", "shrincs_sign", "fors_sign", "xmss_sign", "xmss_node"}' in costly_block
    assert 'label != "SLH-DSA: wrong message"' in costly_block
    assert 'label != "stateless: wrong message"' in costly_block
    assert '"stateless signature with context and explicit randomness"' in costly_block
    assert '"SLH-DSA with context and explicit randomness"' in costly_block
    print("CONFIRMED gen_shrincs_vectors.py L92-L113 costly filter drops all listed categories under default include_slow=False")

    # 3. Verify missing dispatch handlers in kat_to_v.awk lines 106-182
    awk_handlers = set(re.findall(r'f == "([a-zA-Z0-9_]+)"', awk))
    missing_handlers = [fn for fn in ("slh_dsa_sign", "hypertree_sign", "hypertree_verify") if fn not in awk_handlers]
    assert missing_handlers == ["slh_dsa_sign", "hypertree_sign", "hypertree_verify"]
    print(f"CONFIRMED kat_to_v.awk missing dispatch handlers: {missing_handlers}")

    # 4. Verify proof/theorem.v scope boundary (shrincs_correct_and_secure vs shrincs_full_correct_and_secure)
    assert "Theorem shrincs_correct_and_secure :" in thm
    assert "Theorem shrincs_full_correct_and_secure :" in thm
    assert "it asserts no C implementation." in thm
    print("CONFIRMED proof/theorem.v boundary: shrincs_correct_and_secure covers single-leaf WOTS+C only; spec-to-reference conformance relies on shrincs.kat")
    print("ALL CHECKS PASSED.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
