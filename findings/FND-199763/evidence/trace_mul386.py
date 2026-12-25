#!/usr/bin/env python3
"""Run the pinned libsecp521r1 code (i386 build, -march=i486) under Unicorn and model the Intel386 early-out multiplier.
For every MUL/IMUL with a 32-bit operand, the multiplier m is read just before the instruction executes and the
clock count is taken from the Intel 80386 Programmer's Reference Manual (1986), ch. 17 MUL/IMUL notes:
  clocks = max(ceil(log2(|m|)), 3) + 6 if m != 0, else 9   (register form; +3 for a memory operand)
m is the explicit r/m operand (one-operand MUL/IMUL, two-operand IMUL r32,r/m32); immediates are public.
Column alt_sum uses the other operand (EAX / the destination register) as m instead, so the result does not hang on
which operand the hardware treats as the multiplier.
Usage: trace_mul386.py <elf> <scalar|fe|smul> <n inputs> [seed]   (smul: p521_scalar_mul(secret x, fixed public B))"""
import sys, random, bisect
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE
from unicorn.x86_const import *
from capstone import Cs, CS_ARCH_X86, CS_MODE_32
from capstone.x86 import X86_OP_REG, X86_OP_MEM, X86_OP_IMM
N = (1 << 521) - 0x5ae79787c40d069948033feb708f65a2fc44a36477663b851449048e16ec79bf7
P = (1 << 521) - 1
md = Cs(CS_ARCH_X86, CS_MODE_32); md.detail = True
R = {'eax': UC_X86_REG_EAX, 'ebx': UC_X86_REG_EBX, 'ecx': UC_X86_REG_ECX, 'edx': UC_X86_REG_EDX,
     'esi': UC_X86_REG_ESI, 'edi': UC_X86_REG_EDI, 'ebp': UC_X86_REG_EBP, 'esp': UC_X86_REG_ESP}
def clocks(m, signed):
    if signed and m & 0x80000000: m = (1 << 32) - m
    if m == 0: return 9
    return max((m - 1).bit_length() if m > 1 else 0, 3) + 6     # ceil(log2 m)
elf = ELFFile(open(sys.argv[1], 'rb'))
syms = {}; funcs = []
for s in elf.get_section_by_name('.symtab').iter_symbols():
    if s['st_info']['type'] == 'STT_FUNC' and s['st_size']:
        syms[s.name] = s['st_value']; funcs.append((s['st_value'], s['st_value'] + s['st_size'], s.name))
funcs.sort()
mu = Uc(UC_ARCH_X86, UC_MODE_32)
segs = [s for s in elf.iter_segments() if s['p_type'] == 'PT_LOAD']
lo = min(s['p_vaddr'] for s in segs) & ~0xfff; hi = max(s['p_vaddr'] + s['p_memsz'] for s in segs)
mu.mem_map(lo, ((hi - lo) + 0xfff) & ~0xfff)
for s in segs: mu.mem_write(s['p_vaddr'], s.data())
STK, BUF, STOP = 0x70000000, 0x60000000, 0x50000000
mu.mem_map(STK - 0x200000, 0x200000); mu.mem_map(BUF, 0x1000); mu.mem_map(STOP, 0x1000)
def fn_of(a):
    i = bisect.bisect_right(funcs, (a, 1 << 40, '')) - 1
    return funcs[i][2] if i >= 0 and funcs[i][0] <= a < funcs[i][1] else '?'
def rd(uc, reg): return uc.reg_read(R[reg])
def ea(uc, mem, insn):
    a = mem.disp
    if mem.base: a += rd(uc, insn.reg_name(mem.base))
    if mem.index: a += rd(uc, insn.reg_name(mem.index)) * mem.scale
    return a & 0xffffffff
cache = {}; stats = {}
def hook(uc, addr, size, _):
    w = cache.get(addr)
    if w is None:
        w = 0
        if size >= 2:
            ins = next(md.disasm(bytes(uc.mem_read(addr, size)), addr), None)
            if ins and ins.mnemonic in ('mul', 'imul') and ins.operands and ins.operands[-1].size == 4:
                w = (ins, fn_of(addr))
        cache[addr] = w
    if w:
        ins, fn = w; ops = ins.operands; signed = ins.mnemonic == 'imul'
        if len(ops) == 3 or ops[-1].type == X86_OP_IMM:
            return                                           # immediate multiplier: public
        src = ops[-1]
        if src.type == X86_OP_REG: m = rd(uc, ins.reg_name(src.reg)); extra = 0
        else: m = int.from_bytes(uc.mem_read(ea(uc, src.mem, ins), 4), 'little'); extra = 3
        other = rd(uc, 'eax') if len(ops) == 1 else rd(uc, ins.reg_name(ops[0].reg))
        k = (fn, ins.mnemonic); c = stats.setdefault(k, [0, 0, 0]); c[0] += 1
        c[1] += clocks(m, signed) + extra; c[2] += clocks(other, signed) + extra
mu.hook_add(UC_HOOK_CODE, hook)
def run(entry, data):
    stats.clear()
    mu.mem_write(BUF, data + b'\0' * 66)
    sp = STK - 64
    mu.mem_write(sp, STOP.to_bytes(4, 'little') + BUF.to_bytes(4, 'little') + (BUF + 0x100).to_bytes(4, 'little'))
    mu.reg_write(UC_X86_REG_ESP, sp)
    mu.emu_start(syms[entry], STOP)
    return int.from_bytes(bytes(mu.mem_read(BUF + 0x100, 66)), 'big'), dict(stats)
mode, n = sys.argv[2], int(sys.argv[3]); rnd = random.Random(int(sys.argv[4]) if len(sys.argv) > 4 else 1)
mod, entry = {'scalar': (N, 'harness_scalar_inv'), 'fe': (P, 'harness_fe_inv'), 'smul': (N, 'harness_scalar_mul')}[mode]
BV = int.from_bytes(bytes([0x01,0x23,0x45,0x67,0x89,0xab,0xcd,0xef,0x10,0x32,0x54,0x76,0x98,0xba,0xdc,0xfe,0x0f,0x1e,0x2d,0x3c,0x4b,0x5a,0x69,0x78,0x87,0x96,0xa5,0xb4,0xc3,0xd2,0xe1,0xf0,0x11,0x22,0x33,0x44,0x55,0x66,0x77,0x88,0x99,0xaa,0xbb,0xcc,0xdd,0xee,0xff,0x00,0x13,0x57,0x9b,0xdf,0x24,0x68,0xac,0xe0,0x02,0x46,0x8a,0xce,0x13,0x57,0x9b,0xdf,0x24,0x68]), 'big') % N
print(f'# {sys.argv[1]} {entry}: per input, multiplies and modelled Intel386 multiply clocks (sum: m = r/m operand; alt: m = other operand), by function')
rows = []
for j in range(n):
    x = [1, 2, 3, mod - 1, mod - 2, 1 << 520][j] if j < 6 else rnd.randrange(1, mod)
    for rep in range(2 if j < 3 else 1):
        out, st = run(entry, x.to_bytes(66, 'big'))
        ok = (out == (x * BV) % N) if mode == 'smul' else ((out * x) % mod == 1)
        cnt = sum(v[0] for v in st.values()); tot = sum(v[1] for v in st.values()); alt = sum(v[2] for v in st.values())
        mi = sum(v[1] for k, v in st.items() if ('modinv32' in k[0] if mode != 'smul' else 'scalar_mul' in k[0] or 'mul_acc' in k[0]))
        rows.append((tot, alt, mi, cnt))
        if j < 12 or j % 25 == 0 or True:
            print(f'x={x:#x}'[:26].ljust(26), f'rep{rep} ok={ok} muls={cnt} sum={tot} alt={alt} modinv32_sum={mi} |',
                  ' '.join(f'{k[0]}:{k[1]}={v[0]}/{v[1]}' for k, v in sorted(st.items())))
        if not ok: print('# WRONG RESULT', hex(x))
import statistics as S
for i, name in ((0, 'sum'), (1, 'alt'), (2, 'modinv32_sum' if mode != 'smul' else 'scalar_mul_sum')):
    v = [r[i] for r in rows]
    print(f'# {name}: {len(rows)} runs, distinct {len(set(v))}, min {min(v)} max {max(v)} spread {max(v)-min(v)} sd {S.pstdev(v):.1f}')
print(f'# multiply count per run: {sorted(set(r[3] for r in rows))}')
