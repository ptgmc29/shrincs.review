#!/usr/bin/env python3
"""Clean-room verification of FND-158546 against PIN-R4-sa-lean-1 (commit 70b8733c).

Verifies:
  1. Scheme/Params.lean Params.Valid (L91-107) omits pairwise distinctness of the five
     tweakable-hash member arities [1, 2, P.k, P.lsl, P.lsf].
  2. Concrete parameter sets satisfying EVERY clause of Params.Valid collapse members
     of Primitives.collection (F, H, ThK, ThLsl, ThLsf):
       - P = (n=8, lgw=4, c=16, d=5, hp=9, k=10, a=13, hsf=255) -> P.lsf = 2 (ThLsf == H)
       - P = (n=16, lgw=8, c=16, d=5, hp=9, k=10, a=13, hsf=255) -> P.lsf = 2 (ThLsf == H)
       - P = (n=8, lgw=8, ...) -> P.lsf = 1 (ThLsf == F)
       - P.k in {1, 2, P.lsf, P.lsl} -> ThK collides with F / H / ThLsf / ThLsl.
  3. At P.lsf = 2, Fxmss/Members.lean thExcl (L61-65) merges H and ThLsf over the disjoint
     sum (Y x Y) + Vector Y 2, and Notions/TCRExcl.lean SMTCRExcl_IsCollision (L162-168)
     checks t* in Omega(t_j) (reflexive at t* = t_j), m* != m_j in the sum type, and
     thExcl.eval(pk, t_j, m_j) == thExcl.eval(pk, t*, m*).
  4. A 1-query adversary querying (t, inl(y0, y1)) and outputting (0, t, inr([y0, y1]))
     wins SM-TCR-EXCL with probability 1.0 (100/100 independent random oracles), making
     the SMTCRExcl_Succ term on the RHS of Fxmss.Rom.theorem_4_2 trivially 1.
"""

import hashlib
import math
from dataclasses import dataclass
from typing import Any, List, Tuple


@dataclass(frozen=True)
class Params:
    n: int
    lgw: int
    c: int
    d: int
    hp: int
    k: int
    a: int
    hsf: int

    @property
    def lsf(self) -> int:
        return self.n // self.lgw

    @property
    def w(self) -> int:
        return 1 << self.lgw

    @property
    def lsl(self) -> int:
        len1 = self.n // self.lgw
        max_csum = len1 * (self.w - 1)
        len2 = (max_csum.bit_length() - 1) // self.lgw + 1
        return len1 + len2

    def is_valid(self) -> bool:
        # Exact 11 clauses of Scheme/Params.lean Params.Valid (L91-107)
        return (
            self.n > 0
            and self.n % 8 == 0
            and self.lgw > 0
            and self.n % self.lgw == 0
            and self.c % 8 == 0
            and self.d > 0
            and self.hp > 0
            and self.a > 0
            and self.k > 0
            and self.hsf > 0
            and self.hsf <= 255
        )

    def member_lengths(self) -> List[int]:
        return [1, 2, self.k, self.lsl, self.lsf]


def ideal_th(seed: bytes, pk: bytes, adrs: bytes, xs: Tuple[bytes, ...]) -> bytes:
    h = hashlib.sha256()
    h.update(seed + pk + adrs + len(xs).to_bytes(4, "big"))
    for x in xs:
        h.update(x)
    return h.digest()[:16]


def th_excl_eval(seed: bytes, pk: bytes, adrs: bytes, msg: Tuple[str, Any]) -> bytes:
    # Matches Fxmss/Members.lean L61-65:
    #   .inl (l, r) => pr.H pk a l r        = pr.Th pk a [l, r]
    #   .inr v      => pr.ThLsf pk a v      = pr.Th pk a v.toList
    tag, payload = msg
    if tag == "inl":
        l, r = payload
        return ideal_th(seed, pk, adrs, (l, r))
    elif tag == "inr":
        return ideal_th(seed, pk, adrs, tuple(payload))
    raise ValueError(tag)


def sm_tcr_excl_is_collision(seed: bytes, pk: bytes, Q: List[Tuple[bytes, Tuple[str, Any]]], out: Tuple[int, bytes, Tuple[str, Any]]) -> bool:
    idx, t_star, m_star = out
    if not (0 <= idx < len(Q)):
        return False
    t_j, m_j = Q[idx]
    # shrincsX.Omega is reflexive: t_j in Omega(t_j)
    in_omega = (t_star == t_j)
    distinct_sum_elems = (m_star != m_j)
    same_eval = (th_excl_eval(seed, pk, t_j, m_j) == th_excl_eval(seed, pk, t_star, m_star))
    return in_omega and distinct_sum_elems and same_eval


def main() -> None:
    # Check concrete SHRINCS params (safe) vs colliding Params.Valid instances
    shrincs = Params(n=128, lgw=4, c=16, d=5, hp=9, k=10, a=13, hsf=255)
    assert shrincs.is_valid() and len(set(shrincs.member_lengths())) == 5
    print(f"[0] Concrete SHRINCS: valid={shrincs.is_valid()}, lengths={shrincs.member_lengths()} (nodup=True)")

    witnesses = [
        ("ThLsf==H (n=8, lgw=4)", Params(n=8, lgw=4, c=16, d=5, hp=9, k=10, a=13, hsf=255)),
        ("ThLsf==H (n=16, lgw=8)", Params(n=16, lgw=8, c=16, d=5, hp=9, k=10, a=13, hsf=255)),
        ("ThLsf==F (n=8, lgw=8)", Params(n=8, lgw=8, c=16, d=5, hp=9, k=10, a=13, hsf=255)),
        ("ThK==F (k=1)", Params(n=128, lgw=4, c=16, d=5, hp=9, k=1, a=13, hsf=255)),
        ("ThK==H (k=2)", Params(n=128, lgw=4, c=16, d=5, hp=9, k=2, a=13, hsf=255)),
        ("ThK==ThLsf (k=32)", Params(n=128, lgw=4, c=16, d=5, hp=9, k=32, a=13, hsf=255)),
        ("ThK==ThLsl (k=35)", Params(n=128, lgw=4, c=16, d=5, hp=9, k=35, a=13, hsf=255)),
    ]
    print("[1] Colliding Params.Valid witnesses:")
    for label, p in witnesses:
        lens = p.member_lengths()
        nodup = (len(set(lens)) == len(lens))
        assert p.is_valid() and not nodup
        print(f"    {label:24s}: valid={p.is_valid()}, lengths={lens}, nodup={nodup}")

    # Deterministic 1-query SM-TCR-EXCL adversary at P.lsf = 2 over 100 random oracles
    p_attack = witnesses[0][1]
    assert p_attack.lsf == 2
    wins = 0
    trials = 100
    t_fixed = b"\x00" * 22
    y0 = b"\x11" * 16
    y1 = b"\x22" * 16
    for i in range(trials):
        seed = f"ideal-ro-trial-{i}".encode()
        pk = hashlib.sha256(f"pk-{i}".encode()).digest()[:16]
        # Stage 1: 1 query (t_fixed, Sum.inl (y0, y1))
        Q = [(t_fixed, ("inl", (y0, y1)))]
        # Stage 2: output (0, t_fixed, Sum.inr [y0, y1])
        out = (0, t_fixed, ("inr", [y0, y1]))
        if sm_tcr_excl_is_collision(seed, pk, Q, out):
            wins += 1

    assert wins == trials
    print(f"[2] 1-query SMTCRExclAdversary on probExcl at P.lsf=2 (n=8, lgw=4): "
          f"wins={wins}/{trials} (SMTCRExcl_Succ = {wins / trials:.1f})")


if __name__ == "__main__":
    main()
