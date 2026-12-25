import sys, os, struct, random, collections
from elftools.elf.elffile import ELFFile
from unicorn import *
from unicorn.ppc_const import *
B=sys.argv[1]; fn=sys.argv[2]; n=int(sys.argv[3]); seed=int(sys.argv[4]) if len(sys.argv)>4 else 1
ef=ELFFile(open(B,'rb')); syms={s.name:s['st_value'] for s in ef.get_section_by_name('.symtab').iter_symbols()}
def mk():
    mu=Uc(UC_ARCH_PPC, UC_MODE_PPC32|UC_MODE_BIG_ENDIAN)
    for seg in ef.iter_segments():
        if seg['p_type']!='PT_LOAD': continue
        a=seg['p_vaddr']&~0xfff; e=(seg['p_vaddr']+seg['p_memsz']+0xfff)&~0xfff
        mu.mem_map(a,e-a); mu.mem_write(seg['p_vaddr'],seg.data())
    mu.mem_map(0x70000000,0x100000)   # stack
    mu.mem_map(0x60000000,0x20000)    # tls/r2 area (canary at r2-0x7008)
    mu.mem_map(0x50000000,0x10000)    # buffers
    mu.mem_map(0x40000000,0x1000)     # stop
    return mu
mu=mk()
REGS=[UC_PPC_REG_0+i for i in range(32)]
rec=[]
cnt=[0]
def hook(mu,addr,size,ud):
    w=struct.unpack('>I',mu.mem_read(addr,4))[0]
    if (w>>26)==31:
        xo=(w>>1)&0x1ff
        if xo in (235,75,11):
            ra=(w>>16)&31; rb=(w>>11)&31
            va=mu.reg_read(REGS[ra]); vb=mu.reg_read(REGS[rb])
            rec.append((xo,va&0xffffffff,vb&0xffffffff))
    cnt[0]+=1
mu.hook_add(UC_HOOK_CODE,hook)
def sbits(v):  # significant bits as signed 32-bit (sign-extension early exit)
    if v&0x80000000: v=(~v)&0xffffffff
    return v.bit_length()
def ubits(v): return v.bit_length()
random.seed(seed)
N=0x01FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFA51868783BF2F966B7FCC0148F709A5D03BB5C9B8899C47AEBB6FB71E91386409
P=2**521-1
print("fn",fn,"binary",B)
rows=[]
for t in range(n):
    rec.clear(); cnt[0]=0
    mod = N if fn in ('h_inv','h_smul') else P
    xs=[random.randrange(1,mod) for _ in range(2)]
    if t==0: xs=[1,1]
    if t==1: xs=[mod-1,mod-1]
    if t==2: xs=[2**260+1,3]
    for i,x in enumerate(xs): mu.mem_write(0x50000100+0x100*i, x.to_bytes(66,'big'))
    mu.mem_write(0x50000000,b'\0'*66)
    for r in REGS: mu.reg_write(r,0)
    mu.reg_write(UC_PPC_REG_1,0x700ff000); mu.reg_write(UC_PPC_REG_2,0x60010000)
    mu.reg_write(UC_PPC_REG_3,0x50000000); mu.reg_write(UC_PPC_REG_4,0x50000100); mu.reg_write(UC_PPC_REG_5,0x50000200)
    mu.reg_write(UC_PPC_REG_LR,0x40000000)
    mu.emu_start(syms[fn],0x40000000,count=50_000_000)
    out=int.from_bytes(mu.mem_read(0x50000000,66),'big')
    if fn=='h_inv' or fn=='h_finv': ok = (out*xs[0])%mod==1
    else: ok = out==(xs[0]*xs[1])%mod
    # e200z0 model: 8x32 array, early out after the last significant byte of one operand: 1-4 cycles
    cyc=lambda b: max(1,min(4,(b+7)//8))
    cB=cA=0
    for xo,va,vb in rec:
        f = sbits if xo in (235,75) else ubits
        cB+=cyc(f(vb)); cA+=cyc(f(va))
    rows.append((t,len(rec),ok,{'cyc_rB':cB,'cyc_rA':cA},cnt[0]))
    if t<4: print(f"input {t}: insns={cnt[0]} muls={len(rec)} correct={ok} mul-cycles(rB rule)={cB} (rA rule)={cA} (fixed 4-cycle would be {4*len(rec)})")
# summary
print("all correct:",all(r[2] for r in rows),"| insn counts distinct:",len(set(r[4] for r in rows)),"| mul counts distinct:",len(set(r[1] for r in rows)))
for k in ('cyc_rB','cyc_rA'):
    v=[r[3][k] for r in rows[3:]]
    print(f"{k}: random secret inputs: multiply cycles min {min(v)} max {max(v)} spread {max(v)-min(v)} distinct {len(set(v))}/{len(v)}")
