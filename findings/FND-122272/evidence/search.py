import random, sys
sys.path.insert(0, ".")
from model import sqr, M, MTOP
R = random.Random(109526)
out = open("cases.txt", "w")
def caps(m):  # m = 1 means normalized (limbs <= M, top <= TOPM); otherwise limbs <= 2mM, top <= 2m*TOPM
    return (M, MTOP) if m == 1 else (2 * m * M, 2 * m * MTOP)
for m in (1, 4, 8):
    L, T = caps(m)
    top = [L] * 8 + [T]
    _, _, c8max = sqr(top)
    ub = ((c8max) + M) >> 58          # c8 here is already c >> 57, i.e. the value added to t0
    best = (-1, None)
    def consider(a):
        global best
        t, carry, _ = sqr(a)
        if carry > best[0]: best = (carry, list(a))
        return carry
    consider(top)
    # tune limb 0 (it alone controls t0 = (a0^2 + ...) mod 2^58) while keeping the rest at the caps
    for delta in range(0, 1 << 16):
        a = top[:]; a[0] = L - delta
        if consider(a) >= ub: break
    # plus random near-cap perturbations of every limb
    for _ in range(200000):
        a = [x - (R.getrandbits(R.choice((2, 8, 20, 40)))) for x in top]
        a = [max(0, x) for x in a]
        consider(a)
    print(f"m={m}: c8max>>57 = {c8max}, upper bound on carry = {ub}, best carry found = {best[0]}, attains bound: {best[0] == ub}")
    out.write(f"{m} " + " ".join(map(str, best[1])) + "\n")
    out.write(f"{m} " + " ".join(map(str, top)) + "\n")
    for _ in range(2000):
        out.write(f"{m} " + " ".join(str(R.randrange(0, L + 1)) for _ in range(8)) + f" {R.randrange(0, T + 1)}\n")
