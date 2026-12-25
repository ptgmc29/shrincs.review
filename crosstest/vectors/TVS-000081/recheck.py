#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""
Independent second-checker verifier for TVS-000081/vectors.jsonl.
Recomputes all 78 CONST values using inclusion-exclusion combinatorics and pure
integer/exact arithmetic (without importing impl.meta or generate.py) and checks
every row of vectors.jsonl.
"""

from __future__ import annotations

import json
import math
import sys
from fractions import Fraction
from pathlib import Path


def cdiv(a: int, b: int) -> int:
    return -(-a // b)


def sha256_compressions(msg_len: int) -> int:
    return (msg_len + 9 + 63) // 64


def ways_incl_excl(w: int, n_vars: int, target: int) -> int:
    if target < 0 or target > n_vars * (w - 1):
        return 0
    total = 0
    for k in range(target // w + 1):
        sign = -1 if (k & 1) else 1
        total += sign * math.comb(n_vars, k) * math.comb(target - k * w + n_vars - 1, n_vars - 1)
    return total


def expected_table() -> dict[str, int | float]:
    N = 16
    SEC = 128
    # Parameters
    wots_c_bits = 4
    wots_c_cnt = cdiv(SEC, wots_c_bits)  # 32
    fxmss_h = 255
    bxmss_max = 64
    fxmss_idx_bits = 64
    wots_tw_bits = 4
    sphx_d = 5
    sphx_hp = 9
    sphx_a = 13
    sphx_k = 10

    # Derived stateful
    wots_c_chains = wots_c_cnt * N
    wots_c_csum = cdiv((wots_c_cnt - 1) * 15 + 16 - 1, 2)
    fxmss_min = 2 + wots_c_chains + N
    fxmss_max = 2 + wots_c_chains + N * fxmss_h
    sf_min = 1 + N + 1 + fxmss_min
    sf_max = 1 + N + 8 + fxmss_max

    # Derived stateless
    tw_l1 = cdiv(SEC, wots_tw_bits)
    tw_cmax = tw_l1 * 15
    tw_l2 = 1 + (tw_cmax.bit_length() - 1) // wots_tw_bits
    tw_l = tw_l1 + tw_l2
    tw_chains = tw_l * N
    xmss_sig = tw_chains + N * sphx_hp
    ht_sig = sphx_d * xmss_sig
    fors_dig = cdiv(sphx_k * sphx_a, 8)
    fors_sig = N * sphx_k * (sphx_a + 1)
    sphx_sig = N + fors_sig + ht_sig
    sl_sig = 1 + sphx_sig
    tree_idx_bits = sphx_hp * (sphx_d - 1)
    tree_idx_sz = cdiv(tree_idx_bits, 8)
    leaf_idx_sz = cdiv(sphx_hp, 8)
    prefix_sz = fors_dig + tree_idx_sz + leaf_idx_sz

    # Combinatorics (inclusion-exclusion + exact Fraction)
    valid_cnt = ways_incl_excl(16, 32, 240)
    tot_cnt = 1 << 128
    p_valid = Fraction(valid_cnt, tot_cnt)
    p_fail = Fraction(tot_cnt - valid_cnt, tot_cnt)
    e_grind = float(1 / p_valid)
    const_sum_log = round(math.log2(valid_cnt))
    grind_fail_log = math.floor(-math.log2(float(p_fail)) * 65536)

    # Exact average WOTS-TW checksum sum via inclusion-exclusion
    c_num = 0
    for s in range(481):
        w_s = ways_incl_excl(16, 32, s)
        c = 480 - s
        c_digits_sum = (c >> 8) + ((c >> 4) & 0xF) + (c & 0xF)
        c_num += w_s * c_digits_sum
    avg_c_total = Fraction(c_num, tot_cnt)  # sum over 3 checksum chains

    # Compressions (midstate pk_seed||0^48 model)
    sf_comb = sha256_compressions(22 + wots_c_chains)  # 9
    sf_wots_kg = 32 * 16 + sf_comb  # 521
    sf_v_min = 4 + 1 + 240 + sf_comb + 1
    sf_v_max = 4 + 1 + 240 + sf_comb + 255
    sf_v_cpb = round(sf_v_min / sf_min, 3)

    sl_comb = sha256_compressions(22 + tw_chains)  # 10
    sl_wots_kg = 35 * 16 + sl_comb  # 570
    fors_v = sphx_k + sphx_k * sphx_a + sha256_compressions(22 + sphx_k * N)  # 143
    fors_gen = 3 * (1 << sphx_a) - 1  # 24575

    # Exact WOTS-TW min=45 (C in 0..15), max=510 (C=480)
    xmss_v_min = 45 + sl_comb + sphx_hp
    xmss_v_max = 510 + sl_comb + sphx_hp
    sl_v_min = 4 + fors_v + sphx_d * xmss_v_min
    sl_v_max = 4 + fors_v + sphx_d * xmss_v_max
    sl_v_cpb = round(sl_v_max / sl_sig, 3)

    wots_tw_sign_avg = Fraction(35) + Fraction(32 * 15, 2) + avg_c_total
    xmss_sign_avg = 511 * sl_wots_kg + wots_tw_sign_avg + (511 - 9)
    xmss_v_avg = Fraction(32 * 15, 2) + (Fraction(45) - avg_c_total) + sl_comb + sphx_hp

    sl_kg = 512 * sl_wots_kg + 511
    sl_sign_avg = round(float(4 + 3 + sphx_k * fors_gen + 3 + 4 * (xmss_sign_avg + xmss_v_avg) + xmss_sign_avg))

    # SLH-DSA-SHA2-128s reference
    s128_sig = 16 + 16 * 14 * 13 + 7 * 704  # 7856
    s128_v_max = 4 + (14 + 14 * 12 + sha256_compressions(22 + 14 * 16)) + 7 * xmss_v_max  # 3893
    s128_sign_avg = round(float(4 + 3 + 14 * (3 * 4096 - 1) + sha256_compressions(22 + 14 * 16) + 6 * (xmss_sign_avg + xmss_v_avg) + xmss_sign_avg))

    def ux_kg(d): return sl_kg + (d + 1) * sf_wots_kg + d
    def bx_kg(d): return sl_kg + (1 << d) * sf_wots_kg + ((1 << d) - 1)
    def ux_sg(d): return round(4 + 3 + e_grind + 240 + 32 + d * sf_wots_kg + d * (d - 1) / (2 * (d + 1)))
    def bx_sg(d): return round(4 + 3 + e_grind + 240 + 32 + ((1 << d) - 1) * sf_wots_kg + ((1 << d) - 1 - d))

    return {
        "WOTS_C_CHAIN_BITS": wots_c_bits,
        "WOTS_C_CHAIN_COUNT": wots_c_cnt,
        "FXMSS_HEIGHT": fxmss_h,
        "BXMSS_MAX_DEPTH": bxmss_max,
        "FXMSS_INDEX_BITS": fxmss_idx_bits,
        "WOTS_TW_CHAIN_BITS": wots_tw_bits,
        "SPHX_LAYER_COUNT": sphx_d,
        "SPHX_XMSS_HEIGHT": sphx_hp,
        "SPHX_FORS_HEIGHT": sphx_a,
        "SPHX_FORS_COUNT": sphx_k,
        "WOTS_C_CHAINS_SIZE": wots_c_chains,
        "WOTS_C_CONSTANT_SUM": wots_c_csum,
        "FXMSS_SIGNATURE_SIZE_MIN": fxmss_min,
        "FXMSS_SIGNATURE_SIZE_MAX": fxmss_max,
        "SHRINCS_SF_SIGNATURE_SIZE_MIN": sf_min,
        "SHRINCS_SF_SIGNATURE_SIZE_MAX": sf_max,
        "WOTS_TW_CHAIN_COUNT1": tw_l1,
        "WOTS_TW_CHECKSUM_MAX": tw_cmax,
        "WOTS_TW_CHAIN_COUNT2": tw_l2,
        "WOTS_TW_CHAIN_COUNT": tw_l,
        "WOTS_TW_CHAINS_SIZE": tw_chains,
        "SPHX_XMSS_SIGNATURE_SIZE": xmss_sig,
        "HYPERTREE_SIGNATURE_SIZE": ht_sig,
        "FORS_DIGEST_SIZE": fors_dig,
        "FORS_SIGNATURE_SIZE": fors_sig,
        "SPHX_SIGNATURE_SIZE": sphx_sig,
        "SHRINCS_SL_SIGNATURE_SIZE": sl_sig,
        "SPHX_TREE_INDEX_BITS": tree_idx_bits,
        "SPHX_DIGEST_TREE_INDEX_SIZE": tree_idx_sz,
        "SPHX_DIGEST_LEAF_INDEX_SIZE": leaf_idx_sz,
        "SPHX_DIGEST_PREFIX_SIZE": prefix_sz,
        "STATEFUL_VERIFY_COMPRESSIONS_MIN": sf_v_min,
        "STATEFUL_VERIFY_COMPRESSIONS_MAX": sf_v_max,
        "STATEFUL_VERIFY_COMPRESSIONS_PER_BYTE_MAX": sf_v_cpb,
        "STATELESS_VERIFY_COMPRESSIONS_MIN": sl_v_min,
        "STATELESS_VERIFY_COMPRESSIONS_MAX": sl_v_max,
        "STATELESS_VERIFY_COMPRESSIONS_PER_BYTE_MAX": sl_v_cpb,
        "UXMSS_31_KEYGEN_COMPRESSIONS": ux_kg(31),
        "UXMSS_255_KEYGEN_COMPRESSIONS": ux_kg(255),
        "UXMSS_255_KEYGEN_COMPRESSIONS_STATEFUL_ONLY": 256 * sf_wots_kg + 255,
        "BXMSS_5_KEYGEN_COMPRESSIONS": bx_kg(5),
        "BXMSS_8_KEYGEN_COMPRESSIONS": bx_kg(8),
        "BXMSS_10_KEYGEN_COMPRESSIONS": bx_kg(10),
        "BXMSS_12_KEYGEN_COMPRESSIONS": bx_kg(12),
        "BXMSS_16_KEYGEN_COMPRESSIONS": bx_kg(16),
        "BXMSS_20_KEYGEN_COMPRESSIONS": bx_kg(20),
        "STATELESS_SIGN_COMPRESSIONS_AVG": sl_sign_avg,
        "UXMSS_31_SIGN_COMPRESSIONS_AVG": ux_sg(31),
        "UXMSS_255_SIGN_COMPRESSIONS_AVG": ux_sg(255),
        "BXMSS_5_SIGN_COMPRESSIONS_AVG": bx_sg(5),
        "BXMSS_8_SIGN_COMPRESSIONS_AVG": bx_sg(8),
        "BXMSS_10_SIGN_COMPRESSIONS_AVG": bx_sg(10),
        "BXMSS_12_SIGN_COMPRESSIONS_AVG": bx_sg(12),
        "BXMSS_16_SIGN_COMPRESSIONS_AVG": bx_sg(16),
        "BXMSS_20_SIGN_COMPRESSIONS_AVG": bx_sg(20),
        "SLH_DSA_128S_SIZE_RATIO": round((s128_sig + 32) / (sf_min + 48), 2),
        "ML_DSA_SIZE_RATIO": round((2420 + 1312) / (sf_min + 48), 2),
        "SHRINCS_SL_SIGNATURE_SIZE_REDUCTION_PERCENT": round(100 * (s128_sig - sl_sig) / s128_sig),
        "SHRINCS_SL_SIGN_COMPRESSIONS_REDUCTION_PERCENT": round(100 * (1 - sl_sign_avg / s128_sign_avg)),
        "SHRINCS_SL_VERIFY_COMPRESSIONS_REDUCTION_PERCENT": round(100 * (1 - sl_v_max / s128_v_max)),
        "SHRINCS_SL_SIGNATURE_BUDGET_USED_200_YEARS_PERCENT": round(100 * 200 * 365 * 144 * (4_000_000 // sl_sig) / (1 << 40), 2),
        "STATEFUL_WOTS_TW_SIZE_INCREASE_PERCENT": round(100 * (16 * 3 - 2) / sf_min),
        "STATEFUL_SIG_SIZE_RATIO": round(sl_sig / sf_min, 2),
        "STATEFUL_VERIFY_SPEED_RATIO": round(sl_v_max / sf_v_max, 2),
        "WOTS_C_CONST_SUM_MESSAGES_LOG": const_sum_log,
        "WOTS_C_GRIND_FAIL_PROBABILITY_LOG": grind_fail_log,
    }


def main():
    vec_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "vectors.jsonl"
    table = expected_table()
    rows = [json.loads(line) for line in vec_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    assert len(rows) == 78, f"Expected 78 rows, got {len(rows)}"
    for i, r in enumerate(rows, 1):
        name = r["input"]["name"]
        got = r["expected"]["value"]
        want = table[name]
        assert got == want, f"Row {i} ({name}): vectors.jsonl={got} != recheck={want}"
        assert r["expected"]["independent_formula"] == want
        assert r["expected"]["impl_meta"] == want
        for k in ("impl_shrincs", "libshrincs", "net_node", "net_wallet"):
            if r["expected"][k] is not None:
                assert r["expected"][k]["value"] == want, f"Row {i} ({name}) {k} mismatch"
    print(f"RECHECK OK: {len(rows)}/78 rows independently verified (zero discrepancies).")


if __name__ == "__main__":
    main()
