# Unicorn PPC32 run of the real -O2/-Os binary; hooks every mullw/mulhw/mulhwu inside p521_fe_mul_inner and p521_fe_sqr_inner
# and scores it with the e200z0 early-out model (1-4 cycles = significant bytes of one operand; both operand rules).
import sys, struct, random
from elftools.elf.elffile import ELFFile
from unicorn import *
from unicorn.ppc_const import *
B=sys.argv[1]; fn=sys.argv[2]; n=int(sys.argv[3]); seed=int(sys.argv[4])
ef=ELFFile(open(B,'rb')); st=ef.get_section_by_name('.symtab')
syms={s.name:(s['st_value'],s['st_size']) for s in st.iter_symbols()}
mu=Uc(UC_ARCH_PPC, UC_MODE_PPC32|UC_MODE_BIG_ENDIAN)
for seg in ef.iter_segments():
    if seg['p_type']!='PT_LOAD': continue
    a=seg['p_vaddr']&~0xfff; e=(seg['p_vaddr']+seg['p_memsz']+0xfff)&~0xfff
    mu.mem_map(a,e-a); mu.mem_write(seg['p_vaddr'],seg.data())
mu.mem_map(0x70000000,0x100000); mu.mem_map(0x60000000,0x20000); mu.mem_map(0x50000000,0x10000); mu.mem_map(0x40000000,0x1000)
REGS=[UC_PPC_REG_0+i for i in range(32)]
rec=[]; calls={'mul':0,'sqr':0}
def mkhook(tag):
    def hook(mu,addr,size,ud):
        w=struct.unpack('>I',mu.mem_read(addr,4))[0]
        if (w>>26)==31 and ((w>>1)&0x1ff) in (235,75,11):
            xo=(w>>1)&0x1ff; ra=(w>>16)&31; rb=(w>>11)&31
            rec.append((tag,xo,mu.reg_read(REGS[ra])&0xffffffff,mu.reg_read(REGS[rb])&0xffffffff))
    return hook
for tag,name in (('mul','p521_fe_mul_inner'),('sqr','p521_fe_sqr_inner')):
    a,s=syms[name]; mu.hook_add(UC_HOOK_CODE,mkhook(tag),begin=a,end=a+s-1)
    mu.hook_add(UC_HOOK_CODE,lambda m,ad,sz,ud,t=tag: calls.__setitem__(t,calls[t]+1),begin=a,end=a)
def sbits(v):
    if v&0x80000000: v=(~v)&0xffffffff
    return v.bit_length()
cyc=lambda b: max(1,min(4,(b+7)//8))
P=2**521-1; N=0x01FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFA51868783BF2F966B7FCC0148F709A5D03BB5C9B8899C47AEBB6FB71E91386409
Gx=0xc6858e06b70404e9cd9e3ecb662395b4429c648139053fb521f828af606b4d3dbaa14b5e77efe75928fe1dc127a2ffa8de3348b3c1856a429bf97e7e31c2e5bd66
Gy=0x11839296a789a3bc0045c8a5fb42c7d1bd998f54449579b446817afbd17273e662c97ee72995ef42640c550b9013fad0761353c7086a272c24088be94769fd16650
A=P-3
def add(p,q):
    if p is None: return q
    if q is None: return p
    if p[0]==q[0]:
        if (p[1]+q[1])%P==0: return None
        l=(3*p[0]*p[0]+A)*pow(2*p[1],-1,P)%P
    else: l=(q[1]-p[1])*pow(q[0]-p[0],-1,P)%P
    x=(l*l-p[0]-q[0])%P; return (x,(l*(p[0]-x)-p[1])%P)
def smul(k):
    r=None; q=(Gx,Gy)
    while k:
        if k&1: r=add(r,q)
        q=add(q,q); k>>=1
    return r
def run(k):
    rec.clear(); calls['mul']=calls['sqr']=0
    mu.mem_write(0x50000100,k.to_bytes(66,'big')); mu.mem_write(0x50000000,b'\0'*198)
    for r in REGS: mu.reg_write(r,0)
    mu.reg_write(UC_PPC_REG_1,0x700ff000); mu.reg_write(UC_PPC_REG_2,0x60010000)
    mu.reg_write(UC_PPC_REG_3,0x50000000); mu.reg_write(UC_PPC_REG_4,0x50000100); mu.reg_write(UC_PPC_REG_LR,0x40000000)
    mu.emu_start(syms[fn][0],0x40000000,count=200_000_000)
    o=mu.mem_read(0x50000000,198); X,Y,Z=(int.from_bytes(o[i:i+66],'big') for i in (0,66,132))
    zi=pow(Z,-1,P); ok=(X*zi*zi%P, Y*zi*zi*zi%P)==smul(k)
    cB={'mul':0,'sqr':0}; cA={'mul':0,'sqr':0}
    for tag,xo,va,vb in rec:
        f=sbits if xo in (235,75) else (lambda v:v.bit_length())
        cB[tag]+=cyc(f(vb)); cA[tag]+=cyc(f(va))
    return ok,len(rec),dict(calls),cB,cA
random.seed(seed)
print("fn",fn,"binary",B,"seed",seed)
ks=[1,2,N-1,2**520,2**260+1]+[random.randrange(1,N) for _ in range(n)]
res=[]
for i,k in enumerate(ks):
    ok,m,c,cB,cA=run(k); res.append((k,ok,m,c,cB,cA))
    tag='edge' if i<5 else 'rand'
    print(f"{tag} k={k:#x}"[:40]+f"... correct={ok} kernel-calls={c} kernel-muls={m} cyc_rB mul={cB['mul']} sqr={cB['sqr']} tot={cB['mul']+cB['sqr']} | cyc_rA tot={cA['mul']+cA['sqr']} | fixed-4={4*m}")
ok2=run(ks[6])[3]==res[6][4]
print("repeat of key #6 gives identical counts:",ok2)
R=[r for r in res[5:]]
print("all correct:",all(r[1] for r in res),"| kernel mul counts distinct:",len(set(r[2] for r in R)),"| kernel call counts distinct:",len(set(tuple(sorted(r[3].items())) for r in R)))
for lab,ix in (('rB',4),('rA',5)):
    v=[r[ix]['mul']+r[ix]['sqr'] for r in R]
    print(f"cyc_{lab}: {len(v)} random keys: fe_mul_inner+fe_sqr_inner multiply cycles min {min(v)} max {max(v)} spread {max(v)-min(v)} distinct {len(set(v))}/{len(v)}")
