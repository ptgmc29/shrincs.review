#!/usr/bin/env python3
"""Exhaustive finite counterexample verifying FND-158122.

Domain: X1 = {False, True}, X2 = {False, True}, Y = {0, 1} (ZMod 2), E = Bool x Bool,
s = 1, b = True (game 1), m = False, pad(False) = True (!= False), n = 1 added call.

Adversary A makes 0 signing calls, queries H(False, True) and H(True, True) into
e = (H(False, True) == 1, H(True, True) == 1), and outputs m = False (leaving n = 1
added call on slice True).

Reduction B.verify(False):
  - Measures e = (e1, e2). If not (e1 and e2), returns 0 with 0 queries.
  - If e1 and e2, queries H'(False, True) and H'(True, True) and returns 1 iff
    H'(False, True) == 0 and H'(True, True) == 0.

Verifies over all 16 initial oracles H : Bool x Bool -> {0, 1}:
  1. Every oracle H' producible from H by n = 1 added call on slice True modifies
     at most 1 point in X1 x {True} (4 possible (x1, y') outcomes per H; 64 total).
  2. For all 16 oracles H and all 64 reachable (H, H') pairs, verify(H', e(H)) == 0
     == verify(H, e(H)), so before-order and after-order output probabilities are
     both identically 0 (across Reduction, ReductionK, and RetReduction).
  3. Yet VerifyStableOn quantifies over all 4 oracles H' differing from H only on
     X1 x {True} without the cardinality bound |{x1 | H'(x1, True) != H(x1, True)}| <= 1,
     and fails on all 4 initial oracles with H(False, True) == H(True, True) == 1 via
     the unreachable Hamming-distance-2 oracle H' setting both points to 0 (output 1 != 0).
"""

import itertools
from typing import Dict, Tuple

Point = Tuple[bool, bool]
Oracle = Dict[Point, int]
POINTS = [(False, False), (True, False), (False, True), (True, True)]


def all_oracles():
    for bits in itertools.product((0, 1), repeat=4):
        yield dict(zip(POINTS, bits))


def hamming(h1: Oracle, h2: Oracle) -> int:
    return sum(1 for p in POINTS if h1[p] != h2[p])


def run_adv_e(h: Oracle) -> Tuple[bool, bool]:
    return (h[(False, True)] == 1, h[(True, True)] == 1)


def verify_prob(h_prime: Oracle, e: Tuple[bool, bool]) -> int:
    if not (e[0] and e[1]):
        return 0
    return 1 if (h_prime[(False, True)] == 0 and h_prime[(True, True)] == 0) else 0


def reachable_after_one_call(h: Oracle, pad_slice: bool):
    """Exact multiset of 4 oracles produced by 1 Repro_1 / Repro_1^ret call on pad_slice."""
    out = []
    for x1 in (False, True):
        for y_new in (0, 1):
            hp = dict(h)
            hp[(x1, pad_slice)] = y_new
            out.append((x1, y_new, hp))
    return out


def slice_arbitrary_oracles(h: Oracle, pad_slice: bool):
    """All oracles satisfying the VerifyStableOn guard: H'(x) != H(x) -> x.2 == pad_slice."""
    out = []
    for hp in all_oracles():
        if all(hp[p] == h[p] for p in POINTS if p[1] != pad_slice):
            out.append(hp)
    return out


def main() -> None:
    oracles = list(all_oracles())
    assert len(oracles) == 16

    total_reachable_checks = 0
    max_reachable_gap = 0.0
    before_sum = 0.0
    after_sum = 0.0
    failing_verifystableon = []

    for h in oracles:
        e = run_adv_e(h)
        p_after = verify_prob(h, e)
        after_sum += p_after

        reach = reachable_after_one_call(h, True)
        assert len(reach) == 4
        p_before = sum(verify_prob(hp, e) for _, _, hp in reach) / len(reach)
        before_sum += p_before

        for _, _, hp in reach:
            total_reachable_checks += 1
            assert hamming(h, hp) <= 1
            gap = abs(verify_prob(hp, e) - p_after)
            if gap > max_reachable_gap:
                max_reachable_gap = gap

        # Check VerifyStableOn's full-slice universal quantifier (no Hamming <= 1 guard)
        bad_witnesses = []
        for hp in slice_arbitrary_oracles(h, True):
            if verify_prob(hp, e) != p_after:
                bad_witnesses.append((hp, hamming(h, hp), verify_prob(hp, e)))
        if bad_witnesses:
            failing_verifystableon.append((h, p_after, bad_witnesses))

    repro_before = before_sum / len(oracles)
    repro_after = after_sum / len(oracles)

    print(f"initial_oracles={len(oracles)}")
    print(f"reachable_pairs_checked={total_reachable_checks}")
    print(f"max_reachable_prob_gap={max_reachable_gap}")
    print(f"reproProb_before={repro_before}, reproProb_after={repro_after}")
    print(f"verifystableon_failing_initial_oracles={len(failing_verifystableon)}/{len(oracles)}")

    assert max_reachable_gap == 0.0
    assert repro_before == 0.0 and repro_after == 0.0
    assert len(failing_verifystableon) == 4

    for idx, (h, p_after, wits) in enumerate(failing_verifystableon, 1):
        assert len(wits) == 1
        hp, dist, p_hp = wits[0]
        assert dist == 2 and p_after == 0 and p_hp == 1
        h_vec = [h[p] for p in POINTS]
        hp_vec = [hp[p] for p in POINTS]
        print(f"  fail[{idx}]: H={h_vec} -> H'={hp_vec} (hamming={dist} > n=1), "
              f"verify(H)={p_after}, verify(H')={p_hp}")


if __name__ == "__main__":
    main()
