# Run the pinned libsecp521r1 RV64 build in Unicorn; for every MUL/MULW (low half) executed inside
# p521_modinv64 / p521_modinv64_update_de_62 (and inlined callees), record rs1 and the Rocket MulDiv
# s_mul cycle count (mulUnroll=8, mulEarlyOut: closed form checked bit-exactly against Multiplier.scala
# in FND-195389 evidence rocket_muldiv_model.py). MULH* have isHi=1: never early-out, 8 cycles.
import sys, struct
from elftools.elf.elffile import ELFFile
from unicorn import *
from unicorn.riscv_const import *
def lat(x, w=64):
    x &= (1<<w)-1
    n = w//8
    for c in range(1, n-1):
        if x >> (8*c) == 0: return c+1
    return n
RG = [UC_RISCV_REG_X0+i for i in range(32)]
class Emu:
    def __init__(s, path, funcs=('p521_modinv64','p521_modinv64_update_de_62')):
        f = ELFFile(open(path,'rb')); s.mu = mu = Uc(UC_ARCH_RISCV, UC_MODE_RISCV64)
        for seg in f.iter_segments():
            if seg['p_type'] != 'PT_LOAD': continue
            a = seg['p_vaddr'] & ~0xfff; e = (seg['p_vaddr']+seg['p_memsz']+0xfff) & ~0xfff
            mu.mem_map(a, e-a); mu.mem_write(seg['p_vaddr'], seg.data())
        s.sym = {x.name:(x['st_value'],x['st_size']) for x in f.get_section_by_name('.symtab').iter_symbols() if x.name}
        mu.mem_map(0x7f000000, 0x400000); s.STOP = 0x7f3ff000
        s.ranges = [(s.sym[n][0], s.sym[n][0]+s.sym[n][1], n) for n in funcs]
        s.log = []
        for a,e,n in s.ranges: mu.hook_add(UC_HOOK_CODE, s.hk, begin=a, end=e-1, user_data=n)
    def hk(s, mu, addr, size, fn):
        if size != 4: return
        ins = struct.unpack('<I', mu.mem_read(addr,4))[0]; op = ins & 0x7f; f3 = (ins>>12)&7; f7 = ins>>25
        if f7 != 1 or op not in (0x33, 0x3b) or f3 > 3: return
        rs1 = mu.reg_read(RG[(ins>>15)&31]); rs2 = mu.reg_read(RG[(ins>>20)&31])
        if op == 0x3b: c = lat(rs1, 32) + 0; kind='mulw'   # halfWidth: count starts at 4, 4 more steps max
        elif f3 == 0: c = lat(rs1); kind='mul'
        else: c = 8; kind='mulh'
        s.log.append((fn, addr, kind, rs1, rs2, c))
    def call(s, name, inp):
        mu = s.mu; s.log = []
        mu.mem_write(s.sym['h_in'][0], bytes(inp))
        mu.reg_write(UC_RISCV_REG_SP, 0x7f3f0000); mu.reg_write(UC_RISCV_REG_RA, s.STOP)
        mu.emu_start(s.sym[name][0], s.STOP)
        return bytes(mu.mem_read(s.sym['h_out'][0], 66)), s.log
