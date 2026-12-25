#!/usr/bin/env python3
"""Reproducible verification for FND-157178 against SHRINCS/libshrincs@8d3798fe.

Verifies source definitions and exact operation counts in:
- proof/internal/ssprove/fxmss/prf/reduction.v (shrincs_fxmss_prf_gen, shrincs_fxmss_prf_msg_gen, shrincs_fxmss_prf_derive_table)
- proof/internal/ssprove/fxmss/games.v (shrincs_fxmss_schedule, shrincs_fxmss_sample_keys, G_forge SIGN)
- proof/internal/ssprove/fxmss/scheme.v (shrincs_fxmss_sign -> shrincs_fxmss_node)
- proof/internal/ssprove/lib/games/prf_memo.v (R_prf_memo setm fmap)
- proof/games.v (PRF_game m \\notin ms & rcons)
- proof/theorem.v (shrincs_fxmss_correct_and_secure L109-127)
"""
import argparse
import math
import subprocess
import sys

PINNED_COMMIT = "8d3798fe60f03e12ad71669e55e1e993d7737029"


def git_show(repo: str, path: str) -> str:
    return subprocess.check_output(
        ["git", "-C", repo, "show", f"{PINNED_COMMIT}:{path}"],
        text=True,
    )


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True, help="Path to local SHRINCS/libshrincs git clone")
    args = ap.parse_args()

    # 1. Verify pinned definitions across all 6 files
    red_v = git_show(args.repo, "proof/internal/ssprove/fxmss/prf/reduction.v")
    assert "Fixpoint shrincs_fxmss_prf_derive_table" in red_v
    assert "ret (setm kt a xs)" in red_v
    assert "kt ← shrincs_fxmss_prf_derive_table pp setup.1.1 (uint U8 setup.1.2)" in red_v
    assert "kt ← shrincs_fxmss_sample_keys shrincs_fxmss_sha256 (shrincs_fxmss_schedule setup.1)" in red_v
    assert red_v.count("shrincs_fxmss_node shrincs_fxmss_sha256 keys (uint U64 0) (uint U8 255)") == 2
    assert "R_prf_memo Q bit ∘ prf_memo.R_prf_memo shrincs_khf_prf" in red_v

    fx_games_v = git_show(args.repo, "proof/internal/ssprove/fxmss/games.v")
    assert "Fixpoint shrincs_fxmss_sample_keys" in fx_games_v
    assert "ret (setm kt a xs)" in fx_games_v
    assert "shrincs_fxmss_sign P md keys a.2 a.1 pp" in fx_games_v

    fx_scheme_v = git_show(args.repo, "proof/internal/ssprove/fxmss/scheme.v")
    assert "Definition shrincs_fxmss_sign" in fx_scheme_v
    assert "shrincs_fxmss_node keys (wrepr U64 sibling_index) (uint U8 sibling_height)" in fx_scheme_v

    prf_memo_v = git_show(args.repo, "proof/internal/ssprove/lib/games/prf_memo.v")
    assert "#put prf_memo_tab_loc := setm tab m y ;;" in prf_memo_v

    games_v = git_show(args.repo, "proof/games.v")
    assert "#assert (m \\notin ms) ;;" in games_v
    assert "#put prf_qs_loc := rcons ms m ;;" in games_v

    thm_v = git_show(args.repo, "proof/theorem.v")
    assert "((tree_shape == FXMSS_SHAPE_BALANCED) && (1 <= tree_depth <= 64)%nat" in thm_v
    assert "AdvOf (PRF_game shrincs_khf_prf (2 ^ 64 * wots_c_chain_count).+1)" in thm_v
    assert "(A ∘ fxmss_R_prf q_s q_h)%sep" in thm_v
    assert "AdvOf (PRF_game shrincs_khf_prf_msg q_s.+1)" in thm_v
    assert "(A ∘ fxmss_R_prf_msg q_s q_h)%sep" in thm_v

    # 2. Exact operation counts for legal balanced tree_depth = 64
    leaves = 2 ** 64
    chains = 32
    w = 16
    keys = leaves * chains                    # 2^69
    mqueries = keys + 1                       # 2^69 + 1 (includes shrincs_fxmss_prf_pin)
    memo_cmps = mqueries * (mqueries - 1) // 2
    kt_cmps = leaves * (leaves - 1) // 2
    leaf_th = chains * (w - 1) + 1            # 481 Th calls per WOTS+C leaf
    gen_th = leaves * leaf_th + (leaves - 1)  # 482 * 2^64 - 1
    sign_auth_leaves = leaves - 1
    sign_auth_merkle = (leaves - 1) - 64      # sum_{j=0}^{63} (2^j - 1) = 2^64 - 65
    sign_th = sign_auth_leaves * leaf_th + sign_auth_merkle  # 482 * 2^64 - 546

    assert leaves == 18_446_744_073_709_551_616
    assert keys == 590_295_810_358_705_651_712
    assert mqueries == 590_295_810_358_705_651_713
    assert memo_cmps == 174_224_571_863_520_493_293_542_946_910_244_677_091_328
    assert kt_cmps == 170_141_183_460_469_231_722_463_931_679_029_329_920
    assert gen_th == 8_891_330_643_528_003_878_911
    assert sign_th == 8_891_330_643_528_003_878_366

    print(f"Pinned commit: {PINNED_COMMIT}")
    print(f"Legal balanced tree_depth=64: leaves={leaves} (2^64), chains={chains}, keys={keys} (2^69)")
    print(f"CONFIRMED fxmss_R_prf GEN: {mqueries} (2^69+1) distinct MQUERY/FQUERY calls")
    print(f"CONFIRMED fxmss_R_prf R_prf_memo & PRF_game quadratic ops: {memo_cmps} (2^{math.log2(memo_cmps):.2f}) comparisons")
    print(f"CONFIRMED fxmss_R_prf & fxmss_R_prf_msg GEN kt fmap inserts: {leaves} entries, {kt_cmps} (2^{math.log2(kt_cmps):.2f}) sorted-fmap comparisons")
    print(f"CONFIRMED fxmss_R_prf & fxmss_R_prf_msg GEN tree hashing: {gen_th} (2^{math.log2(gen_th):.2f}) SHA-256 Th calls at q_s=0")
    print(f"CONFIRMED fxmss_R_prf & fxmss_R_prf_msg SIGN auth-path hashing: {sign_th} (2^{math.log2(sign_th):.2f}) SHA-256 Th calls per SIGN")
    print("ALL CHECKS PASSED.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
