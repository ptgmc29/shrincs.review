# Pipeline-aware XScale multiply model (written by a disproof reviewer, field-only isolation added by L2). Issue/result/resource latencies per
# Intel XScale Core Developer's Manual ch.10 definitions (as recalled; see report).
import sys, struct, collections
from unicorn import *
from unicorn.arm_const import *
from elftools.elf.elffile import ELFFile
import capstone
from capstone import arm as A
elf=sys.argv[1]
e=ELFFile(open(elf,'rb'))
mu=Uc(UC_ARCH_ARM, UC_MODE_ARM)
text=[]
for seg in e.iter_segments():
    if seg['p_type']!='PT_LOAD': continue
    va=seg['p_vaddr']; sz=seg['p_memsz']; base=va&~0xfff; end=(va+sz+0xfff)&~0xfff
    try: mu.mem_map(base,end-base)
    except UcError: pass
    mu.mem_write(va, seg.data())
syms={s.name:s['st_value'] for s in e.get_section_by_name('.symtab').iter_symbols()}
STK=0x70000000; mu.mem_map(STK-0x100000,0x100000); RET=0x7f000000; mu.mem_map(RET,0x1000)
hooked={a for n,a in syms.items() if n.startswith('XSH_')}
cs=capstone.Cs(capstone.CS_ARCH_ARM,capstone.CS_MODE_ARM); cs.detail=True
UCREG={}
for i in range(13): UCREG[getattr(A,'ARM_REG_R%d'%i)]=UC_ARM_REG_R0+i
UCREG[A.ARM_REG_SP]=UC_ARM_REG_SP; UCREG[A.ARM_REG_LR]=UC_ARM_REG_LR
LONG={'umull','umlal','smull','smlal'}; SHORT={'mul','mla'}
def cls(x): return 0 if x>>15==0 else (1 if x>>27==0 else 2)
dec={}  # addr -> tuple
def decode(addr):
    code=bytes(mu.mem_read(addr,4))
    ins=next(cs.disasm(code,addr),None)
    if ins is None: return ('o',(),(),None,None)
    r,w=ins.regs_access()
    r=tuple(x for x in r if x!=A.ARM_REG_CPSR and x!=A.ARM_REG_PC); w=tuple(x for x in w if x!=A.ARM_REG_CPSR and x!=A.ARM_REG_PC)
    m=ins.mnemonic
    base=m[:5] if m[:5] in LONG else (m[:3] if m[:3] in SHORT and not m.startswith('mls') else m)
    if base in LONG:
        op=struct.unpack('<I',code)[0]
        ops=[o.reg for o in ins.operands]
        sbit=(op>>20)&1
        return ('L',r,w,(ops[0],ops[1],UCREG[ops[3]],sbit),None)
    if base in SHORT and (struct.unpack('<I',code)[0]&0x0fc000f0)==0x00000090:
        op=struct.unpack('<I',code)[0]; ops=[o.reg for o in ins.operands]
        rs=ops[2]
        return ('S',r,w,(ops[0],UCREG[rs],(op>>20)&1,base=='mla'),None)
    if m.startswith('ldr') or m.startswith('ldm') or m.startswith('pop'):
        return ('l',r,w,None,None)
    if ins.group(capstone.CS_GRP_JUMP) or m.startswith('b'):
        return ('b',r,w,None,None)
    return ('o',r,w,None,None)
# pre-scan text for multiplies to hook
mulq=[]  # classes recorded in execution order
FIELD_ONLY=True
def on_mul(uc,addr,size,ud):
    # field-multiply sites (XSH_ labels) use the real Rs class; every other multiply
    # (scalar p521_mul64, modinv32: other function groups, filed separately) is pinned to class 1
    mulq.append(cls(uc.reg_read(ud)) if (addr in hooked or not FIELD_ONLY) else 1)
for sec in e.iter_sections():
    if sec.name=='.text':
        d=sec.data(); va=sec['sh_addr']
        for off in range(0,len(d),4):
            op=struct.unpack_from('<I',d,off)[0]
            if (op&0x0f0000f0)==0x00000090 and (op>>28)!=0xf and ((op>>21)&7) in (0,1,4,5,6,7):
                try: k=decode(va+off)
                except KeyError: continue
                if k[0]=='L': mu.hook_add(UC_HOOK_CODE,on_mul,k[3][2],begin=va+off,end=va+off)
                elif k[0]=='S': mu.hook_add(UC_HOOK_CODE,on_mul,k[3][1],begin=va+off,end=va+off)
class Model:
    def __init__(s,mode,bp): s.mode=mode; s.bp=bp; s.t=0; s.ready=collections.defaultdict(int); s.mulfree=0; s.stall_h=0; s.stall_o=0; s.btb={}; s.misp=0
    def step(s,addr,k,c):
        kind,r,w,mi,_=k
        if kind in 'LS' and s.mode is not None: c=s.mode
        t0=s.t; iss=t0
        for x in r:
            v=s.ready[x]
            if v>iss: iss=v
        if kind in 'LS' and s.mulfree>iss: iss=s.mulfree
        st=iss-t0
        if st:
            s.stall_o+=st
        if kind=='L':
            lo,hi,_,sb=mi
            if sb: il=3+c; s.ready[lo]=s.ready[hi]=iss+il; s.mulfree=iss+il
            else: il=2; s.ready[lo]=iss+2+c; s.ready[hi]=iss+3+c; s.mulfree=iss+2+c
        elif kind=='S':
            rd,_,sb,mla=mi
            if sb: il=2+c; s.ready[rd]=iss+il; s.mulfree=iss+il
            else:
                il=1; s.ready[rd]=iss+1+c+(1 if mla else 0); s.mulfree=iss+1+(c if mla else 0)
        elif kind=='l':
            il=1
            for x in w: s.ready[x]=iss+3
        else:
            il=1
            for x in w: s.ready[x]=iss+1
        s.t=iss+il
    def branch(s,addr,taken):
        if not s.bp: return
        i=(addr>>2)&127; ent=s.btb.get(i)
        if ent is None or ent[0]!=addr:
            pred=False
            if taken: s.btb[i]=[addr,2]
        else:
            pred=ent[1]>=2
            ent[1]=min(3,ent[1]+1) if taken else max(0,ent[1]-1)
        if pred!=taken: s.t+=4; s.misp+=1
models={'actual':Model(None,False),'all1':Model(1,False),'actual+bp':Model(None,True)}
prev=[None]; marks=[]; ninstr=[0]
def flush(nextaddr):
    p=prev[0]
    if p is None: return
    addr,size=p; qi=0
    lst=[]
    for a in range(addr,addr+size,4):
        k=dec.get(a)
        if k is None: k=dec[a]=decode(a)
        c=0
        if k[0] in 'LS':
            c=mulq[qi] if qi<len(mulq) else 0; qi+=1
        lst.append((a,k,c))
    del mulq[:]
    last=addr+size-4; isb=dec[last][0]=='b'; taken=(nextaddr!=addr+size)
    ninstr[0]+=len(lst)
    for m in models.values():
        for a,k,c in lst: m.step(a,k,c)
        if isb: m.branch(last,taken)
def on_block(uc,addr,size,ud):
    flush(addr)
    if addr==syms['mark']:
        marks.append((uc.reg_read(UC_ARM_REG_R0),ninstr[0],{n:(m.t,m.misp) for n,m in models.items()}))
    prev[0]=(addr,size)
mu.hook_add(UC_HOOK_BLOCK,on_block)
mu.reg_write(UC_ARM_REG_SP,STK-64); mu.reg_write(UC_ARM_REG_LR,RET)
mu.emu_start(syms['main'],RET)
print('main returned',mu.reg_read(UC_ARM_REG_R0))
names={1:'ecdsa_sign',2:'ec_pubkey_create'}
for (m0,n0,t0),(m1,n1,t1) in zip(marks,marks[1:]):
    lab=f"{names[m0//1000]} key{m0%1000}"
    print(f"{lab:24s} instrs {n1-n0:9d} | "+' | '.join(f"{n} {t1[n][0]-t0[n][0]}" for n in models)+f" | mispred {t1['actual+bp'][1]-t0['actual+bp'][1]}")
