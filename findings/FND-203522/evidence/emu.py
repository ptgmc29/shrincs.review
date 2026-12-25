# Runs the freestanding XScale image under unicorn; at every UMULL/UMLAL that clang emitted for
# secp521r1_field_mul.h (p521_fe_mul_inner / p521_fe_sqr_inner), reads Rs (bits 11:8 of the opcode)
# and applies Intel XScale Core Developer's Manual Table 10-6 early-termination classes:
# Rs[31:15]==0 -> +0, Rs[31:27]==0 -> +1, else +2 extra cycles (as in FND-189960 / FND-198665 evidence).
import sys, struct, collections
from unicorn import *
from unicorn.arm_const import *
from elftools.elf.elffile import ELFFile
elf=sys.argv[1]
e=ELFFile(open(elf,'rb'))
mu=Uc(UC_ARCH_ARM, UC_MODE_ARM)
for seg in e.iter_segments():
    if seg['p_type']!='PT_LOAD': continue
    va=seg['p_vaddr']; sz=seg['p_memsz']; base=va&~0xfff; end=(va+sz+0xfff)&~0xfff
    try: mu.mem_map(base,end-base)
    except UcError: pass
    mu.mem_write(va, seg.data())
syms={s.name:s['st_value'] for s in e.get_section_by_name('.symtab').iter_symbols()}
STK=0x70000000; mu.mem_map(STK-0x100000,0x100000); RET=0x7f000000; mu.mem_map(RET,0x1000)
regs=[UC_ARM_REG_R0+i for i in range(13)]+[UC_ARM_REG_SP,UC_ARM_REG_LR,UC_ARM_REG_PC]
def rreg(i): return mu.reg_read(regs[i]) if i<13 else mu.reg_read([UC_ARM_REG_SP,UC_ARM_REG_LR,UC_ARM_REG_PC][i-13])
hooks={}
for n,a in syms.items():
    if n.startswith('XSH_'):
        op=struct.unpack('<I',mu.mem_read(a,4))[0]
        assert (op & 0x0f8000f0)==0x00800090, (n,hex(op))
        hooks[a]=((op>>8)&15, n.split('_L')[1])
RSMAX=[0];RSBIG=[0]
phase=[None]; data=collections.OrderedDict()
def cls(x): return 0 if x>>15==0 else (1 if x>>27==0 else 2)
def on_mul(uc,addr,size,ud):
    rs,line=hooks[addr]; v=rreg(rs); c=cls(v)
    d=data[phase[0]]; d['n']+=1; d['extra']+=c; d['h'][c]+=1; d['lines'][line]+=1; RSMAX[0]=max(RSMAX[0],v); RSBIG[0]+= (v>>30)!=0
def on_mark(uc,addr,size,ud):
    m=uc.reg_read(UC_ARM_REG_R0); phase[0]=(m, sum(1 for k in data if k[0]==m))
    data[phase[0]]={'n':0,'extra':0,'h':[0,0,0],'lines':collections.Counter()}
data[(0,0)]={'n':0,'extra':0,'h':[0,0,0],'lines':collections.Counter()}; phase[0]=(0,0)
for a in hooks: mu.hook_add(UC_HOOK_CODE,on_mul,begin=a,end=a)
mu.hook_add(UC_HOOK_CODE,on_mark,begin=syms['mark'],end=syms['mark'])
mu.reg_write(UC_ARM_REG_SP,STK-64); mu.reg_write(UC_ARM_REG_LR,RET)
mu.emu_start(syms['main'],RET)
print('image',elf,'| hooked UMULL/UMLAL sites in secp521r1_field_mul.h:',len(hooks),'| main returned',mu.reg_read(UC_ARM_REG_R0))
names={1:'ecdsa_sign',2:'ec_pubkey_create',0:'context_create'}
for k,d in data.items():
    m=k[0]; lab=('init' if m==0 else 'end' if m==9999 else f"{names[m//1000]} key{m%1000}"+(' (repeat)' if k[1] else ''))
    if m==9999: continue
    print(f"{lab:28s} field products {d['n']:8d} | extra XScale cycles {d['extra']:8d} | class0 {d['h'][0]:6d} class1 {d['h'][1]:8d} class2 {d['h'][2]:8d}")

print('Rs values: max',hex(RSMAX[0]),'| count >= 2^30:',RSBIG[0])
