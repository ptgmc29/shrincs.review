import sys, random, time, collections
sys.path.insert(0,'.')
from emu2 import Emu
from pts import *
E = Emu('h_gcc.elf')
Q = small_x_points(5)[0]; P = mul(pow(1,-1,n), Q)  # entry 0 = Q (x = 1)
E.w('h_in', tobytes(P)); q = random.Random(3).randrange(1,n); E.w('h_q', q.to_bytes(66,'big'))
t=time.time(); log = E.call('h_ec'); print('secs', round(time.time()-t,1), 'MULs', len(log))
# correctness: raw Jacobian -> affine vs python
import struct
o = struct.unpack('<27Q', E.r('h_out', 216)); lim = lambda v: sum(x<<(58*i) for i,x in enumerate(v))
X,Y,Z = (lim(o[0:9])%p, lim(o[9:18])%p, lim(o[18:27])%p); zi = pow(Z,-1,p)
print('ecmult_const == python q*P:', (X*zi*zi%p, Y*zi**3%p) == mul(q,P))
c = collections.Counter((f, f3, src) for f,_,f3,src,_,_ in log); print(c)
print('low-half MUL rs1 source counts in fe_mul:', {k:v for k,v in c.items() if k[0].endswith('mul_inner') and k[1]==0})
