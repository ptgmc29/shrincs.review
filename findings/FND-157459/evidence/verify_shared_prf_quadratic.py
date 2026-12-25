#!/usr/bin/env python3
"""Clean-room verification of shared-PRF schedule sizes and quadratic GEN cost in SHRINCS/libshrincs.

Verifies exact FQUERY counts, linear PRF_game membership/rcons scans, MathComp fmap
sorted-list insertion counts in R_prf_memo and shrincs_prf_table, and FXMSS tree hash
counts for shrincs_R_prf and fxmss_R_prf at PIN-R4-libshrincs-full (8d3798fe).
"""

from __future__ import annotations
import math

WOTS_C_CHAIN_COUNT = 32
WOTS_C_CHAIN_STEPS = 16  # 16 F calls per chain (positions 0..15) + 1 T_sf = 513 SHA-256/leaf
WOTS_C_LEAF_HASHES = WOTS_C_CHAIN_COUNT * WOTS_C_CHAIN_STEPS + 1  # 513

SLH_WOTS_COUNT = (1 << 45) + (1 << 36) + (1 << 27) + (1 << 18) + (1 << 9)
SLH_WOTS_CHAINS = 35
SLH_FORS_SECRET_COUNT = (1 << 45) * 10 * (1 << 13)

N_SL_WOTS = SLH_WOTS_COUNT * SLH_WOTS_CHAINS
N_SL_FORS = SLH_FORS_SECRET_COUNT
N_SL_TOTAL = N_SL_WOTS + N_SL_FORS


def tri(n: int) -> int:
    """Exact sum_{i=0}^{n-1} i = n*(n-1)/2."""
    return n * (n - 1) // 2


def log2_int(n: int) -> float:
    return math.log2(n) if n > 0 else float("-inf")


def simulate_exact_small(n: int) -> tuple[int, int, int]:
    """Exact operation counter on small n confirming closed-form formulas for:
    (1) PRF_game `m \\notin ms` equality checks on distinct inputs,
    (2) PRF_game `rcons ms m` list-node traversals,
    (3) worst-case sorted-list `setm` scan steps across n distinct inserts.
    """
    ms: list[int] = []
    notin_checks = 0
    rcons_steps = 0
    setm_steps = 0
    fmap_keys: list[int] = []
    for m in range(n):
        # m \notin ms scans all len(ms) entries before confirming absence
        notin_checks += len(ms)
        # rcons ms m traverses all len(ms) cons cells and allocates 1 tail cell
        rcons_steps += len(ms) + 1
        ms.append(m)
        # Sorted-list insertion in increasing key order scans all len(fmap_keys) entries
        setm_steps += len(fmap_keys)
        fmap_keys.append(m)
    assert notin_checks == tri(n)
    assert rcons_steps == n * (n + 1) // 2
    assert setm_steps == tri(n)
    return notin_checks, rcons_steps, setm_steps


def main() -> None:
    # Verify exact closed forms against simulation on small instances
    for n in (0, 1, 2, 10, 64, 257):
        simulate_exact_small(n)

    # Minimum legal balanced setup: d = 1 (2 stateful leaves)
    n_sf_d1 = 2 * WOTS_C_CHAIN_COUNT
    n_full_d1 = n_sf_d1 + N_SL_TOTAL

    # Maximum legal balanced setup: d = 64 (2^64 stateful leaves)
    n_sf_d64 = (1 << 64) * WOTS_C_CHAIN_COUNT
    n_full_d64 = n_sf_d64 + N_SL_TOTAL

    # fxmss_R_prf at d = 64 (+1 pin query at fxmss/prf/reduction.v:96)
    n_fxmss_d64 = n_sf_d64 + 1
    leaves_d64 = 1 << 64

    # Tree hashing at GEN for d = 64: 2^64 leaves * 513 + (2^64 - 1) internal H calls
    fxmss_tree_hashes_d64 = leaves_d64 * WOTS_C_LEAF_HASHES + (leaves_d64 - 1)

    print("=== EXACT SHARED-PRF SCHEDULE SIZES ===")
    print(f"SLH WOTS+TW queries  : {N_SL_WOTS:,} (2^{log2_int(N_SL_WOTS):.2f})")
    print(f"SLH FORS queries     : {N_SL_FORS:,} (2^{log2_int(N_SL_FORS):.2f})")
    print(f"SLH total queries    : {N_SL_TOTAL:,} (2^{log2_int(N_SL_TOTAL):.2f})")
    print(f"shrincs_R_prf (d=1)  : {n_full_d1:,} (2^{log2_int(n_full_d1):.2f})")
    print(f"shrincs_R_prf (d=64) : {n_full_d64:,} (2^{log2_int(n_full_d64):.2f})")
    print(f"fxmss_R_prf   (d=64) : {n_fxmss_d64:,} (2^{log2_int(n_fxmss_d64):.2f})")

    print("\n=== QUADRATIC BOOKKEEPING COST AT GEN (q_s = q_h = 0) ===")
    for label, n in [
        ("shrincs_R_prf (d=1, minimum legal)", n_full_d1),
        ("shrincs_R_prf (d=64, maximum legal)", n_full_d64),
        ("fxmss_R_prf   (d=64, maximum legal)", n_fxmss_d64),
    ]:
        c_notin = tri(n)
        c_rcons = n * (n + 1) // 2
        ratio_vs_128 = c_notin / (1 << 128)
        print(
            f"{label}:\n"
            f"  PRF_game `m \\notin ms` comparisons : {c_notin:.4e} (2^{log2_int(c_notin):.2f}, {ratio_vs_128:.2f}x of 2^128)\n"
            f"  PRF_game `rcons` traversals        : {c_rcons:.4e} (2^{log2_int(c_rcons):.2f})\n"
            f"  R_prf_memo / shrincs_prf_table O(N^2) sorted-fmap steps ~ 2^{log2_int(c_notin):.2f}"
        )

    print(
        f"\nFXMSS Merkle tree hashing at GEN (d=64): {fxmss_tree_hashes_d64:.4e} "
        f"(2^{log2_int(fxmss_tree_hashes_d64):.2f} SHA-256 calls)"
    )

    # Merkle-Damgard 256-bit internal-state birthday term at p = n_full_d64
    md_birthday_log2 = 2 * log2_int(n_full_d64) - 257.0
    print(
        f"Unmodeled MD 256-bit state birthday floor p^2/2^257 at p=2^{log2_int(n_full_d64):.2f}: "
        f"2^{md_birthday_log2:.2f} (exceeds 2^-128 by {md_birthday_log2 + 128:.2f} bits)"
    )

    # Key assertions
    assert n_sf_d64 == 1 << 69
    assert n_full_d64 == (1 << 69) + SLH_WOTS_COUNT * 35 + SLH_FORS_SECRET_COUNT
    assert tri(n_full_d64) > (1 << 137)
    assert tri(n_fxmss_d64) >= (1 << 137)
    assert tri(n_full_d1) > (1 << 121)
    assert fxmss_tree_hashes_d64 == (1 << 64) * 514 - 1
    assert md_birthday_log2 > -119.5
    print("\nALL ASSERTIONS PASSED")


if __name__ == "__main__":
    main()
