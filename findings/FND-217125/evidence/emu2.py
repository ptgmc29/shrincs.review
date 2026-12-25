# Unicorn RV64 run of the pinned libsecp521r1 (riscv64 gcc 13.3 -O2) p521_ecmult_const(P, q).
# Hooks p521_fe_mul_inner and p521_fe_sqr_inner: for each MUL (low half) record rs1, whether rs1 equals a limb of
# operand a (a1) or b (a2) at entry, and the Rocket MulDiv s_mul cycles (closed form, bit-exact vs Multiplier.scala
# in rocket_muldiv_model.py). MULH*: isHi, never early-out, 8 cycles.
import struct, sys
from elftools.elf.elffile import ELFFile
from unicorn import *
from unicorn.riscv_const import *
def lat(x, w=64):
    x &= (1<<w)-1; n = w//8
    for c in range(1, n-1):
        if x >> (8*c) == 0: return c+1
    return n
RG = [UC_RISCV_REG_X0+i for i in range(32)]
class Emu:
    def __init__(s, path):
        f = ELFFile(open(path,'rb')); s.mu = mu = Uc(UC_ARCH_RISCV, UC_MODE_RISCV64)
        for seg in f.iter_segments():
            if seg['p_type'] != 'PT_LOAD': continue
            a = seg['p_vaddr'] & ~0xfff; e = (seg['p_vaddr']+seg['p_memsz']+0xfff) & ~0xfff
            mu.mem_map(a, e-a); mu.mem_write(seg['p_vaddr'], seg.data())
        s.sym = {x.name:(x['st_value'],x['st_size']) for x in f.get_section_by_name('.symtab').iter_symbols() if x.name}
        mu.mem_map(0x7f000000, 0x400000); s.STOP = 0x7f3ff000
        for n in ('p521_fe_mul_inner','p521_fe_sqr_inner'):
            a,l = s.sym[n]; mu.hook_add(UC_HOOK_CODE, s.hk, begin=a, end=a+l-1, user_data=(n,a))
    def hk(s, mu, addr, size, ud):
        n, base = ud
        if addr == base:
            regs = (UC_RISCV_REG_A1, UC_RISCV_REG_A2) if n.endswith('mul_inner') else (UC_RISCV_REG_A1, UC_RISCV_REG_A1)
            s.cur = (n, [struct.unpack('<9Q', mu.mem_read(mu.reg_read(r), 72)) for r in regs]); s.calls += 1
        if size != 4: return
        ins = struct.unpack('<I', mu.mem_read(addr,4))[0]
        if (ins & 0x7f) != 0x33 or (ins>>25) != 1 or ((ins>>12)&7) > 3: return
        rs1 = mu.reg_read(RG[(ins>>15)&31]); f3 = (ins>>12)&7
        c = lat(rs1) if f3 == 0 else 8
        src = 'a' if rs1 in s.cur[1][0] else ('b' if rs1 in s.cur[1][1] else '-')
        s.log.append((s.cur[0], s.calls, f3, src, rs1, c))
    def call(s, name):
        mu = s.mu; s.log = []; s.calls = 0
        mu.reg_write(UC_RISCV_REG_SP, 0x7f3f0000); mu.reg_write(UC_RISCV_REG_RA, s.STOP)
        mu.emu_start(s.sym[name][0], s.STOP)
        return s.log
    def w(s, name, data): s.mu.mem_write(s.sym[name][0], bytes(data))
    def r(s, name, k): return bytes(s.mu.mem_read(s.sym[name][0], k))
