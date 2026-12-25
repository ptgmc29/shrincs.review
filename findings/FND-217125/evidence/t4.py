# clang build: field mul/sqr are p521_fe_impl_mul / p521_fe_impl_sqr; hook all their MULs during h_ec (ecmult_const), total Rocket s_mul cycles.
import sys, struct, random, statistics as st
sys.path.insert(0,'.')
from elftools.elf.elffile import ELFFile
from unicorn import *; from unicorn.riscv_const import *
from emu2 import lat, RG
from pts import *
GS, NG = 5, 105
def windows(q):
    s = (q + (pow(2, GS*NG, n) - 1)) % n * pow(2,-1,n) % n
    return [(g, ((-((((s>>(g*GS))&31)>>4)^1)) ^ ((s>>(g*GS))&31)) & 15, ((((s>>(g*GS))&31)>>4)^1)) for g in range(NG-1,-1,-1)]
f = ELFFile(open('h_clang.elf','rb')); mu = Uc(UC_ARCH_RISCV, UC_MODE_RISCV64)
for seg in f.iter_segments():
    if seg['p_type'] != 'PT_LOAD': continue
    a = seg['p_vaddr'] & ~0xfff; e = (seg['p_vaddr']+seg['p_memsz']+0xfff) & ~0xfff; mu.mem_map(a, e-a); mu.mem_write(seg['p_vaddr'], seg.data())
sym = {x.name:(x['st_value'],x['st_size']) for x in f.get_section_by_name('.symtab').iter_symbols() if x.name}
mu.mem_map(0x7f000000, 0x400000); STOP = 0x7f3ff000; acc = [0]
def hk(mu, addr, size, _):
    if size != 4: return
    ins = struct.unpack('<I', mu.mem_read(addr,4))[0]
    if (ins & 0x7f) != 0x33 or (ins>>25) != 1 or ((ins>>12)&7) > 3: return
    acc[0] += lat(mu.reg_read(RG[(ins>>15)&31])) if ((ins>>12)&7) == 0 else 8
for nm in ('p521_fe_impl_mul','p521_fe_impl_sqr'):
    a,l = sym[nm]; mu.hook_add(UC_HOOK_CODE, hk, begin=a, end=a+l-1)
def run(P,q):
    mu.mem_write(sym['h_in'][0], tobytes(P)); mu.mem_write(sym['h_q'][0], q.to_bytes(66,'big')); acc[0]=0
    mu.reg_write(UC_RISCV_REG_SP, 0x7f3f0000); mu.reg_write(UC_RISCV_REG_RA, STOP); mu.emu_start(sym['h_ec'][0], STOP); return acc[0]
Q = small_x_points(5)[0]; j=0; P = Q; ctl = mul(random.Random(7).randrange(1,n), (Gx,Gy)); rng = random.Random(11)
X=[];Y=[];C=[]
for k in range(int(sys.argv[1]) if len(sys.argv)>1 else 12):
    q=rng.randrange(1,n); cj=sum(1 for g,i,ng in windows(q)[1:] if i==j); y=run(P,q); c=run(ctl,q); X.append(cj);Y.append(y);C.append(c)
    print('clang q%02d idx==0 windows %2d chosen %d control %d'%(k,cj,y,c), flush=True)
def lin(x,y):
    mx,my=st.mean(x),st.mean(y); b=sum((a-mx)*(d-my) for a,d in zip(x,y))/sum((a-mx)**2 for a in x)
    r=b*(sum((a-mx)**2 for a in x)/sum((d-my)**2 for d in y))**.5 if len(set(y))>1 else 0; return b,r
print('clang chosen slope %.1f r=%.3f | control slope %.1f r=%.3f'%(lin(X,Y)+lin(X,C)))
