"""Probe: which y_c values make carry_mul / carry_square outputs land at
p + y_c (one-p-above) vs y_c (reduced) on the p521 0.14.1 chains?"""

import random
import sys

sys.path.insert(0, '/work/w5/task/analysis')
import fiat521 as F

P = F.P


def raw_of_mul(a_c, b_c):
    t = F.fe_mul(F.fe_from_canonical(a_c), F.fe_from_canonical(b_c))
    return F.fe_eval(t)


def stats(fn, n=16, seed=99):
    rng = random.Random(seed)
    ge = 0
    for _ in range(n):
        if fn(rng):
            ge += 1
    return ge, n


print('product rawness: small operand x random operand')
for a_c in (1, 5, 10, 2**32, 2**61, 2**62, 2**63, 2**64, 2**100, 2**200, 2**300, 2**400, 2**500):
    ge, n = stats(lambda rng: raw_of_mul(a_c, rng.randrange(1, P)) >= P)
    print(f'  a=2^{a_c.bit_length()-1 if a_c & (a_c-1) == 0 else "?"} ({a_c if a_c < 10**6 else "2^%d" % (a_c.bit_length()-1)}): '
          f'raw >= p in {ge}/{n}')

print('product rawness: random x random')
ge, n = stats(lambda rng: raw_of_mul(rng.randrange(1, P), rng.randrange(1, P)) >= P)
print(f'  random x random: raw >= p in {ge}/{n}')

print('square rawness: canonical small value')
for a_c in (5, 25, 10**6, 2**62, 2**63):
    t = F.fe_square(F.fe_from_canonical(a_c))
    raw = F.fe_eval(t)
    print(f'  square({a_c}): raw - canonical*? raw>=p: {raw >= P}  (raw mod p = {raw % P})')

print('sqrt rawness for small squares (y^2, y in the five set):')
for y in (5, 7, 9, 10, 14):
    t = F.fe_sqrt_raw(F.fe_from_canonical(y * y))
    raw = F.fe_eval(t)
    print(f'  sqrt({y*y}): raw = {"p + %d" % (raw - P) if raw >= P else "%d" % raw}')

# threshold probe on to_affine model with y_c = 2^k (no curve membership needed:
# rawness of Y*Zinv is pure field arithmetic)
print('to_affine model rawness vs y_c magnitude (Y = y_c*Z, zinv canonical):')
for k in (10, 40, 50, 55, 58, 60, 61, 62, 63, 64, 70, 100):
    y_c = 1 << k
    ge = 0
    n = 12
    rng = random.Random(1234 + k)
    for _ in range(n):
        Z_t = F.fe_from_canonical(rng.randrange(1, P))
        Yt = F.fe_mul(F.fe_from_canonical(y_c), Z_t)
        zinv_c = pow(F.fe_canonical(Z_t), P - 2, P)
        yaff = F.fe_mul(Yt, F.fe_from_canonical(zinv_c))
        if F.fe_eval(yaff) >= P:
            ge += 1
    print(f'  y_c = 2^{k}: raw >= p in {ge}/{n}')
