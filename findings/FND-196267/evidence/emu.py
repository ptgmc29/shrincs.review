#!/usr/bin/env python3
"""Run h.elf (pinned libsecp521r1 5576d1da, rv32 build) under Unicorn and charge every MUL the
Ibex RV32MSlow latency from rtl/ibex_multdiv_slow.sv (lowRISC/ibex 011fb999), data_ind_timing=0:
IDLE(1) + COMP(bitlen(op_b)-1) + LAST(1) cycles, i.e. max(bitlen(rs2),1)+1, at most 33.
MULH/MULHU/MULHSU are fixed (33) and are counted separately as constant."""
import sys, re, struct
from unicorn import *
from unicorn.riscv_const import *
from elftools.elf.elffile import ELFFile
import os
ELF = os.environ.get('ELF','h.elf')
DIS = os.environ.get('DIS','h.dis')
REG = {n: getattr(__import__('unicorn.riscv_const', fromlist=['x']), 'UC_RISCV_REG_' + n.upper()) for n in
       ['zero','ra','sp','gp','tp','t0','t1','t2','s0','s1','a0','a1','a2','a3','a4','a5','a6','a7',
        's2','s3','s4','s5','s6','s7','s8','s9','s10','s11','t3','t4','t5','t6']}
muls = {}
for line in open(DIS):
    m = re.match(r'\s*([0-9a-f]+):\s+mul\s+(\w+),\s*(\w+),\s*(\w+)', line)
    if m: muls[int(m.group(1), 16)] = (m.group(3), m.group(4))
f = ELFFile(open(ELF, 'rb'))
sym = {s.name: s['st_value'] for s in f.get_section_by_name('.symtab').iter_symbols()}
def cost(b):
    n = b.bit_length()
    return max(n, 1) + 1
class Run:
    def __init__(self):
        uc = Uc(UC_ARCH_RISCV, UC_MODE_RISCV32)
        for seg in f.iter_segments():
            if seg['p_type'] != 'PT_LOAD': continue
            lo = seg['p_vaddr'] & ~0xfff; hi = (seg['p_vaddr'] + seg['p_memsz'] + 0xfff) & ~0xfff
            uc.mem_map(lo, hi - lo)
            uc.mem_write(seg['p_vaddr'], seg.data())
        uc.mem_map(0x80000000 - 0x100000, 0x200000)
        self.uc = uc; self.cyc = 0; self.n = 0; self.trace = []
        for a in muls:
            uc.hook_add(UC_HOOK_CODE, self.onmul, begin=a, end=a)
        uc.hook_add(UC_HOOK_INTR, lambda u, i, d: u.emu_stop())
        self.img = {seg['p_vaddr']: seg.data() for seg in f.iter_segments() if seg['p_type'] == 'PT_LOAD'}
    def onmul(self, uc, addr, size, d):
        rs1, rs2 = muls[addr]
        b = uc.reg_read(REG[rs2])
        c = cost(b); self.cyc += c; self.n += 1
        if self.keep: self.trace.append((addr, c))
    def go(self, mode, x, y=b'\0'*66, keep=False):
        uc = self.uc
        for va, data in self.img.items(): uc.mem_write(va, data)   # fresh data each run
        uc.mem_write(sym['g_mode'], struct.pack('<I', mode))
        uc.mem_write(sym['g_in'], x); uc.mem_write(sym['g_in2'], y)
        self.cyc = 0; self.n = 0; self.trace = []; self.keep = keep
        uc.reg_write(UC_RISCV_REG_SP, 0x80000000)
        if '__global_pointer$' in sym: uc.reg_write(UC_RISCV_REG_GP, sym['__global_pointer$'])
        uc.emu_start(sym['hstart'], 0, timeout=0, count=0)
        return self.cyc, self.n, bytes(uc.mem_read(sym['g_out'], 66))
if __name__ == '__main__':
    import os
    r = Run()
    n = 0x01FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFA51868783BF2F966B7FCC0148F709A5D03BB5C9B8899C47AEBB6FB71E91386409
    for i in range(3):
        k = int.from_bytes(os.urandom(66), 'big') % n
        c, cnt, out = r.go(0, k.to_bytes(66, 'big'))
        print('inv', c, cnt, int.from_bytes(out, 'big') == pow(k, -1, n))
