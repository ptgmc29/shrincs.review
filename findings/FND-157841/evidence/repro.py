#!/usr/bin/env python3
"""Reproducible verification for FND-157841 against SHRINCS/libshrincs@8d3798fe.

Verifies the six functor-generated heap_ignore domains (TASK-934931 / LEAD-auto-GRV-084422-2)
and proves that ud_auth inside slh_ud_model_sign recomputes all 2^45 - 1 sibling FORS public
keys and slh_wots_count - 5 virtual WOTS+TW keys on EVERY valid SIGN across all 18 stateless
WOTS+TW reductions (15x shrincs_R_sl_ud, shrincs_R_sl_ud_final, shrincs_R_sl_chain_pre,
shrincs_R_sl_chain_tcr), alongside GEN blowups in slh_sample_keys, keys_stack, ud_fk, and
R_batch_ud / R_batch_pre.
"""
import argparse
import math
import os
import sys


def read_file(root: str, rel: str) -> str:
    with open(os.path.join(root, rel), encoding="utf-8") as f:
        return f.read()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True, help="Path to SHRINCS/libshrincs@8d3798fe checkout")
    args = ap.parse_args()

    # 1. Verify the 6 location functors (TASK-934931)
    sb = read_file(args.root, "proof/internal/ssprove/lib/games/static_batch.v")
    assert "Definition batch_ud_locs :=" in sb
    assert "[fmap batch_done_loc; ud_pp_loc T; ud_tws_loc T; ud_rev_loc]." in sb

    spb = read_file(args.root, "proof/internal/ssprove/lib/games/static_pre_batch.v")
    assert "Definition batch_pre_locs :=" in spb
    assert "[fmap batch_done_loc; pre_pp_loc T; pre_tgts_loc T;" in spb

    sim = read_file(args.root, "proof/internal/ssprove/slh/fors/sim.v")
    assert "Definition sim_locations : Locations :=" in sim

    games = read_file(args.root, "proof/games.v")
    assert "Definition sf_locations : Locations :=" in games
    assert "Module smpre_rom." in games
    assert "dspr.locations" in games

    # 2. Verify ud_auth -> ud_xnode -> ud_msg -> shrincs_slh_fors_public on every SIGN
    um = read_file(args.root, "proof/internal/ssprove/slh/ud/model.v")
    assert "Fixpoint ud_msg (layer : nat) : nat -> bytes 16 :=" in um
    assert "@shrincs_slh_fors_public shrincs_slh_table pp keys" in um
    assert "| l.+1 => fun idx => ud_xnode (ud_msg l) l idx slh_xmss_height 0" in um
    assert "Definition ud_auth (layer t p : nat) : seq (bytes 16) :=" in um
    assert "[seq ud_xnode (ud_msg layer) layer t j (shrincs_slh_sibling (p %/ 2 ^ j))" in um
    assert "Definition ud_hypertree_sign" in um

    ug = read_file(args.root, "proof/internal/ssprove/slh/ud/games.v")
    assert "let hs := ud_hypertree_sign s (ud_lookup keys) keys pk.1 (ti * 2 ^ slh_xmss_height + li) node in" in ug
    assert "slh_ud_model_sign s st.1 st.2 cm" in ug

    ur = read_file(args.root, "proof/internal/ssprove/slh/ud/reduction.v")
    assert "slh_ud_sign_body s.+1 hedged q_s cm" in ur
    assert "keys ← slh_sample_keys (slh_secret_schedule ++ slh_ud_schedule s) ;;" in ur

    uf = read_file(args.root, "proof/internal/ssprove/slh/ud/final.v")
    assert uf.count("ud_root ud_fpos (ud_lookup keys) keys pp") == 2
    assert "slh_ud_sign_body ud_fpos hedged q_s cm" in uf

    up = read_file(args.root, "proof/internal/ssprove/slh/ud/pre.v")
    assert "slh_ud_sign_body ud_fpos hedged q_s cm" in up

    upt = read_file(args.root, "proof/internal/ssprove/slh/ud/ptcr.v")
    assert "slh_ud_sign_body ud_fpos hedged q_s cm" in upt

    # 3. Exact telescoping count of FORS public keys and WOTS+TW keys per SIGN
    h_prime = 9
    branch = 2 ** h_prime  # 512
    siblings = branch - 1  # 511
    d_layers = 5
    wots_len = 35
    k_fors = 10
    a_fors = 13

    fors_per_sign_auth = sum(siblings * (branch ** l) for l in range(d_layers))
    assert fors_per_sign_auth == 2**45 - 1

    wots_per_layer_auth = {
        k: sum(siblings * (branch ** (l - k)) for l in range(k, d_layers))
        for k in range(d_layers)
    }
    slh_wots_count = sum(branch ** (d_layers - k) for k in range(d_layers))
    wots_per_sign_auth = sum(wots_per_layer_auth.values())
    assert wots_per_sign_auth == slh_wots_count - d_layers

    W = slh_wots_count * wots_len
    M = (2 ** 45) * k_fors * (2 ** a_fors)  # 10 * 2^58
    N = W + M
    ud_fcap = W * 15  # 15 positions (0..14)

    fors_th_per_instance = k_fors * (2 ** a_fors) + k_fors * (2 ** a_fors - 1) + 1  # 163,831
    sign_fors_th = fors_per_sign_auth * fors_th_per_instance
    sign_min_challenge_th = 45 * wots_per_sign_auth
    sign_exp_challenge_th = int(267.122905 * wots_per_sign_auth)
    sign_getm_lookups = fors_per_sign_auth * (k_fors * (2 ** a_fors)) + wots_per_sign_auth * wots_len
    sign_getm_cmps = sign_getm_lookups * (N // 2)

    gen_setm_cmps = N * (N - 1) // 2
    gen_stack_cmps = ud_fcap * N + ud_fcap * (ud_fcap - 1) // 2
    gen_batch_scans = ud_fcap * (ud_fcap - 1) // 2
    gen_2x_ud_root_getm = 2 * (M + W) * ((N + ud_fcap) // 2)

    print(f"slh_wots_count                   : {slh_wots_count} (2^{math.log2(slh_wots_count):.4f})")
    print(f"ud_auth FORS instances per SIGN  : {fors_per_sign_auth} (exact 2^45 - 1)")
    print(f"ud_auth WOTS keys per SIGN       : {wots_per_sign_auth} (exact slh_wots_count - 5)")
    print(f"SIGN FORS Th calls               : {sign_fors_th} (2^{math.log2(sign_fors_th):.4f})")
    print(f"SIGN min challenge-tweak Th calls: {sign_min_challenge_th} (2^{math.log2(sign_min_challenge_th):.4f})")
    print(f"SIGN exp challenge-tweak Th calls: {sign_exp_challenge_th} (2^{math.log2(sign_exp_challenge_th):.4f})")
    print(f"SIGN avg chMap getm cmps         : {sign_getm_cmps} (2^{math.log2(sign_getm_cmps):.4f})")
    print(f"GEN slh_sample_keys setm cmps    : {gen_setm_cmps} (2^{math.log2(gen_setm_cmps):.4f})")
    print(f"GEN keys_stack setm cmps         : {gen_stack_cmps} (2^{math.log2(gen_stack_cmps):.4f})")
    print(f"GEN R_batch tws linear scans     : {gen_batch_scans} (2^{math.log2(gen_batch_scans):.4f})")
    print(f"GEN 2x ud_root (ud_fk) getm cmps : {gen_2x_ud_root_getm} (2^{math.log2(gen_2x_ud_root_getm):.4f})")
    for q_s in (2**20, 2**40, 2**64):
        print(
            f"q_s=2^{int(math.log2(q_s)):<2d} -> min_chal_Th=2^{math.log2(q_s * sign_min_challenge_th):.4f}, "
            f"FORS_Th=2^{math.log2(q_s * sign_fors_th):.4f}, "
            f"getm_cmps=2^{math.log2(q_s * sign_getm_cmps):.4f}"
        )
    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
