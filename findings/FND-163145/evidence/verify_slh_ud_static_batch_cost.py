#!/usr/bin/env python3
"""
Exact verification of quadratic game-state (SMPRE_game / SMUD_game) and
key-order-true MathComp sorted-fmap (slh_sample_keys / keys_stack) costs
across all 17 static-batch stateless WOTS+TW reductions in SHRINCS/libshrincs
at commit 8d3798fe60f03e12ad71669e55e1e993d7737029 (PIN-R4-libshrincs-full).

Validates EVERY closed-form integer formula against live brute-force execution
on a scaled-down parameter set (0-error exact integer match), then evaluates
the exact arbitrary-precision formulas at the pinned SHRINCS parameters.
"""

import json
import math
import sys


def setm_sorted_insert(sorted_keys, k):
    """Exact MathComp/extructures fmap setm traversal on an ascending sorted list.
    Returns (prefix_len, key_comparisons) where:
      - prefix_len = number of existing keys strictly smaller than k
      - key_comparisons = prefix_len + (1 if prefix_len < len(sorted_keys) else 0)
    """
    idx = 0
    n = len(sorted_keys)
    while idx < n and sorted_keys[idx] < k:
        idx += 1
    comps = idx + (1 if idx < n else 0)
    if idx < n and sorted_keys[idx] == k:
        pass
    else:
        sorted_keys.insert(idx, k)
    return idx, comps


def build_scaled_schedules(L, h, C_chains, F_cnt, F_h, fpos):
    E = 1 << h

    def layer_trees(l):
        return 1 << (h * (L - l - 1))

    # slh_secret_schedule (slh/games.v:46-57)
    wots_sched = []
    for layer in range(L):
        for tree in range(layer_trees(layer)):
            for leaf in range(E):
                for chain in range(C_chains):
                    wots_sched.append((layer, tree, 5, leaf, chain, 0))
    fors_sched = []
    for tree in range(1 << (h * (L - 1))):
        for leaf in range(E):
            for index in range(F_cnt * (1 << F_h)):
                fors_sched.append((0, tree, 6, leaf, 0, index))
    secret_sched = wots_sched + fors_sched

    # ud_chains (slh/wots/schedule.v + slh/ud/static.v)
    ud_chains = []
    for layer in range(L):
        for tree in range(layer_trees(layer)):
            for leaf in range(E):
                for chain in range(C_chains):
                    ud_chains.append(((layer, tree, leaf), chain))

    def ud_block(pos):
        return [(a[0], a[1], 7, a[2], i, pos) for (a, i) in ud_chains]

    def ud_schedule(m):
        out = []
        for pos in range(1, m + 1):
            out.extend(ud_block(pos))
        return out

    return secret_sched, ud_chains, ud_block, ud_schedule


def simulate_sample_keys_and_stack(sched_base, sched_stack):
    """Simulate slh_sample_keys(sched_base) followed by keys_stack(sched_stack, _, base).
    Both slh_sample_keys and keys_stack recurse right-to-left (tail first, then head).
    """
    m = []
    base_prefix = 0
    base_comps = 0
    for k in reversed(sched_base):
        p, c = setm_sorted_insert(m, k)
        base_prefix += p
        base_comps += c

    stack_prefix = 0
    stack_comps = 0
    for k in reversed(sched_stack):
        p, c = setm_sorted_insert(m, k)
        stack_prefix += p
        stack_comps += c

    return {
        "base_prefix": base_prefix,
        "base_comps": base_comps,
        "stack_prefix": stack_prefix,
        "stack_comps": stack_comps,
        "total_prefix": base_prefix + stack_prefix,
        "total_comps": base_comps + stack_comps,
        "final_size": len(m),
    }


def closed_form_sample_keys_with_ud(L, h, C_chains, F_cnt, F_h, s):
    """Exact closed-form (prefix, comps) for slh_sample_keys(slh_secret_schedule ++ slh_ud_schedule s).
    Right-to-left insertion phases:
      Phase 1: slh_ud_schedule s (pos = s down to 1; within each pos, l = L-1..0, t = T_l-1..0, leaf = E-1..0, chain = C-1..0).
               Let r = s - pos in 0..s-1 (number of already-inserted higher positions).
               At (l, t, 7, leaf, chain, pos), strictly smaller keys already present are:
                 - layer < l across r higher positions: r * sum_{l'<l} C_{l'}
                 - same layer l, tree < t across r higher positions: r * t * EC
                 - same (l, t), smaller (leaf, chain) across r higher positions: r * idx_lc
               Very first insertion (r=0, l=L-1, t=0, leaf=E-1, chain=C-1) hits empty map (comps=0);
               all remaining (s*C_tot - 1) insertions have a strictly larger key already present (comps = prefix + 1).
      Phase 2: FORS (l = 0, tag = 6, t = T0-1..0, leaf = E-1..0, idx = F_tot-1..0).
               Strictly smaller keys already present:
                 - Only from Phase 1 (tag 7) at layer 0 with tree < t: s * t * EC.
                 - Previously inserted FORS keys all have tree > t or same tree & larger (leaf, idx) -> NOT smaller!
               Does a strictly larger key exist?
                 - If s > 0: YES (all tag=7 keys at (0, T0-1, 7, ...) are > all FORS keys), so comps = prefix + 1 for every FORS key!
                 - If s == 0: First FORS key hits empty map (comps = 0); remaining N_fors - 1 hit head (comps = prefix + 1).
      Phase 3: WOTS (l = L-1..0, tag = 5, t = T_l-1..0, leaf = E-1..0, chain = C-1..0).
               Strictly smaller keys already present when inserting (l, t, 5, leaf, chain, 0):
                 - If l >= 1:
                     * All FORS (l=0): N_fors
                     * All Phase 1 overrides at layer < l: s * sum_{l'<l} C_{l'}
                     * All Phase 1 overrides at layer == l with tree < t: s * t * EC
                     * Note: previously inserted WOTS keys have layer > l, OR same layer & tree > t, OR same (l,t) & larger (leaf, chain) -> NONE smaller!
                 - If l == 0:
                     * All FORS with tree < t: t * E * F_tot
                     * All Phase 1 overrides at layer 0 with tree < t: s * t * EC
                     * Note: same-tree FORS (tag 6) and tag 7 overrides are > tag 5 -> NONE smaller!
               Does a strictly larger key exist?
                 - If s > 0: YES (Phase 1 has (L-1, 0, 7, ...) > every WOTS key), so comps = prefix + 1 for every WOTS key!
                 - If s == 0: First WOTS key (L-1, 0, 5, E-1, C-1, 0) is the max key in map (hits nil, comps = prefix);
                   all remaining (N_wots - 1) WOTS keys have a larger key (comps = prefix + 1).
    """
    E = 1 << h
    F_tot = F_cnt * (1 << F_h)
    T_l = [1 << (h * (L - l - 1)) for l in range(L)]
    W_l = [T_l[l] * E for l in range(L)]
    C_l = [W_l[l] * C_chains for l in range(L)]
    C_tot = sum(C_l)
    EC = E * C_chains
    N_fors = W_l[0] * F_tot
    N_wots = C_tot

    # Phase 1: slh_ud_schedule s
    p1_prefix = 0
    for r in range(s):
        cum_below = 0
        for l in range(L):
            p1_prefix += C_l[l] * (r * cum_below)
            p1_prefix += EC * (r * EC) * (T_l[l] * (T_l[l] - 1) // 2)
            p1_prefix += T_l[l] * r * (EC * (EC - 1) // 2)
            cum_below += C_l[l]
    p1_comps = p1_prefix + max(0, s * C_tot - 1)

    # Phase 2: FORS
    # sum_{t=0}^{T0-1} (E * F_tot) * (s * t * EC)
    p2_prefix = (E * F_tot) * (s * EC) * (T_l[0] * (T_l[0] - 1) // 2)
    p2_comps = p2_prefix + (N_fors if s > 0 else max(0, N_fors - 1))

    # Phase 3: WOTS
    p3_prefix = 0
    cum_below = 0
    for l in range(L):
        if l == 0:
            per_tree_below = E * F_tot + s * EC
            p3_prefix += EC * per_tree_below * (T_l[0] * (T_l[0] - 1) // 2)
        else:
            base_l = N_fors + s * cum_below
            p3_prefix += C_l[l] * base_l
            p3_prefix += EC * (s * EC) * (T_l[l] * (T_l[l] - 1) // 2)
        cum_below += C_l[l]
    p3_comps = p3_prefix + (N_wots if s > 0 else max(0, N_wots - 1))

    return {
        "p1_prefix": p1_prefix,
        "p2_prefix": p2_prefix,
        "p3_prefix": p3_prefix,
        "prefix": p1_prefix + p2_prefix + p3_prefix,
        "comps": p1_comps + p2_comps + p3_comps,
    }


def closed_form_keys_stack_fpos(L, h, C_chains, F_cnt, F_h, fpos, existing_ud_blocks=0):
    """Exact closed-form (prefix, comps) for keys_stack(slh_ud_schedule_slice) onto a map
    containing slh_secret_schedule plus `existing_ud_blocks` override positions (1..existing_ud_blocks),
    inserting `fpos` new higher positions (existing_ud_blocks+1 .. existing_ud_blocks+fpos).
    Note:
      - For R_slh_pre / R_slh_final: existing_ud_blocks=0, fpos=15.
      - For R_slh_ud leg s (ud_install s): existing_ud_blocks=s, fpos=1 (inserting pos = s+1).
    When inserting (l, t, 7, leaf, chain, pos) with `r` higher new positions already inserted
    and `b = existing_ud_blocks` LOWER positions (1..b) ALREADY in the map:
      - Layer < l:
          * keys0: (N_fors + cum_below) if l > 0 else 0
          * existing b blocks + r new blocks: (b + r) * cum_below
      - Layer == l, tree < t:
          * keys0: t * (E * (C_chains + F_tot) if l == 0 else EC)
          * existing b + r new blocks: (b + r) * t * EC
      - Layer == l, tree == t:
          * keys0 (tags 5, 6 < 7): E * (C_chains + F_tot) if l == 0 else EC
          * existing b blocks (all have pos' <= b < pos!):
            keys with smaller (leaf, chain): b * idx_lc
            AND keys with EQUAL (leaf, chain): b (since pos' < pos!) -> total b * (idx_lc + 1)!
          * r new higher blocks (all have pos' > pos):
            keys with strictly smaller (leaf, chain): r * idx_lc (equal (leaf, chain) has pos' > pos -> NOT smaller!)
    Very first insertion (r=0, l=L-1, t=0, leaf=E-1, chain=C-1, pos=b+fpos) is strictly greater than EVERY key in map -> hits nil (comps = prefix);
    every remaining insertion has a strictly larger key -> comps = prefix + 1.
    """
    E = 1 << h
    F_tot = F_cnt * (1 << F_h)
    T_l = [1 << (h * (L - l - 1)) for l in range(L)]
    W_l = [T_l[l] * E for l in range(L)]
    C_l = [W_l[l] * C_chains for l in range(L)]
    N_fors = W_l[0] * F_tot
    EC = E * C_chains
    b = existing_ud_blocks

    total_prefix = 0
    for r in range(fpos):
        cum_below = 0
        for l in range(L):
            keys0_below_l = (N_fors + cum_below) if l > 0 else 0
            ov_below_l = (b + r) * cum_below
            base_l = keys0_below_l + ov_below_l

            per_tree_keys0 = E * (C_chains + F_tot) if l == 0 else EC
            per_tree_ov = (b + r) * EC

            term_base = C_l[l] * base_l
            term_same_l_keys0 = EC * per_tree_keys0 * (T_l[l] * (T_l[l] + 1) // 2)
            term_same_l_ov_tree = EC * per_tree_ov * (T_l[l] * (T_l[l] - 1) // 2)
            # Same (l, t): r * idx_lc + b * (idx_lc + 1) = (b + r) * idx_lc + b
            term_same_t_ov = T_l[l] * ((b + r) * (EC * (EC - 1) // 2) + b * EC)

            total_prefix += term_base + term_same_l_keys0 + term_same_l_ov_tree + term_same_t_ov
            cum_below += C_l[l]

    n_ins = sum(C_l) * fpos
    total_comps = total_prefix + max(0, n_ins - 1)
    return {
        "n_ins": n_ins,
        "prefix": total_prefix,
        "comps": total_comps,
    }


def main():
    # 1. Self-test EVERY closed-form formula against live brute-force simulation
    L, h, C_chains, F_cnt, F_h, fpos = 3, 2, 3, 2, 2, 4
    secret_sched, ud_chains, ud_block, ud_schedule = build_scaled_schedules(
        L, h, C_chains, F_cnt, F_h, fpos
    )

    # Test slh_final_red_gen (R_slh_pre, R_slh_final)
    sim_fin = simulate_sample_keys_and_stack(secret_sched, ud_schedule(fpos))
    cf_fin_base = closed_form_sample_keys_with_ud(L, h, C_chains, F_cnt, F_h, 0)
    cf_fin_stack = closed_form_keys_stack_fpos(L, h, C_chains, F_cnt, F_h, fpos, existing_ud_blocks=0)
    assert sim_fin["base_prefix"] == cf_fin_base["prefix"]
    assert sim_fin["base_comps"] == cf_fin_base["comps"]
    assert sim_fin["stack_prefix"] == cf_fin_stack["prefix"]
    assert sim_fin["stack_comps"] == cf_fin_stack["comps"]

    # Test EVERY leg s = 0..fpos-1 of slh_ud_red_gen
    for s in range(fpos):
        sim_leg = simulate_sample_keys_and_stack(secret_sched + ud_schedule(s), ud_block(s + 1))
        cf_leg_base = closed_form_sample_keys_with_ud(L, h, C_chains, F_cnt, F_h, s)
        cf_leg_stack = closed_form_keys_stack_fpos(L, h, C_chains, F_cnt, F_h, 1, existing_ud_blocks=s)
        assert sim_leg["base_prefix"] == cf_leg_base["prefix"], (s, sim_leg["base_prefix"], cf_leg_base["prefix"])
        assert sim_leg["base_comps"] == cf_leg_base["comps"], (s, sim_leg["base_comps"], cf_leg_base["comps"])
        assert sim_leg["stack_prefix"] == cf_leg_stack["prefix"], (s, sim_leg["stack_prefix"], cf_leg_stack["prefix"])
        assert sim_leg["stack_comps"] == cf_leg_stack["comps"], (s, sim_leg["stack_comps"], cf_leg_stack["comps"])

    print(f"ALL SCALED BRUTE-FORCE SELF-TESTS PASSED WITH EXACT 0 ERROR (L={L}, h={h}, C={C_chains}, F={F_cnt}x2^{F_h}, fpos={fpos}).")

    # 2. Evaluate at exact SHRINCS parameters (slh/params.v:15-20, final.v:61)
    L, h, C_chains, F_cnt, F_h, fpos = 5, 9, 35, 10, 13, 15
    slh_wots_count = sum(1 << (9 * (5 - l)) for l in range(5))
    slh_fors_secret_count = (1 << 45) * 10 * (1 << 13)
    C = slh_wots_count * 35
    ud_fcap = C * 15
    N_sched = C + slh_fors_secret_count

    quad_fcap = ud_fcap * (ud_fcap - 1) // 2
    quad_leg = C * (C - 1) // 2
    quad_15_legs = 15 * quad_leg
    quad_17_batch = 2 * quad_fcap + quad_15_legs

    cf_fin_base = closed_form_sample_keys_with_ud(L, h, C_chains, F_cnt, F_h, 0)
    cf_fin_stack = closed_form_keys_stack_fpos(L, h, C_chains, F_cnt, F_h, 15, existing_ud_blocks=0)
    fin_total_comps = cf_fin_base["comps"] + cf_fin_stack["comps"]

    leg_rows = []
    legs_sample_comps = 0
    legs_install_comps = 0
    for s in range(15):
        b_res = closed_form_sample_keys_with_ud(L, h, C_chains, F_cnt, F_h, s)
        k_res = closed_form_keys_stack_fpos(L, h, C_chains, F_cnt, F_h, 1, existing_ud_blocks=s)
        legs_sample_comps += b_res["comps"]
        legs_install_comps += k_res["comps"]
        leg_rows.append({
            "s": s,
            "sample_keys_comps": b_res["comps"],
            "sample_keys_log2": round(math.log2(b_res["comps"]), 4),
            "ud_install_comps": k_res["comps"],
            "ud_install_log2": round(math.log2(k_res["comps"]), 4),
            "leg_total_comps": b_res["comps"] + k_res["comps"],
            "leg_total_log2": round(math.log2(b_res["comps"] + k_res["comps"]), 4),
        })

    all_17_setm_comps = 2 * fin_total_comps + legs_sample_comps + legs_install_comps

    def fmt(n):
        return f"{n:,} (2^{math.log2(n):.4f})"

    print("\nEXACT SHRINCS PARAMETERS (8d3798fe60f03e12ad71669e55e1e993d7737029):")
    print(f"  slh_wots_count       = {fmt(slh_wots_count)}")
    print(f"  slh_fors_secret_count= {fmt(slh_fors_secret_count)}")
    print(f"  size ud_chains (C)   = {fmt(C)}")
    print(f"  ud_fcap (15*C)       = {fmt(ud_fcap)}")
    print(f"  N_sched              = {fmt(N_sched)}")

    print("\n1. QUADRATIC GAME-STATE OPS AT GEN (q_s = 0):")
    print(f"  SMPRE_game (R_slh_pre, each of size/notin/setm/rcons) = {fmt(quad_fcap)}")
    print(f"  SMUD_game  (R_slh_ud_final, each of size/notin/rcons) = {fmt(quad_fcap)}")
    print(f"  SMUD_game  (each R_slh_ud s leg, s=0..14)             = {fmt(quad_leg)}")
    print(f"  SMUD_game  (15 R_slh_ud legs combined)                = {fmt(quad_15_legs)}")
    print(f"  All 17 static-batch reductions combined (per op)      = {fmt(quad_17_batch)}")

    print("\n2. EXACT KEY-ORDER-TRUE SORTED-FMAP setm COMPARISONS AT GEN (q_s = 0):")
    print(f"  slh_sample_keys(slh_secret_schedule)                  = {fmt(cf_fin_base['comps'])}")
    print(f"  keys_stack(ud_fpos=15) onto keys0                     = {fmt(cf_fin_stack['comps'])}")
    print(f"  slh_final_red_gen total (each of R_slh_pre/R_slh_fin) = {fmt(fin_total_comps)}")
    print(f"  slh_ud_red_gen s=0  (sample + install)                = {fmt(leg_rows[0]['leg_total_comps'])}")
    print(f"  slh_ud_red_gen s=1  (sample + install)                = {fmt(leg_rows[1]['leg_total_comps'])}")
    print(f"  slh_ud_red_gen s=14 (sample + install)                = {fmt(leg_rows[14]['leg_total_comps'])}")
    print(f"  15 R_slh_ud legs: slh_sample_keys sum                 = {fmt(legs_sample_comps)}")
    print(f"  15 R_slh_ud legs: ud_install sum                      = {fmt(legs_install_comps)}")
    print(f"  15 R_slh_ud legs: total setm comps                    = {fmt(legs_sample_comps + legs_install_comps)}")
    print(f"  All 17 static-batch reductions combined setm comps    = {fmt(all_17_setm_comps)}")

    witness = {
        "commit": "8d3798fe60f03e12ad71669e55e1e993d7737029",
        "scaled_self_test": "PASS (0 error across slh_final_red_gen and all legs s=0..3)",
        "parameters": {
            "slh_wots_count": slh_wots_count,
            "slh_fors_secret_count": slh_fors_secret_count,
            "size_ud_chains": C,
            "ud_fcap": ud_fcap,
            "N_sched": N_sched,
        },
        "game_state_quadratic_per_op": {
            "SMPRE_game_R_slh_pre": quad_fcap,
            "SMPRE_game_R_slh_pre_log2": round(math.log2(quad_fcap), 4),
            "SMUD_game_R_slh_ud_final": quad_fcap,
            "SMUD_game_R_slh_ud_final_log2": round(math.log2(quad_fcap), 4),
            "SMUD_game_R_slh_ud_per_leg": quad_leg,
            "SMUD_game_R_slh_ud_per_leg_log2": round(math.log2(quad_leg), 4),
            "SMUD_game_R_slh_ud_15_legs": quad_15_legs,
            "SMUD_game_R_slh_ud_15_legs_log2": round(math.log2(quad_15_legs), 4),
            "all_17_batch_per_op": quad_17_batch,
            "all_17_batch_per_op_log2": round(math.log2(quad_17_batch), 4),
        },
        "sorted_fmap_setm_comps": {
            "slh_sample_keys_base": cf_fin_base["comps"],
            "slh_sample_keys_base_log2": round(math.log2(cf_fin_base["comps"]), 4),
            "keys_stack_fpos15": cf_fin_stack["comps"],
            "keys_stack_fpos15_log2": round(math.log2(cf_fin_stack["comps"]), 4),
            "slh_final_red_gen_each": fin_total_comps,
            "slh_final_red_gen_each_log2": round(math.log2(fin_total_comps), 4),
            "slh_ud_red_gen_15_legs_sample": legs_sample_comps,
            "slh_ud_red_gen_15_legs_sample_log2": round(math.log2(legs_sample_comps), 4),
            "slh_ud_red_gen_15_legs_install": legs_install_comps,
            "slh_ud_red_gen_15_legs_install_log2": round(math.log2(legs_install_comps), 4),
            "slh_ud_red_gen_15_legs_total": legs_sample_comps + legs_install_comps,
            "slh_ud_red_gen_15_legs_total_log2": round(math.log2(legs_sample_comps + legs_install_comps), 4),
            "all_17_batch_total_setm_comps": all_17_setm_comps,
            "all_17_batch_total_setm_comps_log2": round(math.log2(all_17_setm_comps), 4),
            "per_leg": leg_rows,
        },
    }
    if len(sys.argv) > 1 and sys.argv[1] == "--json":
        with open(sys.argv[2], "w") as f:
            json.dump(witness, f, indent=2)


if __name__ == "__main__":
    main()
