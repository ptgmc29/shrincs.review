#!/usr/bin/env python3
"""Reproducible verification for FND-157767 against SHRINCS/libshrincs@8d3798fe.

Verifies invalid-message signing accounting in slh/fors/cover_ideal.v (TASK-934717)
and computes exact GEN/SIGN/CHECK sorted-list chMap and ITSR rcons operation counts
for slh_itsr_reduction / shrincs_R_itsr.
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

    # 1. Verify TASK-934717 (invalid-message accounting in slh_sign_with & slh_cover_ideal_perfect)
    cov = read_file(args.root, "proof/internal/ssprove/slh/fors/cover.v")
    assert "if slh_message_valid cm then" in cov
    assert "else ret None." in cov
    assert "Definition slh_itsr_reduction" in cov
    assert "[ slh_GEN ] : { 'unit ~> slh_public_key } (_) { slh_gen_body };" in cov
    assert "slh_sign_with slh_reduction_fresh hedged q_s cm" in cov
    assert "slh_reduction_check_body c" in cov

    ci = read_file(args.root, "proof/internal/ssprove/slh/fors/cover_ideal.v")
    assert "case hval: (slh_message_valid arg); last first." in ci
    assert "exact: slh_sign_pre_to_inv (leqnSn c) hp." in ci

    # 2. Verify chMap secret table, slh_sample_keys, slh_model_sign, ITSR_game rcons
    tbl = read_file(args.root, "proof/internal/ssprove/slh/bridge/table.v")
    assert "chMap shrincs_slh_secret_address (bytes 16)." in tbl
    assert "slh_prf := fun _ keys a => odflt (zeros 16) (getm keys a);" in tbl

    sg = read_file(args.root, "proof/internal/ssprove/slh/games.v")
    assert "Definition slh_secret_schedule" in sg
    assert "Fixpoint slh_sample_keys" in sg
    assert "ret (setm keys a key)" in sg
    assert "keys ← slh_sample_keys slh_secret_schedule ;;" in sg
    assert "slh_model_root pp keys" in sg
    assert "Definition slh_model_sign" in sg

    games = read_file(args.root, "proof/games.v")
    assert "#put itsr_log_loc := rcons log (k, m) ;;" in games

    thm = read_file(args.root, "proof/theorem.v")
    assert "AdvOf (shrincs_itsr_game q_s)" in thm
    assert "(A ∘ shrincs_R_itsr hedged q_s q_h)%sep" in thm

    # 3. Exact counts for SHRINCS stateless parameters (h=45, d=5, h'=9, k=10, a=13, wots_len=35)
    h_prime = 9
    d_layers = 5
    wots_len = 35
    k_fors = 10
    a_fors = 13

    wots_keys = sum(2 ** (h_prime * (d_layers - layer - 1)) * (2 ** h_prime) for layer in range(d_layers))
    W = wots_keys * wots_len
    M = (2 ** (h_prime * d_layers)) * k_fors * (2 ** a_fors)
    N = W + M  # size slh_secret_schedule

    assert M == 10 * 2**58
    gen_setm_cmps = N * (N - 1) // 2
    gen_root_lookups = (2 ** h_prime) * wots_len  # layer-4 XMSS root: 512 * 35 = 17,920
    gen_root_cmps = gen_root_lookups * (N // 2)

    sign_fors_lookups = k_fors * (2 ** a_fors)  # 10 * 8192 = 81,920 (opened + 8191 siblings per tree)
    sign_ht_lookups = d_layers * (2 ** h_prime) * wots_len  # 5 * 512 * 35 = 89,600
    sign_total_lookups = sign_fors_lookups + sign_ht_lookups
    assert sign_total_lookups == 171520
    sign_avg_cmps = sign_total_lookups * (N // 2)

    print(f"W (WOTS secret entries)         : {W} (2^{math.log2(W):.4f})")
    print(f"M (FORS secret entries)         : {M} (2^{math.log2(M):.4f})")
    print(f"N = W + M (slh_secret_schedule) : {N} (2^{math.log2(N):.4f})")
    print(f"GEN slh_sample_keys setm cmps   : {gen_setm_cmps} (2^{math.log2(gen_setm_cmps):.4f})")
    print(f"GEN slh_model_root getm cmps    : {gen_root_cmps} (2^{math.log2(gen_root_cmps):.4f})")
    print(f"SIGN getm lookups per call      : {sign_total_lookups} (FORS={sign_fors_lookups}, HT={sign_ht_lookups})")
    print(f"SIGN avg getm cmps per call     : {sign_avg_cmps} (2^{math.log2(sign_avg_cmps):.4f})")
    for q_s in (2**20, 2**40, 2**64):
        tot_sign = q_s * sign_avg_cmps
        rcons_ops = q_s * (q_s - 1) // 2
        print(f"q_s=2^{int(math.log2(q_s)):<2d} -> SIGN getm cmps = 2^{math.log2(tot_sign):.4f}, IQUERY rcons = 2^{math.log2(rcons_ops):.4f}")
    print("ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
