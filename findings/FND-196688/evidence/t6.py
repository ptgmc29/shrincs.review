import sys, random, collections, struct; sys.path.insert(0,'.'); from emu import Emu
from unicorn import UC_HOOK_CODE
from unicorn.riscv_const import *
N=0x01fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409
e=Emu(sys.argv[1]); mu=e.mu; st={}
def ent(mu,addr,size,ud):
    t=mu.reg_read(UC_RISCV_REG_A2); e.log.append(('DE',[struct.unpack('<q',mu.mem_read(t+8*i,8))[0] for i in range(4)]))
a0=e.sym['p521_modinv64_update_de_62'][0]; mu.hook_add(UC_HOOK_CODE, ent, begin=a0, end=a0)
random.seed(2); sites=collections.defaultdict(collections.Counter)
for run in range(10):
    k=random.randrange(1,N); out,log=e.call('h_scalar_inv',k.to_bytes(66,'big')); cur=None
    for x in log:
        if x[0]=='DE': cur=dict(zip('uvqr',x[1])); continue
        fn,a,kind,r1,r2,c=x; s=r1-2**64 if r1>=2**63 else r1
        if fn=='p521_modinv64' and kind=='mul' and cur:
            for n,v in cur.items():
                if v==s and abs(s)>1: sites[a][n]+=1
for a in sorted(sites): print(hex(a), dict(sites[a]))
