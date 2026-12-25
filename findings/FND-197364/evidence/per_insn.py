# Per-instruction breakdown for one p521_scalar_inverse on the M4K build: executions and rt<2^16 executions per multiply site.
import sys,random,collections,re,subprocess
exec(open('m4k_measure.py').read().split('op=sys.argv[1]')[0])
import bisect
fn=sorted((int(m.group(1),16),m.group(2)) for m in re.finditer(r'^([0-9a-f]{8}) <([^>]+)>:',dis,re.M))
def fname(a): i=bisect.bisect_right([x[0] for x in fn],a)-1; return fn[i][1]
def run2(a):
    mu=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32+UC_MODE_LITTLE_ENDIAN)
    mu.mem_map(0x400000,0x20000); mu.mem_map(0x7f000000,0x100000)
    for seg in elf.iter_segments():
        if seg['p_type']=='PT_LOAD': mu.mem_write(seg['p_vaddr'],seg.data())
    mu.mem_write(sym['inbuf'],b'i'+a.to_bytes(66,'big')+(1).to_bytes(66,'big'))
    ex=collections.Counter(); sm=collections.Counter()
    def hook(uc,addr,size,ud):
        if addr in MULS:
            w=int.from_bytes(uc.mem_read(addr,4),'little'); rt=uc.reg_read(REG[(w>>16)&31])&0xffffffff
            ex[addr]+=1; sm[addr]+= rt<0x10000
    mu.hook_add(UC_HOOK_CODE,hook); mu.reg_write(UC_MIPS_REG_SP,0x7f0ff000); mu.reg_write(UC_MIPS_REG_RA,0)
    try: mu.emu_start(sym['run_op'],0,count=50_000_000)
    except UcError: pass
    return ex,sm
random.seed(int(sys.argv[1]))
ks=[random.randrange(1,N) for _ in range(3)]
R=[run2(k) for k in ks]
print('site function insn : executions / rt<2^16 for 3 secret nonces')
for a in sorted(R[0][0]):
    print('0x%x %-36s %-6s: %s'%(a,fname(a),MULS[a],'  '.join('%d/%d'%(r[0][a],r[1][a]) for r in R)))
