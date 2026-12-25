# Model of GCC 13.3 RL78 soft multiply helpers (MUL_NONE: no -mcpu/-mmul, or -mcpu=g10 / -mmul=g10), counting loop work only.
# libgcc/config/rl78/mulsi3.S ___mulsi3(A,B), non-G10 path:
#   B_H: ==0 skip; ==0xffff subtract path; else if A_L!=0 call .Lmul_hi(A_L,B_H)
#   A_H: same with B_L
#   low: loop over min(A_L,B_L): one shrw per bit until 0 (unrolled x2), add on 1-bits
# .Lmul_hi(ax,bc): ax=min, same loop shape.
# libgcc2.c __muldi3 (no umul_ppmm for RL78 in longlong.h): generic umul_ppmm = 4 __mulsi3 of
# 16-bit halves + 2 __mulsi3 for the cross words (L526-538, longlong.h L1659-1683).
import random, statistics as st
M16, M32, M64 = 0xffff, 0xffffffff, (1 << 64) - 1
def loop(x, y):                     # iterations + adds of a min-operand shift/add loop
    m = min(x, y)
    return max(1, m.bit_length()) + bin(m).count('1')
def mulsi3(a, b):
    aL, aH, bL, bH = a & M16, a >> 16 & M16, b & M16, b >> 16 & M16
    c = 0
    for hi, lo in ((bH, aL), (aH, bL)):
        if hi == 0: c += 1
        elif hi == M16: c += 2
        else: c += 2 + (loop(lo, hi) if lo else 0)
    return c + loop(aL, bL)
def muldi3(u, v):
    u &= M64; v &= M64
    ul, uh, vl, vh = u & M32, u >> 32, v & M32, v >> 32
    c = sum(mulsi3(x, y) for x, y in ((ul & M16, vl & M16), (ul & M16, vl >> 16),
                                      (ul >> 16, vl & M16), (ul >> 16, vl >> 16)))
    return c + mulsi3(ul, vh) + mulsi3(uh, vl)

def corr(xs, ys):
    mx, my = st.mean(xs), st.mean(ys)
    return sum((x-mx)*(y-my) for x, y in zip(xs, ys)) / len(xs) / (st.pstdev(xs)*st.pstdev(ys))

random.seed(7)
# (1) p521_scalar_mul first pass: p521_mul64 INT64 path, 4 (uint64)u32*u32 products per word pair
def scalar(): return [random.getrandbits(64) for _ in range(8)] + [random.getrandbits(9)]
def mul64(a, b):
    return sum(muldi3(x, y) for x in (a & M32, a >> 32) for y in (b & M32, b >> 32))
e = scalar(); cs = []; hw = []
for _ in range(1500):
    sk = scalar()
    cs.append(sum(mul64(e[i], sk[j]) for i in range(9) for j in range(9)))
    hw.append(sum(bin(w).count('1') for w in sk))
print("scalar_mul e*sk (fixed e): work min/mean/max/stdev", min(cs), round(st.mean(cs)), max(cs), round(st.pstdev(cs), 1))
print("corr(work, HW(sk)) =", round(corr(cs, hw), 3))
# (2) 21x25 fe_mul_inner: 441 (uint64)limb*limb products
def fe(): return [random.getrandbits(25) for _ in range(20)] + [random.getrandbits(21)]
fc = []
for _ in range(1500):
    a, b = fe(), fe()
    fc.append(sum(muldi3(x, y) for x in a for y in b))
print("fe_mul_inner random inputs: work min/mean/max/stdev", min(fc), round(st.mean(fc)), max(fc), round(st.pstdev(fc), 1))
# (3) same pair with one fixed operand: does work vary with the secret one?
a = fe(); fc2 = [sum(muldi3(x, y) for x in a for y in fe()) for _ in range(500)]
print("fe_mul_inner fixed a, random b: stdev", round(st.pstdev(fc2), 1), "range", max(fc2) - min(fc2))
# self-checks of the helper shape
assert loop(0, 5) == 1 and loop(0xffff, 0xffff) == 32
assert mulsi3(0, 0) < mulsi3(0xffff, 0xffff)
