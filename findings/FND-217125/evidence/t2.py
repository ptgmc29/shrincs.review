# Total Rocket s_mul cycles of all fe_mul/fe_sqr MULs in p521_ecmult_const(P,q) vs the number of added windows whose
# table index is j (P chosen so table entry j = Q with x = 1). Digits per ecmult_const_impl.h L41-45, L86-115.
import sys, random, collections
sys.path.insert(0,'.')
from emu2 import Emu
from pts import *
GS, NG = 5, 105
def koff():
    return (pow(2, GS*NG, n) - 1) % n
def windows(q):
    s = (q + koff()) % n; s = s * pow(2,-1,n) % n
    out = []
    for g in range(NG-1, -1, -1):
        bits = (s >> (g*GS)) & 31; neg = (bits >> 4) ^ 1; idx = ((-neg) ^ bits) & 15
        out.append((g, idx, neg))
    return out   # first entry (g=104) goes to gej_set_ge, not an add
def run(E, P, q):
    E.w('h_in', tobytes(P)); E.w('h_q', q.to_bytes(66,'big'))
    log = E.call('h_ec'); return sum(c for *_, c in log), sum(1 for *_, c in log if c < 8)
E = Emu('h_gcc.elf'); Q = small_x_points(5)[0]
j = int(sys.argv[1]) if len(sys.argv) > 1 else 0; N = int(sys.argv[2]) if len(sys.argv) > 2 else 24
P = mul(pow(2*j+1,-1,n), Q)
ctl = mul(random.Random(7).randrange(1,n), (Gx,Gy))
rng = random.Random(11); rows = []
for k in range(N):
    q = rng.randrange(1,n); w = windows(q)[1:]
    cj = sum(1 for g,i,ng in w if i == j); cjp = sum(1 for g,i,ng in w if i == j and ng == 0)
    cyc, eo = run(E, P, q); cc, ce = run(E, ctl, q)
    rows.append((cj, cjp, cyc, eo, cc, ce))
    print('q%02d windows idx==%d: %2d (pos %2d) | chosen P: cycles %d early-outs %d | control P: cycles %d early-outs %d' % (k, j, cj, cjp, cyc, eo, cc, ce), flush=True)
import statistics as st
xs=[r[0] for r in rows]; ys=[r[2] for r in rows]; cs=[r[4] for r in rows]
def corr(a,b):
    ma,mb=st.mean(a),st.mean(b); return sum((x-ma)*(y-mb) for x,y in zip(a,b))/((sum((x-ma)**2 for x in a)*sum((y-mb)**2 for y in b))**.5 or 1)
print('chosen P: corr(cycles, count idx==%d) = %.4f; cycles range %d..%d distinct %d' % (j, corr(xs,ys), min(ys), max(ys), len(set(ys))))
print('control P: corr = %.4f; cycles range %d..%d distinct %d' % (corr(xs,cs), min(cs), max(cs), len(set(cs))))
# fit cycles = base + k*count
b = min(ys); ks = collections.Counter((y - b) for y in ys); print('chosen P (cycles - min) per row:', [ (r[0], r[2]-b) for r in rows])
