#!/usr/bin/env python3
"""Run the pinned libsecp521r1 code (Intel XScale ARMv5TE ARM-state build) under Unicorn and model the XScale multiplier.
For every MUL/MLA/UMULL/UMLAL/SMULL/SMLAL the Rs register is read before it executes and its latency class is taken from
Intel XScale Core Developer's Manual 273473-002 s10.4.4 Table 10-6: class 0 if Rs[31:15] all 0 (all 0 or all 1 for
SMULL/SMLAL/MUL/MLA), class 1 if Rs[31:27] likewise, else class 2. Each class step adds one cycle of result and
resource (issue) latency, so sum_m below = total extra multiplier cycles over the fastest class.
Usage: trace_mull.py <elf> <scalar|fe> <n inputs> [seed]"""
import sys, random
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_ARM, UC_HOOK_CODE
from unicorn.arm_const import *
N = (1 << 521) - 0x5ae79787c40d069948033feb708f65a2fc44a36477663b851449048e16ec79bf7
P = (1 << 521) - 1
REGS = [UC_ARM_REG_R0+i for i in range(13)] + [UC_ARM_REG_SP, UC_ARM_REG_LR, UC_ARM_REG_PC]
def mval(x, signed):
    for k, sh in ((0, 15), (1, 27)):
        t = x >> sh
        if t == 0 or (signed and t == (0xffffffff >> sh)): return k
    return 2
elf = ELFFile(open(sys.argv[1], 'rb'))
syms = {}; funcs = []
for s in elf.get_section_by_name('.symtab').iter_symbols():
    if s['st_info']['type'] == 'STT_FUNC' and s['st_size']:
        syms[s.name] = s['st_value']; funcs.append((s['st_value'] & ~1, s['st_value'] + s['st_size'], s.name))
funcs.sort()
mu = Uc(UC_ARCH_ARM, UC_MODE_ARM)
lo = min(seg['p_vaddr'] for seg in elf.iter_segments() if seg['p_type'] == 'PT_LOAD') & ~0xfff
hi = max(seg['p_vaddr'] + seg['p_memsz'] for seg in elf.iter_segments() if seg['p_type'] == 'PT_LOAD')
mu.mem_map(lo, ((hi - lo) + 0xfff) & ~0xfff)
for seg in elf.iter_segments():
    if seg['p_type'] == 'PT_LOAD':
        mu.mem_write(seg['p_vaddr'], seg.data())
STK, BUF, STOP = 0x70000000, 0x60000000, 0x50000000
mu.mem_map(STK - 0x100000, 0x100000); mu.mem_map(BUF, 0x1000); mu.mem_map(STOP, 0x1000)
stats = {}
def fn_of(a):
    import bisect
    i = bisect.bisect_right(funcs, (a, 1 << 40, '')) - 1
    return funcs[i][2] if i >= 0 and funcs[i][0] <= a < funcs[i][1] else '?'
cache = {}
def hook(uc, addr, size, _):
    w = cache.get(addr)
    if w is None:
        insn = int.from_bytes(uc.mem_read(addr, 4), 'little')
        w = None
        if (insn & 0x0F0000F0) == 0x00000090:
            long_ = (insn >> 23) & 1; signed = (insn >> 22) & 1 if long_ else 1
            w = ((insn >> 8) & 15, signed, fn_of(addr), ('SMULL/SMLAL' if signed else 'UMULL/UMLAL') if long_ else 'MUL/MLA')
        cache[addr] = w if w else 0
    if w:
        rs, signed, fn, kind = w
        m = mval(uc.reg_read(REGS[rs]), signed)
        k = (fn, kind); c = stats.setdefault(k, [0, 0]); c[0] += 1; c[1] += m
mu.hook_add(UC_HOOK_CODE, hook)
def run(entry, data):
    stats.clear()
    mu.mem_write(BUF, data + b'\0' * 66)
    mu.reg_write(UC_ARM_REG_SP, STK - 16); mu.reg_write(UC_ARM_REG_LR, STOP)
    mu.reg_write(UC_ARM_REG_R0, BUF); mu.reg_write(UC_ARM_REG_R1, BUF + 0x100)
    mu.emu_start(syms[entry], STOP)
    return int.from_bytes(bytes(mu.mem_read(BUF + 0x100, 66)), 'big'), dict(stats)
mode, n = sys.argv[2], int(sys.argv[3]); rnd = random.Random(int(sys.argv[4]) if len(sys.argv) > 4 else 1)
mod, entry = (N, 'harness_scalar_inv') if mode == 'scalar' else (P, 'harness_fe_inv')
print(f'# {sys.argv[1]} {entry}: per input, count and sum of XScale extra latency class over multiplies, by function')
rows = []
for j in range(n):
    x = [1, 2, 3, mod - 1, mod - 2, 1 << 520][j] if j < 6 else rnd.randrange(1, mod)
    for rep in range(2 if j < 3 else 1):
        out, st = run(entry, x.to_bytes(66, 'big'))
        ok = (out * x) % mod == 1
        tot = sum(v[1] for v in st.values()); cnt = sum(v[0] for v in st.values())
        mi = {k: v for k, v in st.items() if 'modinv' in k[0] or k[0].startswith('harness')}
        rows.append((x, tot))
        print(f'x={x:#x}'[:26].ljust(26), f'rep{rep} ok={ok} muls={cnt} sum_m={tot} |', ' '.join(f'{k[0]}:{k[1]}={v[0]}/{v[1]}' for k, v in sorted(st.items())))
vals = [t for _, t in rows]
print(f'# distinct sum_m over {len(rows)} runs: {len(set(vals))}; min {min(vals)} max {max(vals)} spread {max(vals)-min(vals)}')
