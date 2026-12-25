# Clean attribution for the inlined update_fg_62 in p521_modinv64: MUL (low) whose rs1 is exactly one of the
# current transition-matrix entries u,v,q,r (read from *t at each update_de_62 entry; update_fg_62 uses the same t).
import sys, random, collections, struct, statistics; sys.path.insert(0,'.'); from emu import Emu, lat
from unicorn import UC_HOOK_CODE
from unicorn.riscv_const import *
N=0x01fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409
e=Emu(sys.argv[1], funcs=('p521_modinv64','p521_modinv64_update_de_62')); mu=e.mu
st={'t':None,'it':-1}
def ent(mu,addr,size,ud):
    t=mu.reg_read(UC_RISCV_REG_A2); st['t']=[struct.unpack('<q',mu.mem_read(t+8*i,8))[0] for i in range(4)]; st['it']+=1
    e.log.append(('DE',st['it'],tuple(st['t'])))
a0=e.sym['p521_modinv64_update_de_62'][0]; mu.hook_add(UC_HOOK_CODE, ent, begin=a0, end=a0)
random.seed(int(sys.argv[2])); T=int(sys.argv[3]); show=int(sys.argv[4]) if len(sys.argv)>4 else 0
tot_all=[]; tot_mat=[]; agree=0; nmat=0
for run in range(T):
    st['it']=-1
    k=random.randrange(1,N); out,log=e.call('h_scalar_inv',k.to_bytes(66,'big')); assert (int.from_bytes(out,'big')*k)%N==1
    cur=None; mc=0; it=-1; per=collections.defaultdict(list)
    for x in log:
        if x[0]=='DE': cur=dict(zip('uvqr',x[2])); it=x[1]; continue
        fn,a,kind,r1,r2,c=x
        if fn=='p521_modinv64' and kind=='mul' and cur:
            s=r1-2**64 if r1>=2**63 else r1
            names=[n for n,vv in cur.items() if vv==s]
            if names and abs(s)>1:   # exact match to a matrix entry (skip 0/+-1 to avoid ambiguous matches)
                nmat+=1; agree+= (c==lat(r1)); mc+=c; per[it].append((names[0],s,c))
    tot_all.append(sum(x[5] for x in log if x[0]!='DE')); tot_mat.append(mc)
    if run<show:
        print('k = 0x%x'%k)
        for i in (0,1,len(per)-1):
            print('  iteration %2d: '%i + ', '.join('%s=%+d (bitlen %d) MUL %d cyc'%(n,s,abs(s).bit_length(),c) for n,s,c in per[i][:4]))
print('runs %d: matrix-entry MULs in inlined update_fg_62 %d, latency == Rocket closed form for all: %s'%(T,nmat,agree==nmat))
print('s_mul cycles of those MULs per inversion: min %d max %d sd %.1f distinct %d'%(min(tot_mat),max(tot_mat),statistics.pstdev(tot_mat),len(set(tot_mat))))
print('all modinv64 MUL/MULH s_mul cycles per inversion: min %d max %d sd %.1f distinct %d of %d'%(min(tot_all),max(tot_all),statistics.pstdev(tot_all),len(set(tot_all)),T))
