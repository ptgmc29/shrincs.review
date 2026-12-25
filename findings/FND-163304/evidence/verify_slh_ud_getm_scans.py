#!/usr/bin/env python3
"""
Exact verification of sorted-fmap linear-scan (getm keys) complexity in
ud_root, slh_ud_model_sign (shrincs_slh_fors_sign + ud_hypertree_sign / ud_auth),
and ptl across all 18 stateless WOTS+TW reductions in SHRINCS/libshrincs at commit
8d3798fe60f03e12ad71669e55e1e993d7737029 (PIN-R4-libshrincs-full).

Validates every closed-form formula to 0 error against a live brute-force
LinearFmap.getm simulation on scaled-down parameters (L=3, h=2, C=3, F=2x2^2),
then computes exact arbitrary-precision integer counts at SHRINCS parameters.
"""

import json
import math
import sys


class LinearFmap:
    """Faithful MathComp/extructures chMap lookup: ascending sorted association list.
    Looking up an existing key at 0-based sorted position p performs p + 1 comparisons.
    """

    def __init__(self, keys):
        self._sorted = sorted(keys)
        self._pos = {k: i for i, k in enumerate(self._sorted)}
        self.lookups = 0
        self.comps = 0

    def getm(self, key):
        self.lookups += 1
        idx = self._pos[key]
        self.comps += idx + 1
        return idx


def build_keys_map(L, h, C_chains, F_cnt, F_h, m_ov):
    """Build exact shrincs_slh_secret_table key set for hybrid/final map with m_ov override blocks (1..m_ov)."""
    E = 1 << h
    F_tot = F_cnt * (1 << F_h)
    keys = []
    # WOTS PRF keys (tag = 5)
    for l in range(L):
        for t in range(1 << (h * (L - l - 1))):
            for k in range(E):
                for i in range(C_chains):
                    keys.append((l, t, 5, k, i, 0))
    # FORS PRF keys (tag = 6)
    for t in range(1 << (h * (L - 1))):
        for k in range(E):
            for idx in range(F_tot):
                keys.append((0, t, 6, k, 0, idx))
    # Override keys (tag = 7, pos = 1..m_ov)
    for pos in range(1, m_ov + 1):
        for l in range(L):
            for t in range(1 << (h * (L - l - 1))):
                for k in range(E):
                    for i in range(C_chains):
                        keys.append((l, t, 7, k, i, pos))
    return LinearFmap(keys)


def sim_fors_public(fmap, t, k, F_tot):
    for idx in range(F_tot):
        fmap.getm((0, t, 6, k, 0, idx))


def sim_ud_leaf(fmap, l, t, k, C_chains):
    for i in range(C_chains):
        fmap.getm((l, t, 5, k, i, 0))


def sim_ud_msg(fmap, l, idx, E, C_chains, F_tot):
    if l == 0:
        sim_fors_public(fmap, idx // E, idx % E, F_tot)
    else:
        sim_ud_xnode(fmap, l - 1, idx, E, C_chains, F_tot)


def sim_ud_xnode(fmap, l, t, E, C_chains, F_tot):
    for p in range(E):
        sim_ud_msg(fmap, l, t * E + p, E, C_chains, F_tot)
        sim_ud_leaf(fmap, l, t, p, C_chains)


def sim_ud_root(fmap, L, E, C_chains, F_tot):
    sim_ud_xnode(fmap, L - 1, 0, E, C_chains, F_tot)


def sim_ud_model_sign(fmap, L, h, C_chains, F_tot, ti, li):
    """Simulate slh_ud_model_sign (slh/ud/games.v:51-61) deterministic getm calls:
      - shrincs_slh_fors_sign on (0, ti, li): 10 trees * (1 secret + (2^h_f - 1) sibling leaves) = F_tot getm calls
      - ud_hypertree_sign -> ud_layers_sign across layers 0..L-1:
          for each layer l: ud_wots_sign on (l, t_l, p_l) [C_chains ud_secret calls]
          + ud_auth on all E - 1 sibling leaves p != p_l [each calls ud_msg l + ud_leaf]
    """
    E = 1 << h
    # shrincs_slh_fors_sign visits every leaf of every FORS tree at (0, ti, li) exactly once
    sim_fors_public(fmap, ti, li, F_tot)
    idx = ti * E + li
    for l in range(L):
        t_l = idx // E
        p_l = idx % E
        # ud_wots_sign on (l, t_l, p_l)
        sim_ud_leaf(fmap, l, t_l, p_l, C_chains)
        # ud_auth visits all E - 1 sibling leaves in tree (l, t_l)
        for p in range(E):
            if p != p_l:
                sim_ud_msg(fmap, l, t_l * E + p, E, C_chains, F_tot)
                sim_ud_leaf(fmap, l, t_l, p, C_chains)
        idx = t_l


def sim_ptl(fmap, L, h, C_chains, F_tot):
    """Simulate ptl (slh/ud/pwit.v:64-67): for every key k=(l, t, p) in pvis L 0,
    evaluates ud_msg l (t * E + p).
    """
    E = 1 << h
    for l in range(L):
        for t in range(1 << (h * (L - l - 1))):
            for p in range(E):
                sim_ud_msg(fmap, l, t * E + p, E, C_chains, F_tot)


def closed_form_pass_getm(L, h, C_chains, F_cnt, F_h, m_ov):
    """Exact closed-form sorted-position getm comparison counts for one full pass
    over all FORS secrets (tag 6) and all WOTS secrets (tag 5) in a map with
    m_ov override blocks (tag 7, pos = 1..m_ov).

    Sorted order is lexicographic on (layer, tree, tag, keypair, x, y).
    - Layer 0 has T0 = E^(L-1) trees. Each tree t in 0..T0-1 holds a contiguous block of size
      B0 = E * (C_chains + F_tot + m_ov * C_chains):
        1. WOTS (tag 5): E * C_chains keys at offsets [0 .. EC - 1]
        2. FORS (tag 6): E * F_tot keys at offsets [EC .. EC + EF - 1]
        3. Overrides (tag 7): m_ov * E * C_chains keys at offsets [EC + EF .. B0 - 1]
      So for tree t, base offset = t * B0.
    - Layer l >= 1 has T_l = E^(L-1-l) trees. Each tree t in 0..T_l-1 holds a contiguous block of size
      B_hi = E * (1 + m_ov) * C_chains:
        1. WOTS (tag 5): EC keys at offsets [0 .. EC - 1]
        2. Overrides (tag 7): m_ov * EC keys at offsets [EC .. B_hi - 1]
      Base offset for layer l is base_l = T0 * B0 + sum_{l'=1}^{l-1} T_{l'} * B_hi.
    """
    E = 1 << h
    F_tot = F_cnt * (1 << F_h)
    EC = E * C_chains
    EF = E * F_tot
    T_l = [1 << (h * (L - l - 1)) for l in range(L)]

    B0 = EC + EF + m_ov * EC
    B_hi = (1 + m_ov) * EC

    # Sum of (pos + 1) for all FORS keys (layer 0, tag 6)
    # In tree t, FORS keys occupy 1-based positions: t*B0 + EC + 1 .. t*B0 + EC + EF
    # Sum for tree t = EF * (t * B0 + EC) + EF * (EF + 1) // 2
    T0 = T_l[0]
    fors_exact_comps = (
        EF * B0 * (T0 * (T0 - 1) // 2)
        + T0 * (EF * EC + EF * (EF + 1) // 2)
    )

    # Sum of (pos + 1) for WOTS keys (tag 5) by layer l = 0..L-1
    wots_layer_comps = []
    # Layer 0: in tree t, WOTS keys occupy 1-based positions t*B0 + 1 .. t*B0 + EC
    w0 = EC * B0 * (T0 * (T0 - 1) // 2) + T0 * (EC * (EC + 1) // 2)
    wots_layer_comps.append(w0)

    cum_before = T0 * B0
    for l in range(1, L):
        Tl = T_l[l]
        wl = (
            Tl * EC * cum_before
            + EC * B_hi * (Tl * (Tl - 1) // 2)
            + Tl * (EC * (EC + 1) // 2)
        )
        wots_layer_comps.append(wl)
        cum_before += Tl * B_hi

    N_fors = T0 * EF
    order_inv_fors_lb = N_fors * (N_fors + 1) // 2

    # For ptl: FORS is visited L times; layer l WOTS is visited (L - 1 - l) times!
    ptl_fors_comps = L * fors_exact_comps
    ptl_wots_comps = sum((L - 1 - l) * wots_layer_comps[l] for l in range(L))

    return {
        "map_size": cum_before,
        "N_fors": N_fors,
        "order_inv_fors_lb": order_inv_fors_lb,
        "fors_exact_comps": fors_exact_comps,
        "wots_exact_comps": sum(wots_layer_comps),
        "pass_exact_comps": fors_exact_comps + sum(wots_layer_comps),
        "ptl_exact_comps": ptl_fors_comps + ptl_wots_comps,
        "ptl_fors_exact_comps": ptl_fors_comps,
        "ptl_wots_exact_comps": ptl_wots_comps,
    }


def main():
    # 1. Brute-force self-test on scaled-down parameters
    L, h, C_chains, F_cnt, F_h = 3, 2, 3, 2, 2
    E = 1 << h
    F_tot = F_cnt * (1 << F_h)
    for m_ov in [1, 4]:
        cf = closed_form_pass_getm(L, h, C_chains, F_cnt, F_h, m_ov)

        # ud_root
        fm_root = build_keys_map(L, h, C_chains, F_cnt, F_h, m_ov)
        sim_ud_root(fm_root, L, E, C_chains, F_tot)
        assert fm_root.comps == cf["pass_exact_comps"], (m_ov, fm_root.comps, cf["pass_exact_comps"])

        # slh_ud_model_sign at multiple (ti, li) coordinates
        for ti, li in [(0, 0), (5, 2), ((1 << (h * (L - 1))) - 1, E - 1)]:
            fm_sign = build_keys_map(L, h, C_chains, F_cnt, F_h, m_ov)
            sim_ud_model_sign(fm_sign, L, h, C_chains, F_tot, ti, li)
            assert fm_sign.comps == cf["pass_exact_comps"], (m_ov, ti, li, fm_sign.comps, cf["pass_exact_comps"])
            assert fm_sign.lookups == fm_root.lookups

        # ptl
        fm_ptl = build_keys_map(L, h, C_chains, F_cnt, F_h, m_ov)
        sim_ptl(fm_ptl, L, h, C_chains, F_tot)
        assert fm_ptl.comps == cf["ptl_exact_comps"], (m_ov, fm_ptl.comps, cf["ptl_exact_comps"])

    print(f"ALL SCALED BRUTE-FORCE SELF-TESTS PASSED WITH EXACT 0 ERROR (L={L}, h={h}, C={C_chains}, F={F_cnt}x2^{F_h}, m_ov in [1,4]).")

    # 2. Evaluate at exact SHRINCS parameters (slh/params.v:15-20, final.v:61)
    L, h, C_chains, F_cnt, F_h = 5, 9, 35, 10, 13
    cf_by_mov = {}
    for m_ov in range(1, 16):
        cf_by_mov[m_ov] = closed_form_pass_getm(L, h, C_chains, F_cnt, F_h, m_ov)

    cf_15 = cf_by_mov[15]
    cf_1 = cf_by_mov[1]
    order_inv_lb = cf_15["order_inv_fors_lb"]

    # GEN total across all 18 stateless WOTS+TW reductions (21 ud_root calls):
    # - 15 R_slh_ud legs: leg s=0..14 has m_ov = s + 1 override blocks, 1 ud_root call each
    # - 3 final-world reductions (R_slh_ud_final, R_slh_chain_pre, R_slh_chain_tcr): m_ov = 15, 2 ud_root calls each (ud_fk)
    gen_15_legs = sum(cf_by_mov[s + 1]["pass_exact_comps"] for s in range(15))
    gen_3_final = 6 * cf_15["pass_exact_comps"]
    gen_all_18 = gen_15_legs + gen_3_final
    gen_all_18_order_inv_lb = 21 * order_inv_lb

    # SIGN scaling for a single reduction at m_ov=15 (and order-invariant LB)
    q_s_40 = 1 << 40
    sign_1_exact_15 = cf_15["pass_exact_comps"]
    sign_q40_exact_15 = q_s_40 * sign_1_exact_15
    sign_q40_order_inv_lb = q_s_40 * order_inv_lb

    # CHECK ptl in R_slh_chain_tcr (m_ov = 15)
    ptl_exact_15 = cf_15["ptl_exact_comps"]
    ptl_order_inv_lb = 5 * order_inv_lb

    def fmt(n):
        return f"{n:,} (2^{math.log2(n):.4f})"

    print("\nEXACT SHRINCS PARAMETERS (8d3798fe60f03e12ad71669e55e1e993d7737029):")
    print(f"  N_fors (FORS secrets)                      = {fmt(cf_15['N_fors'])}")
    print(f"  map_size (m_ov = 1, leg s=0)               = {fmt(cf_1['map_size'])}")
    print(f"  map_size (m_ov = 15, final/pre/ptcr)       = {fmt(cf_15['map_size'])}")
    print("\n1. PER-PASS getm COMPARISONS (1 ud_root OR 1 slh_ud_model_sign):")
    print(f"  Order-invariant FORS-only LB N(N+1)/2      = {fmt(order_inv_lb)}")
    print(f"  Exact sorted-fmap (m_ov = 1, leg s=0)      = {fmt(cf_1['pass_exact_comps'])}")
    print(f"  Exact sorted-fmap (m_ov = 15, final/pre)   = {fmt(cf_15['pass_exact_comps'])}")
    print("\n2. GEN TOTAL ACROSS 18 REDUCTIONS (21 ud_root calls, q_s = 0):")
    print(f"  Order-invariant FORS-only LB (21 passes)   = {fmt(gen_all_18_order_inv_lb)}")
    print(f"  Exact sorted-fmap (15 legs, 1 each)        = {fmt(gen_15_legs)}")
    print(f"  Exact sorted-fmap (3 final/pre/ptcr, 2 ea) = {fmt(gen_3_final)}")
    print(f"  Exact sorted-fmap (all 18 combined)        = {fmt(gen_all_18)}")
    print("\n3. SIGN SCALING (single reduction, q_s = 2^40 stateless signatures):")
    print(f"  Order-invariant FORS-only LB (q_s = 2^40)  = {fmt(sign_q40_order_inv_lb)}")
    print(f"  Exact sorted-fmap (m_ov = 15, q_s = 2^40)  = {fmt(sign_q40_exact_15)}")
    print("\n4. CHECK ptl IN R_slh_chain_tcr (single CHECK, q_s = 0, 5 FORS passes):")
    print(f"  Order-invariant FORS-only LB (5 passes)    = {fmt(ptl_order_inv_lb)}")
    print(f"  Exact sorted-fmap (m_ov = 15)              = {fmt(ptl_exact_15)}")

    out = {
        "commit": "8d3798fe60f03e12ad71669e55e1e993d7737029",
        "scaled_self_test": "PASS (0 error across ud_root, slh_ud_model_sign, and ptl for m_ov in [1, 4])",
        "N_fors": cf_15["N_fors"],
        "map_size_mov_1": cf_1["map_size"],
        "map_size_mov_15": cf_15["map_size"],
        "per_pass": {
            "order_invariant_fors_lb": order_inv_lb,
            "order_invariant_fors_lb_log2": round(math.log2(order_inv_lb), 4),
            "exact_mov_1": cf_1["pass_exact_comps"],
            "exact_mov_1_log2": round(math.log2(cf_1["pass_exact_comps"]), 4),
            "exact_mov_15": cf_15["pass_exact_comps"],
            "exact_mov_15_log2": round(math.log2(cf_15["pass_exact_comps"]), 4),
        },
        "gen_21_ud_root_q0": {
            "order_invariant_fors_lb": gen_all_18_order_inv_lb,
            "order_invariant_fors_lb_log2": round(math.log2(gen_all_18_order_inv_lb), 4),
            "exact_15_legs": gen_15_legs,
            "exact_3_final_x2": gen_3_final,
            "exact_all_18": gen_all_18,
            "exact_all_18_log2": round(math.log2(gen_all_18), 4),
        },
        "sign_q40_single_reduction": {
            "order_invariant_fors_lb": sign_q40_order_inv_lb,
            "order_invariant_fors_lb_log2": round(math.log2(sign_q40_order_inv_lb), 4),
            "exact_mov_15": sign_q40_exact_15,
            "exact_mov_15_log2": round(math.log2(sign_q40_exact_15), 4),
        },
        "check_ptl_q0": {
            "order_invariant_fors_lb": ptl_order_inv_lb,
            "order_invariant_fors_lb_log2": round(math.log2(ptl_order_inv_lb), 4),
            "exact_mov_15": ptl_exact_15,
            "exact_mov_15_log2": round(math.log2(ptl_exact_15), 4),
        },
    }
    if len(sys.argv) > 1 and sys.argv[1] == "--json":
        with open(sys.argv[2], "w") as f:
            json.dump(out, f, indent=2)


if __name__ == "__main__":
    main()
