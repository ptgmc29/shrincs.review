"""Instruction-count model of GCC 13.3 libgcc/config/arc/lib1funcs.S no-multiplier paths.
Counts executed instructions (delay-slot instructions included); not cycles, not hardware."""
import random, statistics, sys
M = 0xffffffff
def bl(x): return x.bit_length()
def rotr(x, n): return ((x >> n) | (x << (32 - n))) & M

def mulsi3_norm(x):      # L92-104 (hs, arc600_norm, arc601_norm): lpnz, 3 insns/iter
    return 6 + 3 * bl(x) + 1
def mulsi3_bs(x):        # L105-125 (arc600)
    c = 6; r2 = (rotr(x, 4) << 2) & M
    if r2 == 0: return c
    while True:
        c += 9
        r2 = (r2 << 2) & M; r2 = rotr(r2, 8); r2 = (r2 << 2) & M
        if r2 == 0: break
    return c + 1
def mulsi3_601(x):       # L126-142 (em, em4, arc601)
    c = 4; r2 = x >> 1
    while True:
        c += 8; r2 >>= 3
        if r2 == 0: break
    return c + 1
def umulsidi3(a):        # L207-230 no-MPY loop over a
    c = 4; st = 'ADD' if a & 1 else 'TST'
    while True:
        if st == 'TST':
            c += 2
            if a == 0: break
            st = 'LOOP'
        if st == 'LOOP':
            c += 3; b1 = (a >> 1) & 1; a >>= 1
            if not b1: st = 'TST'; continue
            c += 1; st = 'ADD'
        if st == 'ADD':
            c += 3
            if a == 0: break
            st = 'LOOP'
    return c + 3
VARIANTS = {'em/em4/arc601': mulsi3_601, 'arc600': mulsi3_bs, 'arc600_norm/arc601_norm/hs': mulsi3_norm}

def muldi3(mulsi3, alo, ahi, blo, bhi):  # L239-266: umulsidi3(alo,blo), mulsi3(alo,bhi), mulsi3(blo,ahi)
    return 21 + umulsidi3(alo) + mulsi3(alo) + mulsi3(blo)

def scalar_mul_count(mulsi3, e, sk, secret_first):
    t = 0
    for i in range(9):
        for j in range(9):
            a, b = e[i], sk[j]
            for x in (a & M, a >> 32):
                for y in (b & M, b >> 32):
                    p, q = (y, x) if secret_first else (x, y)
                    t += muldi3(mulsi3, p, 0, q, 0)
    return t

def rand_scalar(rng):
    return [rng.getrandbits(64) for _ in range(8)] + [rng.getrandbits(9)]

def corr(xs, ys):
    mx, my = statistics.mean(xs), statistics.mean(ys)
    num = sum((a - mx) * (b - my) for a, b in zip(xs, ys))
    den = (sum((a - mx) ** 2 for a in xs) * sum((b - my) ** 2 for b in ys)) ** 0.5
    return num / den if den else 0.0

def selftest():
    assert mulsi3_norm(0) == 7 and mulsi3_norm(1) == 10 and mulsi3_norm(M) == 7 + 96
    assert mulsi3_601(1) == mulsi3_601(7) < mulsi3_601(M)
    assert umulsidi3(0) == 4 + 2 + 3
    assert umulsidi3(0x80000000) > umulsidi3(1)
    assert umulsidi3(0xff) != umulsidi3(0x81)        # same bit length, different popcount
    assert mulsi3_601(0xff) == mulsi3_601(0x81)      # mulsi3 paths: bit length only
    assert mulsi3_norm(0xff) == mulsi3_norm(0x81)
    assert mulsi3_bs(1) < mulsi3_bs(M)                # arc600: count follows set-bit positions

if __name__ == '__main__':
    selftest()
    rng = random.Random(20261223)
    e = rand_scalar(rng)
    sks = [rand_scalar(rng) for _ in range(2000)]
    halves = lambda s: [w for v in s for w in (v & M, v >> 32)]
    blsum = [sum(bl(h) for h in halves(s)) for s in sks]
    pop = [sum(bin(h).count('1') for h in halves(s)) for s in sks]
    print('single 32-bit operand x, instructions: helper(x=1) / helper(x=2^31) / helper(x=0xff) / helper(x=0x81)')
    for name, f in list(VARIANTS.items()) + [('__umulsidi3 (all no-MPY)', umulsidi3)]:
        print(f'  {name:28s} {f(1):4d} {f(1<<31):4d} {f(0xff):4d} {f(0x81):4d}')
    print('scalar_mul(e, sk), e fixed, 2000 random sk, 324 __muldi3 calls per product pass')
    for name, f in VARIANTS.items():
        for sf in (False, True):
            c = [scalar_mul_count(f, e, s, sf) for s in sks]
            print(f'  {name:28s} secret_in_first_arg={sf!s:5s} min={min(c)} max={max(c)} stdev={statistics.pstdev(c):.1f} '
                  f'distinct={len(set(c))} corr(bitlen_sum)={corr(c, blsum):.3f} corr(popcount)={corr(c, pop):.3f}')
    small = sum(1 for s in sks for h in halves(s)[:16] if bl(h) < 32) / (2000 * 16)
    print(f'fraction of full 32-bit sk halves with bit length < 32: {small:.3f}')
