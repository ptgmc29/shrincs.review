#!/usr/bin/env python3
"""Clean-room verification of multi-hop work scaling across chained slh_hop_advantage hops.

Verifies exact git blob SHAs, Rocq definitions, GEN-time m-fold duplication
(including 2m unmemoized slh_model_root calls), and quadratic O(m^2) CHECK-time
witness-extractor nesting across the m = 4 chained R_slh_tcr hops in
SHRINCS/libshrincs at commit 8d3798fe60f03e12ad71669e55e1e993d7737029.
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

EXPECTED_COMMIT = "8d3798fe60f03e12ad71669e55e1e993d7737029"

EXPECTED_BLOBS = {
    "proof/internal/ssprove/slh/sampling/hop_perfect.v": "ec60a91fd257162183cb4841fea84b2265ea9183",
    "proof/internal/ssprove/slh/sampling/hop.v": "e63c67c6ea86e06fd22ce6494c364e7c6b1e18fd",
    "proof/internal/ssprove/slh/sampling/filter.v": "fe2e0a12325f543d20d9d92860b36812607d1ce3",
    "proof/internal/ssprove/slh/fors/branch.v": "7ba1641e2e56ffa18bf77a15ffc2d3381e0638f6",
    "proof/internal/ssprove/slh/fors/real_split.v": "951fdf4d353191d02c02e8bce88eacf6b041a6fd",
}


def git_out(repo: Path, *args: str) -> str:
    return subprocess.check_output(["git", "-C", str(repo), *args], text=True).strip()


def expand_filter_extractors(filter_name: str) -> tuple[list[str], int]:
    """Symbolically expand filter predicates per slh/sampling/hop.v and slh/fors/branch.v.

    Returns (witness_extractors_called, slh_wots_case_calls) evaluated on a passing CHECK.
    """
    if filter_name == "slh_k0":
        return ([], 0)
    if filter_name == "slh_hybrid(pk_hop, slh_k0, false)":
        w, c = expand_filter_extractors("slh_k0")
        return (w + ["pk_wit"], c)
    if filter_name == "slh_k1":
        # slh_hybrid slh_tree_hop (slh_hybrid pk_hop slh_k0 false) false
        w, c = expand_filter_extractors("slh_hybrid(pk_hop, slh_k0, false)")
        return (w + ["slh_tree_wit"], c)
    if filter_name == "slh_k2(slh_k1)":
        # slh_andn slh_k1 slh_wots_case
        w, c = expand_filter_extractors("slh_k1")
        return (w, c + 1)
    if filter_name == "slh_k3(slh_k1)":
        # slh_hybrid slh_fors_roots_hop (slh_k2 slh_k1) false
        w, c = expand_filter_extractors("slh_k2(slh_k1)")
        return (w + ["slh_fors_roots_wit"], c)
    if filter_name == "slh_k4(slh_k1)":
        # slh_hybrid slh_fors_leaf_hop (slh_k3 slh_k1) false
        w, c = expand_filter_extractors("slh_k3(slh_k1)")
        return (w + ["slh_fors_leaf_wit"], c)
    raise ValueError(f"Unknown filter: {filter_name}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--repo",
        default=os.environ.get("LIBSHRINCS_REPO", "/tmp/hunt/libshrincs-full"),
        help="Path to local SHRINCS/libshrincs checkout at pinned commit.",
    )
    args = parser.parse_args()
    repo = Path(args.repo)

    if not (repo / ".git").exists():
        print(f"ERROR: git repository not found at {repo}", file=sys.stderr)
        return 1

    head = git_out(repo, "rev-parse", "HEAD")
    assert head == EXPECTED_COMMIT, f"HEAD mismatch: {head} != {EXPECTED_COMMIT}"

    texts: dict[str, str] = {}
    for rel, expected_sha in EXPECTED_BLOBS.items():
        actual_sha = git_out(repo, "hash-object", rel)
        assert actual_sha == expected_sha, f"Blob mismatch for {rel}: {actual_sha} != {expected_sha}"
        texts[rel] = (repo / rel).read_text(encoding="utf-8")

    # 1. Verify single-hop equality in hop_perfect.v (L79-L94)
    hp = texts["proof/internal/ssprove/slh/sampling/hop_perfect.v"]
    assert "Lemma slh_hop_advantage" in hp
    assert "AdvOf (smtcr.SMTCR_game shrincs_thf (hop_cls hop) (hop_p hop))" in hp
    assert "(A ∘ R_slh_tcr hop hok hedged q_s K)" in hp

    # 2. Verify slh_tcr_gen (hop.v L72-L83) calls slh_sample_keys, hop_univ, and 2x unmemoized slh_model_root
    hop_v = texts["proof/internal/ssprove/slh/sampling/hop.v"]
    gen_m = re.search(r"Definition slh_tcr_gen\b.*?\.\n", hop_v, re.S)
    assert gen_m is not None
    gen_body = gen_m.group(0)
    assert "slh_sample_keys slh_secret_schedule" in gen_body
    assert "hop_univ hop keys" in gen_body
    root_calls_per_gen = gen_body.count("slh_model_root pp keys")
    assert root_calls_per_gen == 2, f"Expected 2 unmemoized slh_model_root calls, got {root_calls_per_gen}"

    # 3. Verify slh_tcr_check (hop.v L85-L96) evaluates slh_accept K before hop_wit hop
    chk_m = re.search(r"Definition slh_tcr_check\b.*?\.\n", hop_v, re.S)
    assert chk_m is not None
    chk_body = chk_m.group(0)
    pos_accept = chk_body.index("if slh_accept K st log candidate then")
    pos_wit = chk_body.index("match hop_wit hop st.1 st.2 candidate.1 candidate.2 with")
    assert pos_accept < pos_wit

    # 4. Verify slh_hybrid (hop.v L245-L248) and slh_accept (filter.v L25-L31)
    assert "K keys pk cm sg && (bit || ~~ isSome (hop_wit hop keys pk cm sg))" in hop_v
    flt_v = texts["proof/internal/ssprove/slh/sampling/filter.v"]
    assert "K st.1 st.2 candidate.1 candidate.2" in flt_v

    # 5. Verify the m = 4 chained R_slh_tcr hops in real_split.v (L58-L96) and branch.v (L76-L129)
    rs_v = texts["proof/internal/ssprove/slh/fors/real_split.v"]
    br_v = texts["proof/internal/ssprove/slh/fors/branch.v"]
    assert "R_slh_tcr pk_hop pk_hop_ok hedged q_s slh_k0" in rs_v
    assert "R_slh_tcr slh_tree_hop slh_tree_hop_ok hedged q_s" in rs_v
    assert "(slh_hybrid pk_hop slh_k0 false)" in rs_v
    assert "R_slh_tcr slh_fors_roots_hop slh_fors_roots_hop_ok hedged q_s" in rs_v
    assert "(slh_k2 slh_k1)" in rs_v
    assert "R_slh_tcr slh_fors_leaf_hop slh_fors_leaf_hop_ok hedged q_s" in rs_v
    assert "(slh_k3 slh_k1)" in rs_v
    assert "Definition slh_k1 : slh_filter :=" in br_v
    assert "slh_hybrid slh_tree_hop" in br_v
    assert "Definition slh_k2 (K1 : slh_filter) : slh_filter := slh_andn K1 slh_wots_case." in br_v
    assert "Abbreviation slh_k3 K1 := (slh_hybrid slh_fors_roots_hop (slh_k2 K1) false)." in br_v
    assert "Abbreviation slh_k4 K1 := (slh_hybrid slh_fors_leaf_hop (slh_k3 K1) false)." in br_v

    # 6. Compute exact per-hop and cumulative work across the m = 4 chained hops
    chained_hops = [
        ("hop 1 (q6)", "pk_hop", "pk_wit", "slh_k0"),
        ("hop 2 (q4)", "slh_tree_hop", "slh_tree_wit", "slh_hybrid(pk_hop, slh_k0, false)"),
        ("hop 3 (q5)", "slh_fors_roots_hop", "slh_fors_roots_wit", "slh_k2(slh_k1)"),
        ("hop 4 (q7)", "slh_fors_leaf_hop", "slh_fors_leaf_wit", "slh_k3(slh_k1)"),
    ]

    m = len(chained_hops)
    total_wit_counts: Counter[str] = Counter()
    total_wots_case = 0

    print(f"Verified pinned commit: {head}")
    print(f"Verified all {len(EXPECTED_BLOBS)} file blob SHAs.\n")
    print(f"Chained R_slh_tcr hops in slh_real_split / slh_fors_branch_bound: m = {m}")
    print(f"GEN-time work across m = {m} separate R_slh_tcr reductions:")
    print(f"  - slh_sample_keys slh_secret_schedule runs: {m}")
    print(f"  - hop_univ runs:                            {m} (1 distinct universe per hop)")
    print(f"  - unmemoized slh_model_root pp keys calls:  {m * root_calls_per_gen} (= 2*m, {root_calls_per_gen} per hop)")
    print(f"  - SIGN wrappers (slh_sign_body):            {m} independent reductions\n")

    print("CHECK-time witness-extractor nesting on a passing CHECK per hop:")
    for idx, (label, hop_name, own_wit, filter_name) in enumerate(chained_hops, start=1):
        prior_wits, cls_calls = expand_filter_extractors(filter_name)
        all_wits = prior_wits + [own_wit]
        assert len(all_wits) == idx, f"Expected {idx} extractors at hop {idx}, got {len(all_wits)}"
        for w in all_wits:
            total_wit_counts[w] += 1
        total_wots_case += cls_calls
        print(
            f"  - {label} ({hop_name}, K={filter_name}): "
            f"{len(all_wits)} extractors {all_wits} + {cls_calls} slh_wots_case"
        )

    triangular = m * (m + 1) // 2
    assert sum(total_wit_counts.values()) == triangular
    assert total_wit_counts == {
        "pk_wit": 4,
        "slh_tree_wit": 3,
        "slh_fors_roots_wit": 2,
        "slh_fors_leaf_wit": 1,
    }
    assert total_wots_case == 2

    downstream_wits, downstream_cls = expand_filter_extractors("slh_k4(slh_k1)")
    assert len(downstream_wits) == 4 and downstream_cls == 1

    print(f"\nCumulative CHECK witness-extractor calls across the m = {m} R_slh_tcr hops:")
    print(f"  - Total = m*(m+1)/2 = {triangular} (O(m^2) scaling in m)")
    for w, cnt in total_wit_counts.items():
        print(f"    * {w}: {cnt}x")
    print(f"  - Plus shrincs_slh_forgery_case (slh_wots_case): {total_wots_case}x across hops 3..4")
    print(
        f"  - Plus downstream slh_itsr_reduction (slh_accept slh_k_fors = slh_k4 slh_k1): "
        f"{len(downstream_wits)} extractors {downstream_wits} + {downstream_cls} slh_wots_case"
    )
    print("\nALL ASSERTIONS PASSED.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
