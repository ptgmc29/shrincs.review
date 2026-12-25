import os, statistics, sys
from emu import Run, muls
N = 0x1fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409
r = Run(); B = lambda v: v.to_bytes(66, 'big')
rnd = lambda: int.from_bytes(os.urandom(66), 'big') % N
K = int(sys.argv[1]) if len(sys.argv) > 1 else 200
print('MUL sites in binary:', len(muls))
# 1. scalar inverse (modinv32), as used for ECDSA k^-1
cs = []; ok = 0
for i in range(K):
    k = rnd(); c, n, out = r.go(0, B(k)); cs.append(c); ok += int.from_bytes(out, 'big') == pow(k, -1, N)
c2 = r.go(0, B(k))[0]
print(f'p521_scalar_inverse: {K} random k, results correct {ok}/{K}, MUL count {n} (fixed), modelled MUL cycles min {min(cs)} max {max(cs)} mean {statistics.mean(cs):.0f} sd {statistics.pstdev(cs):.0f}; same k twice -> {cs[-1]} {c2}; constant-latency (data_ind_timing=1) would be {33*n}')
# 2. scalar mul e*d, e public fixed, d secret
e = rnd(); cs = []; ok = 0
for i in range(K):
    d = rnd(); c, n, out = r.go(1, B(d), B(e)); cs.append(c); ok += int.from_bytes(out, 'big') == e * d % N
print(f'p521_scalar_mul(e,d): fixed e, {K} random d, correct {ok}/{K}, MUL count {n}, cycles min {min(cs)} max {max(cs)} sd {statistics.pstdev(cs):.1f}')
# which operand is rs2? fix d, vary e
d = rnd(); cs = [r.go(1, B(d), B(rnd()))[0] for i in range(50)]
print(f'p521_scalar_mul: fixed d, 50 random e: cycles min {min(cs)} max {max(cs)} sd {statistics.pstdev(cs):.1f}')
