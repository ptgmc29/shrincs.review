#!/usr/bin/env python3
"""Verify omitted COMMIT protocol-abort guards on HGw and zero Pr_code fail lemmas in
proof/internal/ssprove/wots/guard/hybrids.v against wots/hop/ud.v, wots/guard/public.v,
and lib/guard/kots.v on SHRINCS/libshrincs @ 8d3798fe60f03e12ad71669e55e1e993d7737029.
"""
import hashlib
import pathlib
import re
import sys

def git_blob_sha1(path: pathlib.Path) -> str:
    data = path.read_bytes()
    header = f"blob {len(data)}\0".encode()
    return hashlib.sha1(header + data).hexdigest()

def extract_lemmas(text: str):
    return re.findall(r"^(?:Lemma|Theorem)\s+([A-Za-z0-9_']+)", text, re.M)

def main() -> None:
    root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/hunt/libshrincs-full")
    files = {
        "hybrids": ("proof/internal/ssprove/wots/guard/hybrids.v", "f321f2d12d4f8d30dfdd6e61fe09bf7663581cf3"),
        "ud": ("proof/internal/ssprove/wots/hop/ud.v", "487c22a3981b13addc74747f2767709c0dc7a477"),
        "public": ("proof/internal/ssprove/wots/guard/public.v", "0007a49e2a9b0e7d97a2ce9ee103ebe6c2c6114f"),
        "kots": ("proof/internal/ssprove/lib/guard/kots.v", "3ed1585f77bddb64f9a3ba88e00718162416b3ee"),
    }
    texts = {}
    for key, (rel, expected_blob) in files.items():
        p = root / rel
        actual = git_blob_sha1(p)
        assert actual == expected_blob, f"{rel}: blob {actual} != {expected_blob}"
        texts[key] = p.read_text()
        print(f"BLOB OK {actual}  {rel}")

    # 1. Verify HGw COMMIT #assert gates in wots/hop/ud.v
    ud_match = re.search(r"Definition HGw\b.*?\n  \]\.", texts["ud"], re.S)
    assert ud_match, "HGw definition not found"
    hgw_body = ud_match.group(0)
    assert "#assert ~~ (isSome pko)" in hgw_body
    assert "#assert (isSome ((find_counter P) pp m))" in hgw_body
    print("\nHGw COMMIT contains both #assert gates: ~~ (isSome pko) and isSome (find_counter P pp m)")

    # 2. Check per-family guard matrix in wots/guard/hybrids.v
    hyb = texts["hybrids"]
    hyb_lemmas = extract_lemmas(hyb)
    families = ["sampledkey", "uniformchains", "keyed", "ud_hybrid", "grind", "compress", "chain"]
    print(f"\nwots/guard/hybrids.v total lemmas: {len(hyb_lemmas)}")
    for fam in families:
        fam_lemmas = [l for l in hyb_lemmas if l.startswith(fam + "_")]
        print(f"  {fam:15s}: {fam_lemmas}")
    ud_lemmas = [l for l in hyb_lemmas if l.startswith("ud_hybrid_")]
    assert ud_lemmas == ["ud_hybrid_forge_no_setup"], f"Unexpected ud_hybrid lemmas: {ud_lemmas}"

    # 3. Verify Pr_code fail counts across wots/guard/hybrids.v vs public.v and lib/guard/kots.v
    pr_fail_hyb = len(re.findall(r"Pr_code\s+fail", hyb))
    adv_hyb = len(re.findall(r"AdvOf", hyb))
    pr_fail_pub = len(re.findall(r"Pr_code\s+fail", texts["public"]))
    pr_fail_kots = len(re.findall(r"Pr_code\s+fail", texts["kots"]))
    print(f"\nhybrids.v: AdvOf={adv_hyb}, Pr_code fail={pr_fail_hyb}")
    print(f"wots/guard/public.v: Pr_code fail={pr_fail_pub} ({extract_lemmas(texts['public'])})")
    print(f"lib/guard/kots.v: Pr_code fail={pr_fail_kots} ({extract_lemmas(texts['kots'])})")
    assert pr_fail_hyb == 0
    assert adv_hyb == 19
    assert pr_fail_pub >= 1 and pr_fail_kots >= 1
    print("\nALL ASSERTIONS PASSED.")

if __name__ == "__main__":
    main()
