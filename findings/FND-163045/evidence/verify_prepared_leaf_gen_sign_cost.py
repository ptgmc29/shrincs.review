#!/usr/bin/env python3
"""Clean-room cost verifier for PIN-R4-libshrincs-full inner stateful leaf reductions.

Mirrors the exact Rocq definitions at SHRINCS/libshrincs commit
8d3798fe60f03e12ad71669e55e1e993d7737029:
  - fxmss/leaf/commitments.v: leaf_digest_total (L20-22), leaf_committed_digest (L24-26)
  - fxmss/leaf/prepared.v: prepared_leaf_sign (L82-92)
  - fxmss/leaf/compress/reduction.v: r_compress_gen (L45-58), r_compress_check (L60-71)
  - fxmss/leaf/grind/reduction.v: r_grind_gen (L148-159), r_grind_check (L160-173)
  - fxmss/leaf/chain_tcr/reduction.v: r_chain_tcr_gen (L60-72), r_chain_tcr_check (L74-88)
  - fxmss/leaf/chain_pre/reduction.v: r_chain_pre_gen (L65-79), r_chain_pre_check (L81-95)
  - fxmss/leaf/context.v: leaf_ctx_ud_gen (L454-469), leaf_ctx_ud_sign (L471-477),
                          leaf_ctx_ud_check (L479-488)
  - fxmss/leaf/prepare.v: leaf_grind_batch (L38-40)
  - fxmss/games.v: shrincs_fxmss_digest_table (L45-46), shrincs_fxmss_schedule (L71-74)
"""

import math
import random


def shrincs_fxmss_schedule_balanced(d: int):
    """Balanced depth-d leaf schedule: [(255 - d, q) for q in 0..2^d - 1]."""
    n = 1 << d
    return [(255 - d, q) for q in range(n)]


def fmap_getm_visits(sorted_fmap, key):
    """Linear scan of a sorted extructures fmap association list until key."""
    visits = 0
    for k, v in sorted_fmap:
        visits += 1
        if k == key:
            return v, visits
    return None, visits


def simulate_gen_getm(d: int, permute_fmap: bool = False):
    """Simulate GEN Pass 1 (leaf_digest_total) + Pass 2 (batch leaf_committed_digest)."""
    sched = shrincs_fxmss_schedule_balanced(d)
    fmap_keys = list(sched)
    if permute_fmap:
        rng = random.Random(42 + d)
        rng.shuffle(fmap_keys)
    sd = [(k, f"md_{k[1]}") for k in fmap_keys]

    # Pass 1: #assert leaf_digest_total (shrincs_fxmss_schedule sp) sd
    pass1_visits = 0
    for a in sched:
        val, v = fmap_getm_visits(sd, a)
        assert val is not None
        pass1_visits += v

    # Pass 2: batch loop calling leaf_committed_digest sd a for each a in schedule
    pass2_visits = 0
    for a in sched:
        val, v = fmap_getm_visits(sd, a)
        assert val is not None
        pass2_visits += v

    return pass1_visits, pass2_visits


def simulate_sign_steps(d: int, q_s: int):
    """Simulate prepared_leaf_sign / leaf_ctx_ud_sign over q_s sequential SIGN queries."""
    n = 1 << d
    assert 0 <= q_s <= n
    entries = [f"entry_{i}" for i in range(n)]
    slog = []

    sched_elems = 0
    slog_scans = 0
    nth_hops = 0

    for j in range(q_s):
        # 1. #assert j < size (shrincs_fxmss_schedule st.2)
        sched = shrincs_fxmss_schedule_balanced(d)
        sched_elems += len(sched)
        assert j < len(sched)

        # 2. #assert j \notin slog ; #put slog := j :: slog
        for prev in slog:
            slog_scans += 1
            assert prev != j
        slog.insert(0, j)

        # 3. nth default entries j
        nth_hops += j
        _ = entries[j]

    return sched_elems, slog_scans, nth_hops


def simulate_check_steps(d: int, q_idx: int):
    """Simulate r_*_check / leaf_ctx_ud_check at leaf index q_idx."""
    sched = shrincs_fxmss_schedule_balanced(d)
    sd = [(k, f"md_{k[1]}") for k in sched]
    # 1. #assert q.1 < size (shrincs_fxmss_schedule st.2)
    sched_elems = len(sched)
    assert q_idx < sched_elems
    # 2. nth default entries q.1
    nth_hops = q_idx
    # 3. leaf_committed_digest sd (leaf_coord_at st.2 q.1)
    _, getm_visits = fmap_getm_visits(sd, sched[q_idx])
    return sched_elems, nth_hops, getm_visits


def main():
    print("=== 1. Exact simulation vs closed-form formulas (balanced d = 1..5) ===")
    for d in range(1, 6):
        n = 1 << d
        p1, p2 = simulate_gen_getm(d, permute_fmap=False)
        p1_shuf, p2_shuf = simulate_gen_getm(d, permute_fmap=True)
        expected_pass = n * (n + 1) // 2
        assert p1 == expected_pass and p2 == expected_pass
        assert p1_shuf == expected_pass and p2_shuf == expected_pass

        for q_s in (0, 1, n // 2, n):
            se, sl, nh = simulate_sign_steps(d, q_s)
            assert se == q_s * n
            assert sl == q_s * (q_s - 1) // 2
            assert nh == q_s * (q_s - 1) // 2
            assert se + sl + nh == q_s * n + q_s * (q_s - 1)

        cse, cnh, cgv = simulate_check_steps(d, n - 1)
        assert cse == n and cnh == n - 1 and cgv == n
        assert cse + cnh + cgv == 3 * n - 1

        print(
            f"d={d} (N={n:2d}): GEN getm=({p1}+{p2}={p1+p2}, perm-invariant ok); "
            f"SIGN(q_s=N)=({n*n}+{n*(n-1)//2}+{n*(n-1)//2}={2*n*n - n}); "
            f"CHECK(max)={cse+cnh+cgv}"
        )

    print("\n=== 2. Exact balanced depth d = 64 (N = 2^64) operation counts ===")
    d = 64
    n = 1 << d
    gen_pass1 = n * (n + 1) // 2
    gen_pass2 = n * (n + 1) // 2
    gen_total = gen_pass1 + gen_pass2
    assert gen_total == (1 << 128) + (1 << 64)

    check_max = 3 * n - 1
    assert check_max == 3 * (1 << 64) - 1

    print(f"N = 2^64 = {n}")
    print(f"GEN Pass 1 (leaf_digest_total):      {gen_pass1} (log2 = {math.log2(gen_pass1):.4f})")
    print(f"GEN Pass 2 (leaf_committed_digest):  {gen_pass2} (log2 = {math.log2(gen_pass2):.4f})")
    print(f"GEN total per reduction (q_s = 0!):  {gen_total} (log2 = {math.log2(gen_total):.4f})")
    print(f"GEN total across 18 stateful legs:   {18 * gen_total} (log2 = {math.log2(18 * gen_total):.4f})")
    print(f"CHECK max per forgery (q.1=2^64-1):  {check_max} (log2 = {math.log2(check_max):.4f})")

    print("\n--- Per-reduction totals across signing budgets q_s (d = 64) ---")
    print(
        f"{'q_s':>10} | {'SIGN steps':>39} | {'log2(SIGN)':>10} | "
        f"{'GEN+SIGN':>39} | {'log2(G+S)':>9} | {'(G+S)/2^128':>11} | {'18-leg log2':>11}"
    )
    two128 = 1 << 128
    for label, q_s in [("0", 0), ("1", 1), ("256", 256), ("2^40", 1 << 40), ("2^64", n)]:
        sign_sched = q_s * n
        sign_slog = q_s * (q_s - 1) // 2
        sign_nth = q_s * (q_s - 1) // 2
        sign_total = sign_sched + sign_slog + sign_nth
        assert sign_total == q_s * n + q_s * (q_s - 1)
        combined = gen_total + sign_total
        log_sign = f"{math.log2(sign_total):.4f}" if sign_total > 0 else "-inf"
        ratio = combined / two128
        log_18 = math.log2(18 * combined)
        print(
            f"{label:>10} | {sign_total:>39} | {log_sign:>10} | "
            f"{combined:>39} | {math.log2(combined):>9.4f} | {ratio:>10.4f}x | {log_18:>11.4f}"
        )

    print("\nALL ASSERTIONS PASSED.")


if __name__ == "__main__":
    main()
