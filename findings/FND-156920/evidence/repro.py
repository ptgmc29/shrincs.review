#!/usr/bin/env python3
"""Verify stateful FXMSS KAT coverage gaps in SHRINCS/libshrincs at 8d3798fe (PIN-R4-libshrincs-full).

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

    fkat = read_pinned(args.repo, "test/spec/vectors/fxmss.kat")
    fgen = read_pinned(args.repo, "test/spec/gen_fxmss_vectors.py")
    awk = read_pinned(args.repo, "test/spec/kat_to_v.awk")
    spec = read_pinned(args.repo, "proof/spec.v")
    schemes = read_pinned(args.repo, "proof/schemes.v")

    blocks = [b for b in fkat.strip().split("\n\n") if "function = " in b]
    fn_counts = Counter()
    sf_verify = []
    sf_sign = []
    for b in blocks:
        fn = re.search(r"^function = (.+)$", b, re.M).group(1)
        fn_counts[fn] += 1
        lbl = re.search(r"^# (.+)$", b, re.M).group(1)
        if fn == "shrincs_sf_verify":
            sig = re.search(r"^signature = (.*)$", b, re.M).group(1)
            ctx = re.search(r"^ctx = (.*)$", b, re.M).group(1)
            out = re.search(r"^output = (.*)$", b, re.M).group(1)
            sf_verify.append((lbl, sig, ctx, out))
        elif fn == "shrincs_sf_sign":
            ctx = re.search(r"^ctx = (.*)$", b, re.M).group(1)
            out = re.search(r"^output = (.*)$", b, re.M).group(1)
            sf_sign.append((lbl, ctx, out))

    print(f"Pinned commit: {PINNED_COMMIT}")
    print(f"fxmss.kat total cases: {len(blocks)}")
    print(f"fxmss.kat function counts: {dict(sorted(fn_counts.items()))}")

    # 1. Verify shrincs_sf_verify lacks all shrincs_sf_parse envelope rejections & ctx>255 & R/sl_root/message tamper
    assert len(sf_verify) == 6
    indicators = [sig[:2] for _, sig, _, _ in sf_verify]
    assert "ff" not in indicators, "Expected no 0xff stateless indicator test in fxmss.kat"
    assert all(sig != "empty" for _, sig, _, _ in sf_verify), "Expected no empty signature test"
    # Verify every shrincs_sf_verify signature has exact valid length for its leaf_height (no short/long/OOB leaf_index test)
    for lbl, sig, ctx, out in sf_verify:
        raw = bytes.fromhex(sig)
        h = raw[0]
        depth = 255 - h
        idx_sz = (min(depth, 64) + 7) // 8
        expected_len = 17 + idx_sz + 2 + 512 + depth * 16
        assert len(raw) == expected_len, f"{lbl}: unexpected len {len(raw)} != {expected_len}"
        idx = int.from_bytes(raw[17:17 + idx_sz], "big")
        assert idx < (1 << min(64, depth)), f"{lbl}: unexpected OOB leaf_index"
    print("CONFIRMED shrincs_sf_verify (6 cases): 0 empty-sig, 0 stateless-0xff, 0 short/long-length, and 0 out-of-range leaf_index envelope rejection cases")

    # Verify 0 ctx > 255 verify rejections, 0 accepting non-empty ctx, 0 R/sl_root/message/pk_seed/sf_root tampers
    ctx_gt_255_verify = [c for c in sf_verify if c[2] != "empty" and len(c[2]) // 2 > 255]
    accepting_nonempty_ctx = [c for c in sf_verify if c[3] == "1" and c[2] != "empty"]
    assert len(ctx_gt_255_verify) == 0
    assert len(accepting_nonempty_ctx) == 0
    for forbidden in ("flipped R", "partner", "sl_root", "wrong message", "pk_seed", "sf_root"):
        assert not any(forbidden in lbl.lower() for lbl, _, _, _ in sf_verify)
    print("CONFIRMED shrincs_sf_verify: 0 ctx > 255 rejections (only shrincs_sf_sign #023 tests ctx > 255), 0 accepting non-empty ctx, 0 R/sl_root/message/pubkey tamper checks")

    # 2. Verify missing dispatch clauses in kat_to_v.awk
    awk_handlers = set(re.findall(r'f == "([a-zA-Z0-9_]+)"', awk))
    missing = [fn for fn in ("fxmss_node", "fxmss_sign", "fxmss_pubkey_from_sig", "shrincs_sf_keygen", "shrincs_sf_sign_transition") if fn not in awk_handlers]
    assert missing == ["fxmss_node", "fxmss_sign", "fxmss_pubkey_from_sig", "shrincs_sf_keygen", "shrincs_sf_sign_transition"]
    print(f"CONFIRMED kat_to_v.awk missing stateful dispatch handlers: {missing}")

    # 3. Confirm spec/schemes definitions exist
    assert "Definition shrincs_sf_parse" in spec
    assert "Definition shrincs_sf_verify" in spec
    assert "Definition fxmss_sf_message_valid" in schemes
    assert "Definition shrincs_sf_sign_transition" in schemes
    print("CONFIRMED proof/spec.v and proof/schemes.v definitions verified.")
    print("ALL CHECKS PASSED.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
