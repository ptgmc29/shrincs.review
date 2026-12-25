# Mechanism (gcc build, P = Q with x = 1 at table entry 0): print entry 0's x limbs; per ecmult_const count fe_mul_inner
# calls having a low-half MUL whose rs1 is a limb of operand a equal to 0 (2 s_mul cycles instead of 8), vs index-0 windows.
import sys, random, struct, collections
sys.path.insert(0,'.')
from emu2 import Emu
from pts import *
E = Emu('h_gcc.elf'); Q = small_x_points(5)[0]
E.w('h_in', tobytes(Q)); E.call('h_table'); pre = struct.unpack('<288Q', E.r('h_pre', 2304)); x0 = pre[0:9]
print('table entry 0 x limbs (x = 1 as the library holds it):', [hex(v) for v in x0])
GS, NG = 5, 105
def windows(q):
    s = (q + (pow(2, GS*NG, n) - 1)) % n * pow(2,-1,n) % n
    return [((-((((s>>(g*GS))&31)>>4)^1)) ^ ((s>>(g*GS))&31)) & 15 for g in range(NG-1,-1,-1)]
rng = random.Random(5)
for k in range(4):
    q = rng.randrange(1,n); E.w('h_q', q.to_bytes(66,'big'))
    log = E.call('h_ec')
    z = [r for r in log if r[0].endswith('mul_inner') and r[2] == 0 and r[3] == 'a' and r[4] == 0]
    per = collections.Counter(r[1] for r in z)
    c0 = sum(1 for i in windows(q)[1:] if i == 0)
    print('q%d: added windows with index 0: %2d | fe_mul_inner calls with a MUL rs1 = a-limb = 0: %2d, such MULs per call %s (2 s_mul cycles each, vs 8)' % (k, c0, len(per), sorted(set(per.values()))))
