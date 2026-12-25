#!/usr/bin/env python3
"""Verify exact Th / oracle-query counts for Wave 4E SSProve reductions
on PIN-R4-libshrincs-full (SHRINCS/libshrincs @ 8d3798fe60f03e12ad71669e55e1e993d7737029).

Covers three reductions:
  1. shrincs_R_fors_roots (slh/fors/roots_hop.v, slh/sampling/hop.v)
  2. shrincs_R_fors_dspr & shrincs_R_fors_open_tcr (slh/fors/sim*.v)
  3. fxmss_R_prf & fxmss_R_prf_msg (fxmss/prf/reduction.v)
"""
from math import log2

# --- Spec & model parameters (proof/spec.v, proof/schemes.v, slh/params.v) ---
SLH_CHAIN_COUNT = 35
SLH_CHAIN_BASE = 16
SLH_XMSS_HEIGHT = 9
SLH_LAYER_COUNT = 5
SLH_FORS_HEIGHT = 13
SLH_FORS_COUNT = 10

SLH_WOTS_COUNT = sum(
    2 ** (SLH_XMSS_HEIGHT * (SLH_LAYER_COUNT - layer))
    for layer in range(SLH_LAYER_COUNT)
)
SLH_FORS_INSTANCES = 2 ** 36 * 2 ** SLH_XMSS_HEIGHT          # 2^45
SLH_FORS_SPAN = SLH_FORS_COUNT * 2 ** SLH_FORS_HEIGHT        # 10 * 2^13 = 81,920
SLH_FORS_SECRET_COUNT = SLH_FORS_INSTANCES * SLH_FORS_SPAN   # 10 * 2^58

WOTS_C_CHAIN_COUNT = 32   # ceildiv(128, 4)
WOTS_C_W = 16             # 2^4 -> 15 steps per chain
FXMSS_BALANCED_MAX_DEPTH = 64
FXMSS_BALANCED_LEAVES = 2 ** FXMSS_BALANCED_MAX_DEPTH

# Per-primitive Th call counts
WOTS_TW_PK_TH = SLH_CHAIN_COUNT * (SLH_CHAIN_BASE - 1) + 1   # 35 * 15 + 1 = 526
WOTS_C_PK_TH = WOTS_C_CHAIN_COUNT * (WOTS_C_W - 1) + 1       # 32 * 15 + 1 = 481
XMSS_TREE_TH = (2 ** SLH_XMSS_HEIGHT) * WOTS_TW_PK_TH + (2 ** SLH_XMSS_HEIGHT - 1)


def main() -> None:
    print("PIN-R4-libshrincs-full @ 8d3798fe60f03e12ad71669e55e1e993d7737029")
    print()

    # 1. shrincs_R_fors_roots
    fors_leaves = SLH_FORS_COUNT * 2 ** SLH_FORS_HEIGHT
    fors_inner = SLH_FORS_COUNT * (2 ** SLH_FORS_HEIGHT - 1)
    roots_gen_tquery = SLH_FORS_INSTANCES
    roots_gen_companion = SLH_FORS_INSTANCES * (fors_leaves + fors_inner)
    roots_gen_univ_total = roots_gen_companion + roots_gen_tquery
    roots_gen_model_root_x2 = 2 * XMSS_TREE_TH

    # slh_fors_roots_wit (roots_hop.v:71-84)
    roots_wit_rec_companion = SLH_FORS_COUNT * (1 + SLH_FORS_HEIGHT)
    roots_wit_hon_companion = fors_leaves + fors_inner
    roots_wit_exact_target_th = 2  # direct hashes on rec and hon at slh_fors_roots_tweak a
    roots_wit_total_th = roots_wit_rec_companion + roots_wit_hon_companion + roots_wit_exact_target_th

    assert roots_gen_tquery == 2 ** 45
    assert fors_leaves == 81_920 and fors_inner == 81_910
    assert roots_wit_rec_companion == 140
    assert roots_wit_hon_companion == 163_830
    assert roots_wit_total_th == 163_972
    assert XMSS_TREE_TH == 269_823 and roots_gen_model_root_x2 == 539_646

    print("[1] shrincs_R_fors_roots (roots_hop.v, sampling/hop.v)")
    print(f"  GEN hop_univ TQUERY (SL_FORS_ROOTS): {roots_gen_tquery:,} (2^{log2(roots_gen_tquery):.4f})")
    print(f"  GEN hop_univ companion Th:           {roots_gen_companion:,} (2^{log2(roots_gen_companion):.4f})")
    print(f"  GEN hop_univ total Th:               {roots_gen_univ_total:,} (2^{log2(roots_gen_univ_total):.4f})")
    print(f"  GEN slh_model_root x2 (post-reveal): {roots_gen_model_root_x2:,} (2 x {XMSS_TREE_TH:,})")
    print(f"  CHECK slh_fors_roots_wit rec comp.:  {roots_wit_rec_companion:,}")
    print(f"  CHECK slh_fors_roots_wit hon comp.:  {roots_wit_hon_companion:,} ({fors_leaves:,} leaves + {fors_inner:,} inner)")
    print(f"  CHECK slh_fors_roots_wit target Th:  {roots_wit_exact_target_th} (rec + redundant hon at SL_FORS_ROOTS)")
    print(f"  CHECK slh_fors_roots_wit total Th:   {roots_wit_total_th:,}")
    print()

    # 2. shrincs_R_fors_dspr & shrincs_R_fors_open_tcr
    sim_gen_oquery = SLH_FORS_SECRET_COUNT
    sim_gen_wots_samples = SLH_WOTS_COUNT * SLH_CHAIN_COUNT
    sim_gen_model_root_x2 = 2 * XMSS_TREE_TH

    # Per-SIGN in slh_sim_sign (sim_sign.v:108-117):
    # - slh_sim_fors_sign: shrincs_slh_auth(H=13) x 10 trees
    #     leaf reads from ys = 10 * (2^13 - 1) = 81,910 (0 leaf Th calls)
    #     inner Th calls     = 10 * (2^13 - 1 - 13) = 81,780
    # - shrincs_slh_fors_recover: 10 leaf Th calls (covered in FND-033921) + 130 inner + 1 root = 131 non-leaf Th
    # - shrincs_slh_hypertree_sign (5 layers):
    #     xmss_auth per layer = (2^9 - 1) * 526 + (2^9 - 1 - 9) = 269,288
    #     5 layers auth       = 1,346,440
    #     4 lower-layer shrincs_slh_xmss_recover calls = 4 * (35 * 15 / 2 avg .. 525 max + 1 + 9)
    sim_sign_fors_leaf_reads = SLH_FORS_COUNT * (2 ** SLH_FORS_HEIGHT - 1)
    sim_sign_fors_inner_th = SLH_FORS_COUNT * (2 ** SLH_FORS_HEIGHT - 1 - SLH_FORS_HEIGHT)
    sim_sign_fors_recover_nonleaf = SLH_FORS_COUNT * SLH_FORS_HEIGHT + 1
    sim_sign_xmss_auth_layer = (2 ** SLH_XMSS_HEIGHT - 1) * WOTS_TW_PK_TH + (2 ** SLH_XMSS_HEIGHT - 1 - SLH_XMSS_HEIGHT)
    sim_sign_ht_auth_th = SLH_LAYER_COUNT * sim_sign_xmss_auth_layer
    sim_sign_lower_recover_steps = (SLH_LAYER_COUNT - 1) * (1 + SLH_XMSS_HEIGHT)  # 4 * 10 = 40 (excl. WOTS chain steps)
    sim_sign_total_det_th = (
        sim_sign_fors_inner_th + sim_sign_fors_recover_nonleaf + sim_sign_ht_auth_th + sim_sign_lower_recover_steps
    )
    qs_40 = 2 ** 40

    assert sim_gen_oquery == 10 * 2 ** 58
    assert sim_sign_fors_leaf_reads == 81_910
    assert sim_sign_fors_inner_th == 81_780
    assert sim_sign_fors_recover_nonleaf == 131
    assert sim_sign_xmss_auth_layer == 269_288
    assert sim_sign_ht_auth_th == 1_346_440

    print("[2] shrincs_R_fors_dspr & shrincs_R_fors_open_tcr (sim*.v)")
    print(f"  GEN fors_oquery_body OQUERY/Th:      {sim_gen_oquery:,} (2^{log2(sim_gen_oquery):.4f})")
    print(f"  GEN sim_gen_tail WOTS key samples:   {sim_gen_wots_samples:,} (2^{log2(sim_gen_wots_samples):.4f})")
    print(f"  GEN sim_gen_tail slh_model_root x2:  {sim_gen_model_root_x2:,} (2 x {XMSS_TREE_TH:,})")
    print(f"  SIGN slh_sim_fors_sign leaf reads:   {sim_sign_fors_leaf_reads:,} (from ys)")
    print(f"  SIGN slh_sim_fors_sign inner Th:     {sim_sign_fors_inner_th:,} (vs {SLH_FORS_COUNT * SLH_FORS_HEIGHT} minimal path nodes)")
    print(f"  SIGN fors_recover non-leaf Th:       {sim_sign_fors_recover_nonleaf:,} (excl. 10 leaves in FND-033921)")
    print(f"  SIGN hypertree xmss_auth Th (5x):    {sim_sign_ht_auth_th:,}")
    print(f"  SIGN lower-layer recover pk+merkle:  {sim_sign_lower_recover_steps} (excl. WOTS chain steps)")
    print(f"  SIGN fixed-cost Th (incl XMSS WOTS):      {sim_sign_total_det_th:,}")
    print(f"  At q_s=2^40, fors_auth_inner only:   2^{log2(qs_40 * sim_sign_fors_inner_th):.4f}")
    print(f"  At q_s=2^40, ht_auth only:           2^{log2(qs_40 * sim_sign_ht_auth_th):.4f}")
    print()

    # 3. fxmss_R_prf & fxmss_R_prf_msg (balanced depth 64)
    fxmss_prf_chain_queries = FXMSS_BALANCED_LEAVES * WOTS_C_CHAIN_COUNT  # 2^69
    fxmss_prf_total_queries = fxmss_prf_chain_queries + 1                 # +1 pin (FND-039724)
    fxmss_tree_inner = FXMSS_BALANCED_LEAVES - 1
    fxmss_tree_total_th = FXMSS_BALANCED_LEAVES * WOTS_C_PK_TH + fxmss_tree_inner  # 482 * 2^64 - 1

    assert WOTS_C_PK_TH == 481
    assert fxmss_prf_chain_queries == 2 ** 69
    assert fxmss_tree_total_th == 482 * 2 ** 64 - 1

    print("[3] fxmss_R_prf & fxmss_R_prf_msg (fxmss/prf/reduction.v, balanced d=64)")
    print(f"  GEN fxmss_R_prf MQUERY (excl pin):   {fxmss_prf_chain_queries:,} (2^{log2(fxmss_prf_chain_queries):.4f})")
    print(f"  GEN fxmss_R_prf MQUERY (incl pin):   {fxmss_prf_total_queries:,}")
    print(f"  GEN fxmss_R_prf_msg key samples:     {fxmss_prf_chain_queries:,} (2^{log2(fxmss_prf_chain_queries):.4f})")
    print(f"  GEN WOTS+C leaf pubkey Th:           {WOTS_C_PK_TH} (32x15 + 1)")
    print(f"  GEN shrincs_fxmss_node total Th:     {fxmss_tree_total_th:,} = 482*2^64 - 1 (2^{log2(fxmss_tree_total_th):.4f})")
    print("  (Independent of q_s; identical cost even at q_s = 0.)")
    print()
    print("ALL CHECKS PASSED.")


if __name__ == "__main__":
    main()
