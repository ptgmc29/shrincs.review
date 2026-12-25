# Exact model of p521_scalar_mul's two folds (scalar_impl.h L295-324), n from the curve header.
import random, sys
N = 0x01fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409
NC = 2**521 - N
def folds(a, b):
    prod = a * b
    L0, H0 = prod & (2**521 - 1), prod >> 521
    m1 = L0 + H0 * NC
    L1, H1 = m1 & (2**521 - 1), m1 >> 521
    m2 = L1 + H1 * NC
    return H0, m1, H1, m2
claimed_max = N + 2 * NC - 1
H0, m1, H1, m2 = folds(N - 1, N - 1)
print(f"NC bits={NC.bit_length()}  a=b=n-1: H0 bits={H0.bit_length()}  m1 bits={m1.bit_length()}  H1={hex(H1)} (bits={H1.bit_length()}, == NC-1: {H1 == NC - 1})")
R = random.Random(76716); over = 0; best = (0, None); maxH1 = 0
for _ in range(200000):
    a, b = R.randrange(N), R.randrange(N)
    _, _, h1, m2 = folds(a, b)
    maxH1 = max(maxH1, h1)
    if m2 > claimed_max: over += 1
    if m2 > best[0]: best = (m2, (a, b))
print(f"random 200,000 pairs: max H1 bits={maxH1.bit_length()}; m2 > claimed max (n + 2NC - 1) in {over} pairs; largest m2 - claimed max = 2^{(best[0]-claimed_max).bit_length()-1}..; m2 < 2n always: {best[0] < 2 * N}; code comment bound m2 < 2^521 + 2^518 holds: {best[0] < 2**521 + 2**518}")
a, b = best[1]
open("inputs.txt", "w").write(f"{N-1:0132x} {N-1:0132x}\n{a:0132x} {b:0132x}\n")
