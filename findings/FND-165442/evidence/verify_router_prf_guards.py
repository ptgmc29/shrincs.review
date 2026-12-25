#!/usr/bin/env python3
"""Verify omitted GEN, HASH, SIGN, and FORGE protocol-abort guard lemmas in
proof/internal/ssprove/shrincs/guard/{router_stateless,prf}.v against
shrincs/router/stateless.v, shrincs/prf/experiment.v, and sibling control
shrincs/guard/router_stateful.v on SHRINCS/libshrincs @ 8d3798fe60f03e12ad71669e55e1e993d7737029.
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
        "guard_stateless": ("proof/internal/ssprove/shrincs/guard/router_stateless.v", "c0e789e80a6c3c6e4749b91b71620ced1c4ff765"),
        "router_stateless": ("proof/internal/ssprove/shrincs/router/stateless.v", "dc00c6fac81aca9cb1528c0230d117e4ca80794c"),
        "guard_stateful": ("proof/internal/ssprove/shrincs/guard/router_stateful.v", "9ed1f68997a2dc29bd8b55bbd64f426d01ab3117"),
        "guard_prf": ("proof/internal/ssprove/shrincs/guard/prf.v", "e0008712953cd0df8582f19c9c81eb45270c522d"),
        "prf_experiment": ("proof/internal/ssprove/shrincs/prf/experiment.v", "14d918a931142f9795e8067d701b13949d881ca1"),
    }
    texts = {}
    for key, (rel, expected_blob) in files.items():
        p = root / rel
        actual = git_blob_sha1(p)
        assert actual == expected_blob, f"{rel}: blob {actual} != {expected_blob}"
        texts[key] = p.read_text()
        print(f"BLOB OK {actual}  {rel}")

    # 1. Verify active #assert gates in router/stateless.v
    rs = texts["router_stateless"]
    assert "#assert shrincs_setup_valid sp" in rs
    assert "#assert ~~ isSome st" in rs
    assert "#assert ~~ done" in rs
    assert "#assert count < q_s" in rs

    # 2. Compare router_stateless.v vs sibling control router_stateful.v
    sl_lemmas = extract_lemmas(texts["guard_stateless"])
    sf_lemmas = extract_lemmas(texts["guard_stateful"])
    print(f"\nrouter_stateful.v lemmas ({len(sf_lemmas)}): {sf_lemmas}")
    print(f"router_stateless.v lemmas ({len(sl_lemmas)}): {sl_lemmas}")

    sf_suffixes = {l.removeprefix("shrincs_stateful_") for l in sf_lemmas}
    sl_suffixes = {l.removeprefix("shrincs_stateless_") for l in sl_lemmas}
    missing_in_stateless = sorted(sf_suffixes - sl_suffixes)
    print(f"Omitted in router_stateless.v (proved in router_stateful.v): {missing_in_stateless}")
    for req in ("gen_after_forge", "hash_after_forge", "sign_invalid"):
        assert req in missing_in_stateless

    # 3. Verify active #assert gates in prf/experiment.v and omissions in guard/prf.v
    pe = texts["prf_experiment"]
    assert "#assert shrincs_setup_valid sp" in pe
    assert "#assert ~~ isSome st" in pe
    assert "#assert ~~ done" in pe
    assert "#assert count < q_s" in pe

    prf_text = texts["guard_prf"]
    prf_lemmas = extract_lemmas(prf_text)
    print(f"\nprf.v lemmas ({len(prf_lemmas)}): {prf_lemmas}")
    assert not any("gen_invalid" in l for l in prf_lemmas), "gen_invalid unexpectedly present"
    assert not any("gen_after_forge" in l for l in prf_lemmas), "gen_after_forge unexpectedly present"
    # Check HASH Pr_code fail lemmas in guard/prf.v
    hash_pr_fail = [
        m.group(1)
        for m in re.finditer(r"(?:Lemma|Theorem)\s+([A-Za-z0-9_']+).*?(?=Qed\.|Defined\.)", prf_text, re.S)
        if "hash" in m.group(1).lower() and "Pr_code fail" in m.group(0)
    ]
    print(f"HASH Pr_code fail lemmas in guard/prf.v: {hash_pr_fail}")
    assert hash_pr_fail == []

    # Check keyed / sampledkey AdvOf asymmetry vs post_prf
    post_prf_adv = [l for l in prf_lemmas if l.startswith("shrincs_post_prf_") and l.endswith("_only")]
    keyed_adv = [l for l in prf_lemmas if l.startswith("shrincs_keyed_") and l.endswith("_only")]
    sampled_adv = [l for l in prf_lemmas if l.startswith("shrincs_sampledkey_") and l.endswith("_only")]
    forge_adv = [l for l in prf_lemmas if "forge" in l.lower() and "AdvOf" in re.search(rf"(?:Lemma|Theorem)\s+{re.escape(l)}.*?(?:Qed\.|Defined\.)", prf_text, re.S).group(0)]
    print(f"post_prf *_only AdvOf: {post_prf_adv}")
    print(f"keyed *_only AdvOf: {keyed_adv}")
    print(f"sampledkey *_only AdvOf: {sampled_adv}")
    print(f"FORGE AdvOf lemmas in guard/prf.v: {forge_adv}")
    assert len(post_prf_adv) == 3
    assert keyed_adv == ["shrincs_keyed_gen_only"]
    assert sampled_adv == ["shrincs_sampledkey_gen_only"]
    assert forge_adv == []
    print("\nALL ASSERTIONS PASSED.")

if __name__ == "__main__":
    main()
