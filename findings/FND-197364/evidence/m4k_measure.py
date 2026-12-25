# Runs the pinned libsecp521r1 (mips-linux-gnu-gcc -EL -march=m4k -O2, 21x25/INT64 path) in the Unicorn MIPS32 emulator
# and records the rt operand of every MULT/MULTU/MADD/MADDU/MSUB/MSUBU/MUL. On the PIC32MX M4K high-performance MDU the
# multiplier checks only rt: a 16-bit rt passes the array once (latency 1), a 32-bit rt twice (latency 2)
# (DS61143H p.38; MIPS32 M4K SUM Table 2.1). Counts how many multiplies per call have a 16-bit rt, per secret input.
import sys,random,collections,re,subprocess
from unicorn import *; from unicorn.mips_const import *
from elftools.elf.elffile import ELFFile
L=[0xbb6fb71e91386409,0x3bb5c9b8899c47ae,0x7fcc0148f709a5d0,0x51868783bf2f966b,0xfffffffffffffffa,0xffffffffffffffff,0xffffffffffffffff,0xffffffffffffffff,0x1ff]
N=sum(w<<(64*i) for i,w in enumerate(L)); P=2**521-1
elf=ELFFile(open('h.elf','rb')); sym={s.name:s['st_value'] for s in elf.get_section_by_name('.symtab').iter_symbols()}
dis=subprocess.run(['mips-linux-gnu-objdump','-d','h.elf'],capture_output=True,text=True).stdout
MULS={int(m.group(1),16):m.group(2) for m in re.finditer(r'^\s+([0-9a-f]+):\s+[0-9a-f]{8}\s+(multu|mult|maddu|madd|msubu|msub|mul)\s',dis,re.M)}
REG=[UC_MIPS_REG_0+i for i in range(32)]
def run(op,a,b):
    mu=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32+UC_MODE_LITTLE_ENDIAN)
    mu.mem_map(0x400000,0x20000); mu.mem_map(0x7f000000,0x100000)
    for seg in elf.iter_segments():
        if seg['p_type']=='PT_LOAD': mu.mem_write(seg['p_vaddr'],seg.data())
    mu.mem_write(sym['inbuf'],op.encode()+a.to_bytes(66,'big')+b.to_bytes(66,'big'))
    st=collections.Counter()
    def hook(uc,addr,size,ud):
        if addr in MULS:
            w=int.from_bytes(uc.mem_read(addr,4),'little'); rt=uc.reg_read(REG[(w>>16)&31])&0xffffffff
            st['mul']+=1; st['z16']+= rt<0x10000; s=rt-(1<<32) if rt>>31 else rt; st['s16']+= -0x8000<=s<0x8000
    mu.hook_add(UC_HOOK_CODE,hook)
    mu.reg_write(UC_MIPS_REG_SP,0x7f0ff000); mu.reg_write(UC_MIPS_REG_RA,0)
    try: mu.emu_start(sym['run_op'],0,count=50_000_000)
    except UcError as e: pass
    got=int.from_bytes(mu.mem_read(sym['outbuf'],66),'big')
    exp={'m':a*b%N,'i':pow(a,-1,N),'a':(a+b)%N,'f':pow(a,-1,P),'g':a*b%P}[op]
    return got==exp,st
op=sys.argv[1]; random.seed(int(sys.argv[2])); n=int(sys.argv[3])
desc={'m':'p521_scalar_mul(secret d, fixed public e)','i':'p521_scalar_inverse(secret k)','a':'p521_scalar_add [control: no multiply]','f':'p521_fe_impl_inv(secret field element)','g':'p521_fe_impl_mul(secret, fixed public)'}[op]
M=P if op in 'fg' else N; e=random.randrange(1,M)
rows=[run(op,random.randrange(1,M),e) for _ in range(n)]
for k in ('z16','s16'):
    v=[r[1][k] for r in rows]; print('%s: %d secrets, results correct %s, multiplies/op %s, 16-bit rt (%s) per op: min %d max %d, %d distinct'%(desc,n,all(r[0] for r in rows),sorted(set(r[1]['mul'] for r in rows)),'rt<2^16' if k=='z16' else 'sign-extended 16-bit',min(v),max(v),len(set(v))))
d=random.randrange(1,M); r=[run(op,x,e)[1] for x in (d,d^1,d)]
print('  one secret / low bit flipped / same again: 16-bit rt (rt<2^16) %d / %d / %d'%tuple(x['z16'] for x in r))
