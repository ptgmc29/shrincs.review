#!/usr/bin/env python3
"""Clean-room verification of shrincs_prf_stateless_signature -> shrincs_slh_reindex_table
quadratic fmap costs across 22 top-level reductions in shrincs_full_correct_and_secure.

Verifies against SHRINCS/libshrincs commit 8d3798fe60f03e12ad71669e55e1e993d7737029:
  1. Exact schedule sizes W, M_wots, M_fors, M_sl and actual keys used by slh_model_sign.
  2. Strict CBV getm_def lower bound >= M_sl * (M_sl + 1) / 2 per stateless SIGN
     (exact on shrincs_R_stateful where |st.1| = M_sl), crossing 2^128 at q_s = 82
     (or q_s = 81 including the GEN call) and reaching 2^161.645091 at q_s = 2^40.
  3. Lazy call-by-need (CBN) forced setm_def spine comparisons when shrincs_slh_hypertree_sign
     demands top-layer leaf key (4, 0, 5, 511, 34, 0), crossing 2^128 at q_s = 95,497
     and reaching 2^151.456847 at q_s = 2^40.
  4. Executable miniature thunked call-by-need + strict CBV simulator of extructures
     fmap.v (getm_def / setm_def) confirming exact agreement with both closed-form formulas.
"""

from __future__ import annotations

import math

# Full SHRINCS stateless SLH-DSA parameters (proof/internal/ssprove/shrincs/prf/model.v:86-89)
D_LAYERS = 5
H_PRIME = 9
LEAVES_PER_TREE = 1 << H_PRIME       # 512
WOTS_CHAINS = 35
FORS_K = 10
FORS_A = 13
FORS_SECRETS_PER_LEAF = FORS_K * (1 << FORS_A)  # 10 * 2^13 = 81,920
LAYER_TREES = [(0, 1 << 36), (1, 1 << 27), (2, 1 << 18), (3, 1 << 9), (4, 1 << 0)]


def log2_exact(n: int) -> float:
    return math.log2(n) if n > 0 else float("-inf")


def cbn_setm_closed_form(
    layer_trees: list[tuple[int, int]],
    leaves_per_tree: int,
    wots_chains: int,
    fors_trees: int,
    fors_leaves: int,
    fors_secrets: int,
) -> tuple[int, int]:
    """Exact (setm_lt, setm_eq) comparisons forced when right-folding
    shrincs_slh_table_addresses into an extructures sorted-list fmap under
    lexicographic tuple Ord (layer, tree, tag, keypair, x, y).

    Schedule order in shrincs_slh_table_addresses:
      [layer 0 WOTS (tag=5), layer 1..D-1 WOTS (tag=5), layer 0 FORS (tag=6)]
    Right-fold inserts in reverse order:
      Phase 1: FORS (0, t, 6, kp, 0, y) in descending (t, kp, y) -> each new key
               is strictly < current head (0 eq, 1 lt per insertion after first).
      Phase 2: Upper-layer WOTS (l>=1, t, 5, kp, x, 0) in descending (l, t, kp, x).
               Every upper-layer key is strictly > all M_fors keys (layer l >= 1 > 0),
               and strictly < previously inserted upper-layer keys (inserted descending),
               so each upper-layer key scans past all M_fors FORS entries (M_fors lt+eq)
               plus 1 lt against the first upper-layer key already inserted (except first).
      Phase 3: Layer-0 WOTS (0, t, 5, kp, x, 0) in descending (t, kp, x).
               In lexicographic order on (0, t, tag, kp, x, y), (0, t, 5, ...) sits
               strictly AFTER all FORS entries (0, t', 6, ...) with t' < t (count = t * F_tree),
               and strictly BEFORE all entries with tree >= t (including previously inserted
               layer-0 WOTS with same t & larger (kp,x), and FORS with tree == t since 5 < 6).
               Thus each insertion scans past t * F_tree FORS entries (each taking 1 lt + 1 eq)
               and stops on the first entry with tree >= t (1 lt, 0 eq).
    """
    f_per_tree = fors_leaves * fors_secrets
    m_fors = fors_trees * f_per_tree
    w_per_tree = leaves_per_tree * wots_chains

    t0 = dict(layer_trees)[0]
    m_wots_upper = sum(nt * w_per_tree for l, nt in layer_trees if l >= 1)

    # Phase 1: FORS descending into empty map
    lt_1 = max(0, m_fors - 1)
    eq_1 = 0

    # Phase 2: Upper-layer WOTS descending after FORS
    # First upper key hits end of FORS list: m_fors (lt + eq), 0 trailing lt.
    # Subsequent (m_wots_upper - 1) keys scan m_fors FORS keys (lt + eq) + 1 lt against previous upper head.
    if m_wots_upper > 0:
        lt_2 = m_wots_upper * m_fors + (m_wots_upper - 1)
        eq_2 = m_wots_upper * m_fors
    else:
        lt_2 = eq_2 = 0

    # Phase 3: Layer-0 WOTS descending after FORS + upper WOTS
    # For each tree t in 0..t0-1, w_per_tree keys each scan t * f_per_tree FORS keys (lt + eq)
    # and perform 1 terminating lt against the first key with tree >= t (which always exists
    # since m_fors > 0 and tree t has FORS keys with tag 6 > 5).
    sum_t = t0 * (t0 - 1) // 2
    lt_3 = w_per_tree * (f_per_tree * sum_t + t0)
    eq_3 = w_per_tree * (f_per_tree * sum_t)

    return lt_1 + lt_2 + lt_3, eq_1 + eq_2 + eq_3


def simulate_miniature(
    layer_trees: list[tuple[int, int]],
    leaves_per_tree: int,
    wots_chains: int,
    fors_trees: int,
    fors_leaves: int,
    fors_secrets: int,
) -> dict[str, int]:
    """Executable miniature simulation of extructures fmap.v getm_def and setm_def."""
    # Build exact shrincs_slh_table_addresses schedule order
    sched = []
    for l, nt in layer_trees:
        for t in range(nt):
            for kp in range(leaves_per_tree):
                for x in range(wots_chains):
                    sched.append((l, t, 5, kp, x, 0))
    for t in range(fors_trees):
        for kp in range(fors_leaves):
            for y in range(fors_secrets):
                sched.append((0, t, 6, kp, 0, y))

    # Build sorted tab with exactly the same M_sl entries (exact shrincs_R_stateful case)
    tab = sorted(sched)
    assert len(tab) == len(sched) == len(set(sched))

    def getm_def_count(s: list, k) -> int:
        cmps = 0
        for item in s:
            cmps += 1
            if item == k:
                return cmps
        return cmps

    # Simulate right-fold shrincs_slh_reindex_table using extructures setm_def:
    # Fixpoint setm_def s k v :=
    #   if s is (k', v') :: s' then
    #     if Ord.lt k k' then (k, v) :: s
    #     else if k == k' then (k, v) :: s'
    #     else (k', v') :: setm_def s' k v
    #   else [:: (k, v)].
    cbv_getm_cmps = 0
    setm_lt = 0
    setm_eq = 0
    acc: list[tuple[tuple, object]] = []

    for a in reversed(sched):
        # CBV evaluates getm tab before calling setm
        cbv_getm_cmps += getm_def_count(tab, a)
        # setm_def linear scan on sorted list acc
        inserted = False
        new_acc = []
        for idx, (kp_item, val) in enumerate(acc):
            setm_lt += 1
            if a < kp_item:
                new_acc.append((a, None))
                new_acc.extend(acc[idx:])
                inserted = True
                break
            setm_eq += 1
            if a == kp_item:
                new_acc.append((a, None))
                new_acc.extend(acc[idx + 1 :])
                inserted = True
                break
            new_acc.append((kp_item, val))
        if not inserted:
            new_acc.append((a, None))
        acc = new_acc

    # Verify the top-layer last WOTS key is indeed the very last element of sorted acc
    max_layer = max(l for l, _ in layer_trees)
    top_last = (max_layer, 0, 5, leaves_per_tree - 1, wots_chains - 1, 0)
    assert acc[-1][0] == top_last, (acc[-1][0], top_last)

    return {
        "m_sl": len(sched),
        "cbv_getm_cmps": cbv_getm_cmps,
        "setm_lt": setm_lt,
        "setm_eq": setm_eq,
        "setm_total": setm_lt + setm_eq,
    }


def main() -> None:
    print("=== 1. Exact SHRINCS stateless schedule sizes (8d3798fe) ===")
    w_count = sum(nt * LEAVES_PER_TREE for _, nt in LAYER_TREES)
    m_wots = w_count * WOTS_CHAINS
    m_fors = (1 << 36) * LEAVES_PER_TREE * FORS_SECRETS_PER_LEAF
    m_sl = m_wots + m_fors
    used_keys = FORS_SECRETS_PER_LEAF + D_LAYERS * LEAVES_PER_TREE * WOTS_CHAINS

    assert w_count == 35_253_226_045_952
    assert m_wots == 1_233_862_911_608_320
    assert m_fors == 2_882_303_761_517_117_440
    assert m_sl == 2_883_537_624_428_725_760
    assert used_keys == 171_520

    print(f"  W (slh_wots_count)   = {w_count:,} (2^{log2_exact(w_count):.6f})")
    print(f"  M_wots               = {m_wots:,} (2^{log2_exact(m_wots):.6f})")
    print(f"  M_fors               = {m_fors:,} (2^{log2_exact(m_fors):.6f})")
    print(f"  M_sl (reindex size)  = {m_sl:,} (2^{log2_exact(m_sl):.6f})")
    print(f"  Actual keys/SIGN     = {used_keys:,} (waste factor {m_sl / used_keys:.3e} = 2^{log2_exact(m_sl / used_keys):.3f})")

    print("\n=== 2. Strict CBV getm_def lower bound per stateless SIGN ===")
    cbv_per_sign = m_sl * (m_sl + 1) // 2
    assert cbv_per_sign == 4_157_394_615_748_029_548_871_665_940_858_151_680
    thresh_sign_only = ((1 << 128) + cbv_per_sign - 1) // cbv_per_sign
    assert thresh_sign_only == 82
    assert 81 * cbv_per_sign < (1 << 128) < 82 * cbv_per_sign
    cbv_q82 = 82 * cbv_per_sign
    cbv_q128 = 128 * cbv_per_sign
    cbv_q2_40 = (1 << 40) * cbv_per_sign
    print(f"  Per stateless SIGN   = {cbv_per_sign} (2^{log2_exact(cbv_per_sign):.6f})")
    print(f"  Exact 2^128 crossing = q_s >= {thresh_sign_only} SIGN calls (or q_s >= {thresh_sign_only - 1} incl. GEN)")
    print(f"  At q_s = 82          = {cbv_q82} (2^{log2_exact(cbv_q82):.6f}, {cbv_q82 / (1 << 128):.4f}x 2^128)")
    print(f"  At q_s = 128         = {cbv_q128} (2^{log2_exact(cbv_q128):.6f}, {cbv_q128 / (1 << 128):.4f}x 2^128)")
    print(f"  At q_s = 2^40        = {cbv_q2_40} (2^{log2_exact(cbv_q2_40):.6f}, {cbv_q2_40 / (1 << 128):.3e}x 2^128)")

    print("\n=== 3. Lazy call-by-need (CBN) forced setm_def spine comparisons ===")
    lt_cbn, eq_cbn = cbn_setm_closed_form(
        LAYER_TREES, LEAVES_PER_TREE, WOTS_CHAINS, 1 << 36, LEAVES_PER_TREE, FORS_SECRETS_PER_LEAF
    )
    tot_cbn = lt_cbn + eq_cbn
    assert lt_cbn == 1_781_656_870_979_779_604_792_407_290_037_758
    assert eq_cbn == 1_781_656_870_979_776_721_254_782_861_312_000
    assert tot_cbn == 3_563_313_741_959_556_326_047_190_151_349_758
    thresh_cbn_tot = ((1 << 128) + tot_cbn - 1) // tot_cbn
    thresh_cbn_lt = ((1 << 128) + lt_cbn - 1) // lt_cbn
    assert thresh_cbn_tot == 95_497
    assert thresh_cbn_lt == 190_993
    cbn_q2_40 = (1 << 40) * tot_cbn
    print(f"  Forced setm_lt/SIGN  = {lt_cbn} (2^{log2_exact(lt_cbn):.6f})")
    print(f"  Forced setm_eq/SIGN  = {eq_cbn} (2^{log2_exact(eq_cbn):.6f})")
    print(f"  Total setm_def/SIGN  = {tot_cbn} (2^{log2_exact(tot_cbn):.6f})")
    print(f"  Exact 2^128 crossing = q_s >= {thresh_cbn_tot:,} (2^{log2_exact(thresh_cbn_tot):.2f}; or {thresh_cbn_lt:,} Ord.lt alone)")
    print(f"  At q_s = 2^40        = {cbn_q2_40} (2^{log2_exact(cbn_q2_40):.6f}, {cbn_q2_40 / (1 << 128):.3e}x 2^128)")

    print("\n=== 4. Miniature executable simulations vs closed-form formulas ===")
    configs = [
        ([(0, 2), (1, 1)], 2, 3, 2, 2, 2),
        ([(0, 4), (1, 2), (2, 1)], 2, 2, 4, 2, 3),
        ([(0, 3), (1, 2), (2, 1)], 3, 2, 3, 3, 2),
    ]
    for lt_cfg, lpt, wc, ft, fl, fs in configs:
        sim = simulate_miniature(lt_cfg, lpt, wc, ft, fl, fs)
        pred_cbv = sim["m_sl"] * (sim["m_sl"] + 1) // 2
        pred_lt, pred_eq = cbn_setm_closed_form(lt_cfg, lpt, wc, ft, fl, fs)
        assert sim["cbv_getm_cmps"] == pred_cbv, (sim, pred_cbv)
        assert sim["setm_lt"] == pred_lt, (sim, pred_lt)
        assert sim["setm_eq"] == pred_eq, (sim, pred_eq)
        print(
            f"  cfg={lt_cfg} M_sl={sim['m_sl']:3d}: "
            f"CBV getm={sim['cbv_getm_cmps']} == {pred_cbv} | "
            f"CBN setm_lt={sim['setm_lt']} == {pred_lt}, setm_eq={sim['setm_eq']} == {pred_eq}"
        )

    print("\nALL ASSERTIONS PASSED.")


if __name__ == "__main__":
    main()
