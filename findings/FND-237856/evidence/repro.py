#!/usr/bin/env python3
"""Exact discrete Geometric + Negative-Binomial verification of reconcile.py custom(q) p99."""
import math
from functools import cache
from math import ceil, comb, exp, expm1, lgamma, log, log1p, log2


@cache
def subsets_all(t, max_k=16, max_m=200):
    out = [{} for _ in range(max_k + 1)]
    out[0][1] = 1.0
    if t == 1:
        out[1][0] = 1.0
        return out
    half = 1 << (t.bit_length() - 2)
    left = min(2 * half, t - half)
    right = t - left
    a, b = subsets_all(left, max_k, max_m), subsets_all(right, max_k, max_m)
    for k in range(1, min(max_k, t) + 1):
        acc = {}
        for i in range(max(0, k - right), min(k, left) + 1):
            for ma, va in a[i].items():
                for mb, vb in b[k - i].items():
                    if ma + mb <= max_m:
                        acc[ma + mb] = acc.get(ma + mb, 0.0) + va * vb
        out[k] = acc
    return out


def pors_trials(k, t, m):
    distinct = math.prod(1.0 - i / t for i in range(k)) * (1.0 - (2**32 % t) / 2**32) ** k
    s = sum(v for ms, v in subsets_all(t)[k].items() if ms <= m)
    return comb(t, k) / max(s, 1e-100) / distinct


def wots_trials(w, l, total):
    return 2**128 / sum(
        (-1) ** j * comb(l, j) * comb(total - j * w + l - 1, l - 1)
        for j in range(total // w + 1)
    )


def security(load, k, t, pors):
    mean, total = 2.0**load, 0.0
    for r in range(1, int(2 * mean) + 100):
        hit = (
            log(comb(min(t, k * r), k) / comb(t, k))
            if pors
            else k * log(-expm1(r * log1p(-k / t)))
        )
        total += exp(hit - mean + r * log(mean) - lgamma(r + 1))
    return -log2(total)


def blocks(n):
    return ceil((31 + 16 * n) / 64)


def heights(h, d):
    return [(h + d - 1 - i) // d for i in range(d)]


def tree(h, w, l):
    return 2**h * (l * w + blocks(l) + 1) - 1


def exact_discrete_survival(B, c_P, p_P, c_W, p_W, d):
    """Exact Pr[c_P * G_P + c_W * sum_{i=1}^d G_{W,i} > B] for independent geometric searches."""
    if B <= 0:
        return 1.0
    n_max = int(math.floor(B / c_W))
    lpW, lqW, lqP, lgd = log(p_W), log1p(-p_W), log1p(-p_P), lgamma(d)
    cdf_W, weighted = 0.0, 0.0
    for n in range(d, n_max + 1):
        lp = lgamma(n) - lgd - lgamma(n - d + 1) + d * lpW + (n - d) * lqW
        if lp > -745:
            pn = exp(lp)
            cdf_W += pn
            rem = (B - c_W * n) / c_P
            if rem < 1.0:
                pt = 1.0
            else:
                e_arg = int(rem) * lqP
                pt = exp(e_arg) if e_arg > -745 else 0.0
            weighted += pn * pt
    return weighted + max(0.0, 1.0 - cdf_W)


def exact_discrete_p99(c_P, p_P, c_W, p_W, d):
    lo = 0.0
    hi = log(100) * (c_P / p_P + d * c_W / p_W) * 1.1 + c_P + d * c_W
    for _ in range(55):
        mid = 0.5 * (lo + hi)
        if exact_discrete_survival(mid, c_P, p_P, c_W, p_W, d) > 0.01:
            lo = mid
        else:
            hi = mid
    return hi


def erlang_survival(d, x):
    return exp(-x) * sum(x**i / math.factorial(i) for i in range(d))


def main():
    KEYGEN, SIGN, AVERAGE = 292_351, 1_707_229, 1577.6
    MARGIN = security(-5, 10, 10 << 13, False)
    TAIL = log(100)

    print("Erlang-d survival at d * ln(100):")
    for d in (3, 5):
        s = erlang_survival(d, d * TAIL)
        print(f"  d={d}: x={d*TAIL:.4f}, survival={s:.6e}, percentile={(1-s)*100:.6f}%")

    print("\nExact discrete convolution on reconcile.py custom(q) grid:")
    cases = [
        ("reconcile.out 2^20", 20, (23, 3, 64, 21, 873, 11, 57344, 106)),
        ("rejected valid 2^20", 20, (23, 3, 64, 21, 873, 10, 106496, 105)),
        ("reconcile.out 2^40", 40, (44, 5, 16, 31, 232, 10, 81920, 102)),
        ("rejected valid 2^40", 40, (40, 5, 32, 25, 511, 14, 32768, 124)),
    ]
    for label, q, (h, d, w, l, s, k, t, m) in cases:
        c_P = 2 + ceil((k + 3) / 8) + 1 + k / 2
        ep = pors_trials(k, t, m)
        c_W = 1.2 + w**l / 2**128
        ew = wots_trials(w, l, s)
        fixed = sum(tree(x, w, l) for x in heights(h, d)) + d * (l + s) + 3 * t
        size = 1 + 16 * (2 + k + m) + 16 * h + d * (16 * l + 4)
        ver = (
            h
            + d * (max(w - 1, l * (w - 1) - s) + blocks(l) + 1)
            + 2
            + ceil((k + 3) / 8)
            + 2 * k
            + m
            - 1
        )
        kg = tree(h // d, w, l)
        sec = security(q - h, k, t, True)
        rec_g = TAIL * c_P * ep + d * TAIL * c_W * ew
        ex_g = exact_discrete_p99(c_P, 1.0 / ep, c_W, 1.0 / ew, d)
        p_over = exact_discrete_survival(SIGN - fixed, c_P, 1.0 / ep, c_W, 1.0 / ew, d)
        p_rec = exact_discrete_survival(rec_g, c_P, 1.0 / ep, c_W, 1.0 / ew, d)
        assert kg <= KEYGEN and ver <= AVERAGE and sec >= MARGIN
        print(
            f"  {label:20s}: {size} B | rec_tot={fixed+rec_g:9.0f} | "
            f"exact_p99={fixed+ex_g:9.0f} | ratio={rec_g/ex_g:.3f}x | "
            f"P(>SIGN)={p_over:.4e} | q_rec={(1-p_rec)*100:.5f}%"
        )


if __name__ == "__main__":
    main()
