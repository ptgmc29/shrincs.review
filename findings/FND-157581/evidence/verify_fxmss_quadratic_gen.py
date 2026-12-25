#!/usr/bin/env python3
"""Clean-room verification of r_compress_encode and quadratic GEN bookkeeping across FXMSS reductions.

Verifies:
  1. r_compress_encode injectivity and byte sizing (fxmss/leaf/compress/pure.v:27-45).
  2. Exact per-leaf and full-tree (d=64 balanced, 2^64 leaves) pre-reveal oracle query counts
     for all stateful FXMSS reductions (fxmss_R_compress, fxmss_R_chain_tcr, fxmss_R_chain_pre,
     fxmss_R_ud, fxmss_R_grind, fxmss_R_tree, fxmss_R_paired) and their shrincs_R_sf_* wrappers.
  3. Exact O(N^2) linear `t \\notin tws`, `rcons tws t`, and sorted-fmap `setm` operation counts
     inside SMTCR_game, SMPRE_game, SMUD_game, STCRP_option_game, and TCRX_game (proof/games.v),
     plus non-short-circuiting 2^80 filter evaluation in STCRP_option_game.SQUERY.
"""

from __future__ import annotations
import math

LEAVES_D64 = 1 << 64
WOTS_C_CHAINS = 32
WOTS_C_W = 16
WOTS_C_SUM = 240
WOTS_C_COUNTER_MAX = 65536


def r_compress_encode(xs: list[bytes]) -> bytes:
    """Exact model of fxmss/leaf/compress/pure.v:27-28: flatten [seq tval x | x <- xs]."""
    for x in xs:
        assert len(x) == 16
    return b"".join(xs)


def tri(n: int) -> int:
    return n * (n - 1) // 2


def log2_int(n: int) -> float:
    return math.log2(n) if n > 0 else float("-inf")


def verify_target_chains_bounds() -> tuple[int, int]:
    """Verify exact TQUERY count per ground leaf in lib/chain/target_loops.v:35-42."""
    # For each digit d in 0..15:
    #   d == 0 => 0 + (15 - 0) = 15 queries
    #   d >  0 => 1 + (15 - d) = 16 - d queries
    # For sum(d_i) == 240 with z zeros (0 <= z <= 16):
    #   total = 15*z + 16*(32 - z) - 240 = 272 - z in [256, 272].
    def count_queries(ds: list[int]) -> int:
        assert len(ds) == WOTS_C_CHAINS and sum(ds) == WOTS_C_SUM
        total = 0
        for d in ds:
            assert 0 <= d < WOTS_C_W
            total += (1 if d > 0 else 0) + (WOTS_C_W - 1 - d)
        return total

    # Extreme 1: 16 zeros and 16 fifteens => z = 16 => 256 queries
    ds_min = [0] * 16 + [15] * 16
    # Extreme 2: all positive (e.g., 16 sevens + 16 eights) => z = 0 => 272 queries
    ds_max = [7] * 16 + [8] * 16
    q_min = count_queries(ds_min)
    q_max = count_queries(ds_max)
    assert q_min == 256 and q_max == 272

    # Check pre_chains (lib/chain/pre_loops.v:24-31): 1 PQUERY per d > 0
    pre_min = sum(1 for d in ds_min if d > 0)
    pre_max = sum(1 for d in ds_max if d > 0)
    assert pre_min == 16 and pre_max == 32
    return q_min, q_max


def simulate_game_bookkeeping(n: int, double_notin: bool = False, has_tgts: bool = True) -> dict[str, int]:
    """Exact small-n simulation of proof/games.v TQUERY/PQUERY/UQUERY/SQUERY/XQUERY."""
    tws: list[int] = []
    notin_cmp = 0
    rcons_steps = 0
    setm_steps = 0
    for i in range(n):
        notin_cmp += len(tws) * (2 if double_notin else 1)
        if has_tgts:
            setm_steps += len(tws)  # sorted-fmap insertion of key (size tws) = i
        rcons_steps += len(tws) + 1
        tws.append(i)
    assert notin_cmp == tri(n) * (2 if double_notin else 1)
    assert rcons_steps == n * (n + 1) // 2
    assert setm_steps == (tri(n) if has_tgts else 0)
    return {"notin": notin_cmp, "rcons": rcons_steps, "setm": setm_steps}


def main() -> None:
    # 1. Verify r_compress_encode (TASK-036723)
    nodes = [bytes([i]) * 16 for i in range(WOTS_C_CHAINS)]
    enc = r_compress_encode(nodes)
    assert len(enc) == WOTS_C_CHAINS * 16 == 512
    assert r_compress_encode(nodes[:1]) != r_compress_encode(nodes[1:2])

    # 2. Verify chain bounds and small-n exact bookkeeping formulas
    tcr_min_leaf, tcr_max_leaf = verify_target_chains_bounds()
    for n in (0, 1, 5, 32, 100):
        simulate_game_bookkeeping(n, double_notin=False, has_tgts=True)
        simulate_game_bookkeeping(n, double_notin=False, has_tgts=False)
        simulate_game_bookkeeping(n, double_notin=True, has_tgts=True)

    # 3. Exact d=64 GEN counts across all 7 stateful FXMSS reductions (q_s = q_h = 0)
    rows = [
        # (name, game, N, mult_notin, has_tgts, legs)
        ("fxmss_R_compress", "SMTCR_game", LEAVES_D64, 1, True, 1),
        ("fxmss_R_chain_tcr (min ground)", "SMTCR_game", LEAVES_D64 * tcr_min_leaf, 1, True, 1),
        ("fxmss_R_chain_tcr (max ground)", "SMTCR_game", LEAVES_D64 * tcr_max_leaf, 1, True, 1),
        ("fxmss_R_chain_pre (min ground)", "SMPRE_game", LEAVES_D64 * 16, 1, True, 1),
        ("fxmss_R_chain_pre (max ground)", "SMPRE_game", LEAVES_D64 * 32, 1, True, 1),
        ("fxmss_R_ud (1 leg)", "SMUD_game", LEAVES_D64 * 32, 1, False, 1),
        ("fxmss_R_ud (all 14 legs)", "SMUD_game", LEAVES_D64 * 32, 1, False, 14),
        ("fxmss_R_grind", "STCRP_option_game", LEAVES_D64, 1, True, 1),
        ("fxmss_R_tree", "SMTCR_game", LEAVES_D64 - 1, 1, True, 1),
        ("fxmss_R_paired", "TCRX_game", 2 * LEAVES_D64 - 1, 2, True, 1),
    ]

    print("=== STATEFUL FXMSS GEN QUADRATIC BOOKKEEPING (d=64, q_s=q_h=0) ===")
    for name, game, n, mult_notin, has_tgts, legs in rows:
        notin = legs * mult_notin * tri(n)
        rcons = legs * (n * (n + 1) // 2)
        setm = legs * (tri(n) if has_tgts else 0)
        total = notin + rcons + setm
        ratio = total / (1 << 128)
        print(
            f"{name:32s} [{game:17s}] N=2^{log2_int(n):5.2f} "
            f"notin=2^{log2_int(notin):6.2f} rcons=2^{log2_int(rcons):6.2f} "
            f"total=2^{log2_int(total):6.2f} ({ratio:9.2f}x of 2^128)"
        )
        assert total > (1 << 128), f"{name} total did not exceed 2^128"

    # 4. STCRP_option_game.SQUERY non-short-circuiting filter cost at GEN (proof/games.v:619-621)
    grind_filter_hashes = LEAVES_D64 * WOTS_C_COUNTER_MAX
    assert grind_filter_hashes == (1 << 80)
    print(f"\nSTCRP_option_game.SQUERY filter evaluations at GEN (d=64): 2^{log2_int(grind_filter_hashes):.2f} H_grind calls")
    print("\nALL ASSERTIONS PASSED")


if __name__ == "__main__":
    main()
