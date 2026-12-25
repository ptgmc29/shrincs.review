#!/usr/bin/env python3
"""What refusal handling keeps the false-batch bound of the small-batch lattice weights in
08-verification.md L354 (anthropics/crypto-notes a9d52cd5, blob 5734047e)?  Own code, written from the note's text.

Part A: per-challenge refusal share on P-384 and P-521 for the form the note measures (Euclid's halfway vectors,
        64 + 64 bits, size bound 2^257 / 2^326), and for the reduced basis with the bits split by length.
Part B: exhaustive toy.  For one false statement, with the other weights fixed, exactly one residue w* passes.
        reject/fall back: pass share = [w* in W(S)] / N  (what Batch.lean's Passes/share counts)
        resample:         pass share = [w* in W(S)] / |S|
        and a Monte Carlo of resampling against the exact value.
Usage: lattice_refusal.py [seed] [--mutate]   (--mutate counts refused strings as passing, a wrong model)"""
import random, sys

N = {384: 2**384 - 0x389cb27e0bc8d220a7e5f24db74f58851313e695333ad68d,
     521: 2**521 - 0x5ae79787c40d069948033feb708f65a2fc44a36477663b851449048e16ec79bf7}
seed = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 7
mutate = '--mutate' in sys.argv
rnd = random.Random(seed)
fail = 0
def check(name, ok):
    global fail
    print(('PASS ' if ok else 'FAIL ') + name); fail |= not ok

def halfway(n, c):        # Euclid on (n, 0), (c, 1) until the remainder r has r^2 <= n: vectors (u, w) with w c = u mod n
    a, s, b, t = n, 0, c, 1
    while b * b > n:
        q = a // b
        a, s, b, t = b, t, a - q * b, s - q * t
    return a, s, b, t

def lagrange(a, s, b, t):  # (b, t) shorter
    while True:
        if a * a + s * s < b * b + t * t: a, s, b, t = b, t, a, s
        q = (2 * (a * b + s * t) + b * b + t * t) // (2 * (b * b + t * t))
        if q == 0: return a, s, b, t
        a, s = a - q * b, s - q * t

def vec(a, s, b, t, l, total, z):  # coefficients from l and total-l bits, parities making both entries odd
    x = 2 * (z % 2**l - 2**(l - 1)) + (a + s) % 2
    y = 2 * ((z >> l) - 2**(total - 1 - l)) + (b + t) % 2
    return x * b + y * a, x * t + y * s       # (u, w) = (w c mod n, w)

def accepted(n, c, B, basis, l, total, z):
    u, w = vec(*basis, l, total, z)
    ok = abs(u) < B and abs(w) < B and w % n != 0 and (w * c - u) % n == 0
    return ok, w

def split_bits(a, s, b, t, total):
    r = 4 * (a * a + s * s) // (b * b + t * t)
    return total // 2 + (r.bit_length() - 1) // 4

# ---------- Part A ----------
print('Part A: refusal share per challenge, 128-bit strings')
for bits, top in ((384, 257), (521, 326)):
    n, B = N[bits], 2**top
    shares, red_refused, cs = [], 0, 300
    for k in range(cs):
        c = rnd.randrange(1, n)
        e = halfway(n, c)
        r = lagrange(*e)
        lr = split_bits(*r, 128)
        ref = 0
        for _ in range(400):
            z = rnd.getrandbits(128)
            ref += not accepted(n, c, B, e, 64, 128, z)[0]
            red_refused += not accepted(n, c, B, r, lr, 128, z)[0]
        shares.append(ref / 400)
    shares.sort()
    mean = sum(shares) / cs
    print('P-%d Euclid 64+64 at 2^%d: mean refused %.3f, median %.3f, 90th pct %.3f, max %.3f over %d challenges x 400 strings'
          % (bits, top, mean, shares[cs // 2], shares[int(cs * .9)], shares[-1], cs))
    print('P-%d   resampling factor 1/(1-rho) at the max: %.2f, at the mean: %.2f' % (bits, 1 / (1 - shares[-1]), 1 / (1 - mean)))
    print('P-%d reduced basis, bits split by length: %d refused of %d' % (bits, red_refused, cs * 400))
    check('P-%d Euclid mean refusal near the note (0.29 / 0.20)' % bits, abs(mean - {384: .29, 521: .20}[bits]) < .04)
    check('P-%d reduced basis refuses nothing in the sample' % bits, red_refused == 0)
# the note's (Lean euclid_split_refused) example: c = 3^434, string 2^126 + 2^62
for bits in (384, 521):
    n = N[bits]; c = pow(3, 434, n); h = (bits + 1) // 2
    e = halfway(n, c)
    ok65 = accepted(n, c, 2**(h + 65), e, 64, 128, 2**126 + 2**62)[0]
    ok67 = accepted(n, c, 2**(h + 67), e, 64, 128, 2**126 + 2**62)[0]
    print('P-%d c=3^434 z=2^126+2^62 Euclid: accepted at 2^(h+65) %s, at 2^(h+67) %s' % (bits, ok65, ok67))

# ---------- Part B ----------
print('\nPart B: exhaustive toy, n prime near 2^40, strings of 10 bits (5 + 5)')
def is_prime(m):
    if m < 2: return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if m % p == 0: return m == p
    d, r = m - 1, 0
    while d % 2 == 0: d //= 2; r += 1
    for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        x = pow(a, d, m)
        if x in (1, m - 1): continue
        for _ in range(r - 1):
            x = x * x % m
            if x == m - 1: break
        else: return False
    return True
n = 2**40 - 87
while not is_prime(n): n -= 2
TOT, h = 10, 20
B = 2**(h + TOT // 2 + 1)              # same shape as 2^(h+65) with 64-bit halves: half-length plus half-string plus one
Nstr = 2**TOT
worst, none_ok = None, 0
for trial in range(400):
    c = rnd.randrange(1, n)
    e = halfway(n, c)
    acc = {}
    for z in range(Nstr):
        ok, w = accepted(n, c, B, e, TOT // 2, TOT, z)
        if ok or mutate: acc[z] = w % n
    S = len(acc)
    if S == 0:
        none_ok += 1; continue           # every string refused: resampling never ends
    inj = len(set(acc.values())) == S
    if not inj: continue
    rho = 1 - S / Nstr
    if worst is None or rho > worst[0]: worst = (rho, c, S, e, acc)
rho, c, S, e, acc = worst
print('challenges with every string refused (resampling would not terminate): %d of 400' % none_ok)
print('n = %d; worst refusal among 400 challenges: c = %d, accepted %d of %d strings (rho = %.3f)' % (n, c, S, Nstr, rho))
wstar = next(iter(acc.values()))       # a residue some accepted string gives: the adversary's target
p_reject = sum(1 for w in acc.values() if w == wstar) / Nstr
p_resample = sum(1 for w in acc.values() if w == wstar) / S
print('exact pass share for target residue: reject/fall back %.6f (1/N = %.6f); resample %.6f (1/|S| = %.6f)'
      % (p_reject, 1 / Nstr, p_resample, 1 / S))
check('injective on accepted strings', len(set(acc.values())) == S)
check('reject/fall back keeps the bound 1/N', p_reject <= 1 / Nstr)
check('resampling exceeds 1/N by the factor 1/(1-rho)', p_resample > 1 / Nstr and abs(p_resample * (1 - rho) * Nstr - 1) < 1e-9)
# Monte Carlo: resample until accepted
trials, hits = 300000, 0
mc = random.Random(seed + 1)
for _ in range(trials):
    while True:
        z = mc.getrandbits(TOT)
        if z in acc: break
    hits += acc[z] == wstar
print('Monte Carlo resampling: %d hits in %d runs = %.6f (exact %.6f)' % (hits, trials, hits / trials, p_resample))
check('Monte Carlo agrees with 1/|S| within 4 sigma', abs(hits / trials - p_resample) < 4 * (p_resample / trials) ** .5)
# control: reduced basis, bits split by length -> nothing refused, both policies 1/N
r = lagrange(*e); lr = split_bits(*r, TOT)
accR = {z: accepted(n, c, B, r, lr, TOT, z) for z in range(Nstr)}
SR = sum(ok for ok, _ in accR.values())
print('control, reduced basis split %d/%d: accepted %d of %d' % (lr, TOT - lr, SR, Nstr))
check('control: reduced basis accepts every string, so resampling never happens', SR == Nstr)
sys.exit(1 if fail else 0)
