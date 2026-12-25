#!/usr/bin/env python3
"""Clean-room verification of WOTS+C single-leaf R_ud and R_compress ROM query counts.

Parameters from SHRINCS/libshrincs@8d3798fe60f03e12ad71669e55e1e993d7737029:
  - proof/spec.v: WOTS_C_CHAIN_BITS = 4 (w = 16), WOTS_C_CHAIN_COUNT = 32,
                  WOTS_C_CONSTANT_SUM = 240.
  - proof/internal/ssprove/lib/chain/ud.v: rud_sig (L76-85).
  - proof/internal/ssprove/wots/hop/ud.v: r_ud_loop (L270-279), R_ud (L309-339).
  - proof/internal/ssprove/wots/hop/compress.v: R_compress (L206-248).
"""
import math

L = 32
W = 16
W_MAX = W - 1  # 15
C_SUM = 240


def valid_digits(d):
    return len(d) == L and all(0 <= x <= W_MAX for x in d) and sum(d) == C_SUM


def rud_sig_f_calls(d, s):
    """Exact in-class wots_c_hash_class F-calls made by rud_sig(pp, s, 0, d, ys)."""
    total = 0
    for di in d:
        if di >= s + 2:
            total += di - (s + 1)
        else:
            start = min(s, max(0, di - 1))
            total += di - start
    return total


def complete_ends_f_calls(d):
    """Exact in-class wots_c_hash_class F-calls made by complete_ends(pp, d, sig)."""
    return sum(W_MAX - di for di in d)


def kforge_committed_uquery_hits(d, d_star, s):
    """Chains i where r_ud_loop committed UQUERY at (i, s) AND shrincs_wots_verify evaluates F at (i, s)."""
    return sum(1 for a, b in zip(d, d_star) if a >= s + 2 and b <= s)


def main():
    # 1. Exact per-leg maximum committed-UQUERY hits on a single KFORGE
    print("=== 1. R_ud P true s: max exact committed-UQUERY hits per KFORGE ===")
    per_s_max = []
    for s in range(W - 2):  # 0..13
        best_k = 0
        best_pair = None
        for k in range(1, L + 1):
            if k * (s + 2) <= C_SUM and k * s + (L - k) * W_MAX >= C_SUM:
                d = [s + 2] * k + [0] * (L - k)
                rem = C_SUM - sum(d)
                for idx in range(L - 1, -1, -1):
                    add = min(W_MAX - d[idx], rem)
                    d[idx] += add
                    rem -= add
                ds = [s] * k + [W_MAX] * (L - k)
                excess = sum(ds) - C_SUM
                for idx in range(L):
                    sub = min(ds[idx], excess)
                    ds[idx] -= sub
                    excess -= sub
                assert valid_digits(d) and valid_digits(ds) and d != ds
                hits = kforge_committed_uquery_hits(d, ds, s)
                if hits > best_k:
                    best_k = hits
                    best_pair = (d, ds)
        per_s_max.append(best_k)
        print(f"  s={s:2d}: max_committed_hits={best_k:2d}  d={best_pair[0][:6]}..  d*={best_pair[1][:6]}..")

    assert per_s_max[6] == 26 and per_s_max[7] == 26
    assert max(per_s_max) == 26

    # 2. Exact 14-leg cumulative committed-UQUERY hits on a single KFORGE
    # sum_{s=0}^{13} 1[d_i >= s+2 and d*_i <= s] = sum_i max(0, d_i - d*_i - 1)
    # Maximized when 16 chains have (d_i, d*_i) = (15, 0) and 16 have (0, 15): 16 * 14 = 224.
    d_ext = [15] * 16 + [0] * 16
    ds_ext = [0] * 16 + [15] * 16
    assert valid_digits(d_ext) and valid_digits(ds_ext)
    hits_14 = [kforge_committed_uquery_hits(d_ext, ds_ext, s) for s in range(W - 2)]
    total_14 = sum(hits_14)
    assert total_14 == 224
    print(f"\n=== 2. R_ud P true s (all 14 legs): 16x(15->0) witness ===")
    print(f"  per-leg hits: {hits_14}")
    print(f"  sum across 14 legs per KFORGE = {total_14} (log2 = {math.log2(total_14):.4f} bits)")

    # 3. R_ud COMMIT post-UGETPP in-class wots_c_hash_class F-calls (q_F = q_A = 0)
    print(f"\n=== 3. R_ud COMMIT post-UGETPP in-class F-calls (q_F = q_A = 0) ===")
    for name, d in [("16x15+16x0", d_ext), ("16x8+16x7", [8] * 16 + [7] * 16)]:
        assert valid_digits(d)
        assert complete_ends_f_calls(d) == 240
        cse_14 = sum(rud_sig_f_calls(d, s) + 240 for s in range(W - 2))
        cbv_14 = sum(4 * rud_sig_f_calls(d, s) + 2 * 240 for s in range(W - 2))
        cse_28 = 2 * cse_14
        cbv_28 = 2 * cbv_14
        s0_cse = rud_sig_f_calls(d, 0) + 240
        s0_cbv = 4 * rud_sig_f_calls(d, 0) + 2 * 240
        print(
            f"  d={name}: s=0 CSE={s0_cse}, CBV={s0_cbv}; "
            f"14-leg CSE={cse_14}, CBV={cbv_14}; "
            f"28-leg CSE={cse_28} ({math.log2(cse_28):.2f} bits), "
            f"CBV={cbv_28} ({math.log2(cbv_28):.2f} bits)"
        )
    assert rud_sig_f_calls(d_ext, 0) + 240 == 464
    assert 4 * rud_sig_f_calls(d_ext, 0) + 2 * 240 == 1376
    assert 2 * sum(rud_sig_f_calls(d_ext, s) + 240 for s in range(W - 2)) == 10080
    assert 2 * sum(4 * rud_sig_f_calls(d_ext, s) + 2 * 240 for s in range(W - 2)) == 26880

    # 4. R_compress KFORGE committed-TQUERY and CBV F/H_grind calls
    # shrincs_wots_verify: 1 H_grind + 240 F + 1 T_sf (exact committed TQUERY tweak pk_adrs)
    # digest_of mst == digest_of m: 2 H_grind
    # complete_ends mst != complete_ends m: 2 H_grind + 480 F
    # cp_cko(0, encode(complete_ends mst)): 1 H_grind + 240 F + 1 CHECK
    r_compress_cbv_f = 240 + 480 + 240
    r_compress_cbv_hgrind = 1 + 2 + 2 + 1
    assert r_compress_cbv_f == 960 and r_compress_cbv_hgrind == 6
    print(f"\n=== 4. R_compress KFORGE per compression-collision call ===")
    print(
        f"  committed TQUERY T_sf via shrincs_wots_verify = 1 + CHECK = 1 -> 2 charged SMTCR_rom calls/KFORGE"
    )
    print(f"  CBV re-evaluations: {r_compress_cbv_f} F calls (4x complete_ends) + {r_compress_cbv_hgrind} H_grind calls")
    print("\nALL ASSERTIONS PASSED.")


if __name__ == "__main__":
    main()
