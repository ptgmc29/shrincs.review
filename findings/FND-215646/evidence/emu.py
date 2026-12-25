import sys, random
from elftools.elf.elffile import ELFFile
from unicorn import *
from unicorn.riscv_const import *
P = 2**521-1
N = int('01FF' + 'FFFFFFFF'*7 + 'FFFFFFFA' + '51868783BF2F966B7FCC0148F709A5D03BB5C9B8899C47AEBB6FB71E91386409', 16)
REG = [UC_RISCV_REG_X0+i for i in range(32)]
class Emu:
    def __init__(s, path):
        f = ELFFile(open(path,'rb'))
        s.uc = Uc(UC_ARCH_RISCV, UC_MODE_RISCV64)
        s.sym = {x.name: x['st_value'] for x in f.get_section_by_name('.symtab').iter_symbols()}
        for seg in f.iter_segments():
            if seg['p_type'] != 'PT_LOAD': continue
            a = seg['p_vaddr'] & ~0xfff; e = (seg['p_vaddr']+seg['p_memsz']+0xfff) & ~0xfff
            s.uc.mem_map(a, e-a); s.uc.mem_write(seg['p_vaddr'], seg.data())
        s.uc.mem_map(0x7f000000, 0x100000)
        s.code = {}; s.n=s.split=s.nw=s.cyc=0
        s.uc.hook_add(UC_HOOK_CODE, s.hook)
    def hook(s, uc, addr, size, _):
        if size != 4: return
        w = int.from_bytes(uc.mem_read(addr,4),'little')
        op = w & 0x7f; f3 = (w>>12)&7; f7 = w>>25
        if f7 != 1 or f3 > 3: return
        if op == 0x3b:
            s.nw += 1; s.cyc += 3; return
        if op != 0x33: return
        a = uc.reg_read(REG[(w>>15)&31]) & (2**64-1); b = uc.reg_read(REG[(w>>20)&31]) & (2**64-1)
        sa = f3 in (0,1,2); sb = f3 in (0,1)
        def ok(x, sg):
            h = x >> 32
            return h == 0 or (h == 0xffffffff and sg)
        ns = ok(a,sa) and ok(b,sb)
        if getattr(s,'rec',None) is not None: s.rec.append((f3,a,b,ns))
        s.n += 1; s.split += (not ns); s.cyc += 3 if ns else 6
        s.code[addr] = s.code.get(addr,[0,0]); s.code[addr][0 if ns else 1] += 1
    def run(s, mode, x):
        uc = s.uc
        uc.mem_write(s.sym['in_buf'], x.to_bytes(66,'big'))
        uc.mem_write(s.sym['mode'], mode.to_bytes(4,'little'))
        uc.reg_write(UC_RISCV_REG_SP, 0x7f0f0000); uc.reg_write(UC_RISCV_REG_GP, s.sym.get('__global_pointer$',0)); uc.reg_write(UC_RISCV_REG_RA, 0)
        s.n = s.split = s.nw = s.cyc = 0
        try: uc.emu_start(s.sym['entry'], 0)
        except UcError as e: s.err = str(e)
        pc = uc.reg_read(UC_RISCV_REG_PC); s.pc = pc
        out = int.from_bytes(uc.mem_read(s.sym['out_buf'],66),'big')
        return out, s.n, s.split, s.cyc
if __name__ == '__main__':
    e = Emu(sys.argv[1]); mode = int(sys.argv[2]); cnt = int(sys.argv[3]); seed = int(sys.argv[4]) if len(sys.argv)>4 else 1
    rnd = random.Random(seed); M = N if mode == 0 else P
    res = []
    for i in range(cnt):
        x = rnd.randrange(1, M)
        out, n, sp, cyc = e.run(mode, x)
        assert out == pow(x, -1, M), (hex(x), hex(out))
        res.append((n, sp, cyc)); print(hex(x)[:18], n, sp, n-sp, cyc, flush=True)
    sps = [r[1] for r in res]; cy = [r[2] for r in res]
    print('MULs/call', res[0][0], 'split min/max', min(sps), max(sps), 'distinct', len(set(sps)), 'cycles min/max', min(cy), max(cy))
