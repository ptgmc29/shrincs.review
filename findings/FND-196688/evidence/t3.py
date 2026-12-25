# Attribute every MUL rs1 to its source operand: matrix entry (u,v,q,r), d/e limb i, modulus limb, or other (f/g limbs, md/me).
import sys, random, collections, struct; sys.path.insert(0,'.'); from emu import Emu, lat
from unicorn.riscv_const import *
N=0x01fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409
e=Emu(sys.argv[1]); mu=e.mu
cur={}
def ent(mu,addr,size,ud):
    d,ee,t=[mu.reg_read(r) for r in (UC_RISCV_REG_A0,UC_RISCV_REG_A1,UC_RISCV_REG_A2)]
    rd=lambda p,n:[struct.unpack('<q',mu.mem_read(p+8*i,8))[0] for i in range(n)]
    cur.clear(); dv=rd(d,9); ev=rd(ee,9); tv=rd(t,4)
    for i,x in enumerate(dv): cur.setdefault(x&(2**64-1),'d[%d]'%i)
    for i,x in enumerate(ev): cur.setdefault(x&(2**64-1),'e[%d]'%i)
    for n,x in zip('uvqr',tv): cur[x&(2**64-1)]=n
    e.log.append(('ENTRY_DE',0,'',0,0,0))
a0=e.sym['p521_modinv64_update_de_62'][0]; mu.hook_add(1<<2, ent, begin=a0, end=a0)
random.seed(int(sys.argv[2]) if len(sys.argv)>2 else 3); T=int(sys.argv[3]) if len(sys.argv)>3 else 30
src=collections.defaultdict(lambda: collections.Counter()); siteC=collections.defaultdict(set)
# wrap log to attribute at record time
orig=e.hk
def hk(mu,addr,size,fn):
    n=len(e.log); orig(mu,addr,size,fn)
    if len(e.log)>n and e.log[-1][2]=='mul':
        r1=e.log[-1][3]; s=cur.get(r1,'other'); e.log[-1]=e.log[-1]+(s,)
e.hk=hk
mu2=None
# re-register hooks with new handler: simplest, rebuild Emu hooks
from unicorn import UC_HOOK_CODE
for a,b,nm in e.ranges: mu.hook_add(UC_HOOK_CODE, hk, begin=a, end=b-1, user_data=nm)
e.hk=lambda *a: None
for t in range(T):
    k=random.randrange(1,N); out,log=e.call('h_scalar_inv',k.to_bytes(66,'big'))
    assert (int.from_bytes(out,'big')*k)%N==1
    for x in log:
        if len(x)>6:
            fn,a,kind,r1,r2,c,s=x
            key=s if not s.startswith(('d[','e[')) else s
            src[(fn,key)][c]+=1; siteC[(fn,hex(a))].add(c)
var=[k for k,v in siteC.items() if len(v)>1]
print('MUL sites executed:',len(siteC),' with run-to-run varying latency:',len(var))
print('latency histogram by rs1 source (fn, source): {cycles: count} over',T,'inversions')
for k in sorted(src): print('  ',k,dict(sorted(src[k].items())))
