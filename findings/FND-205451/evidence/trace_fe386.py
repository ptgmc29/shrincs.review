#!/usr/bin/env python3
"""Lane 10: run the pinned libsecp521r1 21x25 field code (i386 build, -march=i486) under Unicorn and model the
Intel386 early-out multiplier at every MUL/IMUL r/m32 site. Derived from L9's trace_mul386.py (FND-199763 evidence).
Rule (Intel 80386 Programmer's Reference Manual 1986, ch.17 MUL/IMUL clock notes):
  clocks = max(ceil(log2 |m|), 3) + 6  (m != 0), 9 for m = 0; +3 for a memory operand.  m = explicit r/m operand.
alt = same rule with the other operand (EAX) as m, so the result does not hang on which operand is the multiplier.
'field' = MUL sites inside p521_fe_mul_inner / p521_fe_sqr_inner (innermost inlined function per addr2line -f -i, or the containing symbol).
Every result is checked against Python big-int arithmetic.
Usage: trace_fe386.py <elf> <fe_mul|fe_sqr|pubkey> <n> [seed] [x1,x2,... hex inputs to run instead of random ones]"""
import sys, random, subprocess, statistics as S
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE
from unicorn.x86_const import *
from capstone import Cs, CS_ARCH_X86, CS_MODE_32
from capstone.x86 import X86_OP_REG, X86_OP_IMM
P = (1 << 521) - 1
N = 0x01fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409
GX = 0x00c6858e06b70404e9cd9e3ecb662395b4429c648139053fb521f828af606b4d3dbaa14b5e77efe75928fe1dc127a2ffa8de3348b3c1856a429bf97e7e31c2e5bd66
GY = 0x011839296a789a3bc0045c8a5fb42c7d1bd998f54449579b446817afbd17273e662c97ee72995ef42640c550b9013fad0761353c7086a272c24088be94769fd16650
A = P - 3
def ec_add(p1, p2):
    if p1 is None: return p2
    if p2 is None: return p1
    (x1, y1), (x2, y2) = p1, p2
    if x1 == x2 and (y1 + y2) % P == 0: return None
    l = ((3 * x1 * x1 + A) * pow(2 * y1, -1, P)) % P if p1 == p2 else ((y2 - y1) * pow(x2 - x1, -1, P)) % P
    x3 = (l * l - x1 - x2) % P; return (x3, (l * (x1 - x3) - y1) % P)
def ec_mul(k):
    r, q = None, (GX, GY)
    while k:
        if k & 1: r = ec_add(r, q)
        q = ec_add(q, q); k >>= 1
    return r
md = Cs(CS_ARCH_X86, CS_MODE_32); md.detail = True
R = {'eax': UC_X86_REG_EAX, 'ebx': UC_X86_REG_EBX, 'ecx': UC_X86_REG_ECX, 'edx': UC_X86_REG_EDX,
     'esi': UC_X86_REG_ESI, 'edi': UC_X86_REG_EDI, 'ebp': UC_X86_REG_EBP, 'esp': UC_X86_REG_ESP}
def clocks(m, signed):
    if signed and m & 0x80000000: m = (1 << 32) - m
    if m == 0: return 9
    return max((m - 1).bit_length() if m > 1 else 0, 3) + 6
path = sys.argv[1]; elf = ELFFile(open(path, 'rb'))
syms = {s.name: s['st_value'] for s in elf.get_section_by_name('.symtab').iter_symbols() if s['st_info']['type'] == 'STT_FUNC'}
mu = Uc(UC_ARCH_X86, UC_MODE_32)
segs = [s for s in elf.iter_segments() if s['p_type'] == 'PT_LOAD']
lo = min(s['p_vaddr'] for s in segs) & ~0xfff; hi = max(s['p_vaddr'] + s['p_memsz'] for s in segs)
mu.mem_map(lo, ((hi - lo) + 0xfff) & ~0xfff)
for s in segs: mu.mem_write(s['p_vaddr'], s.data())
STK, BUF, STOP = 0x70000000, 0x60000000, 0x50000000
mu.mem_map(STK - 0x200000, 0x200000); mu.mem_map(BUF, 0x1000); mu.mem_map(STOP, 0x1000)
# find every 32-bit MUL/IMUL site, its source file, hook only those addresses
text = elf.get_section_by_name('.text'); base = text['sh_addr']; code = text.data()
sites = {}
for ins in md.disasm(code, base):
    if ins.mnemonic in ('mul', 'imul') and ins.operands and ins.operands[-1].size == 4 and len(ins.operands) < 3 and ins.operands[-1].type != X86_OP_IMM:
        sites[ins.address] = ins
FIELD = ('p521_fe_mul_inner', 'p521_fe_sqr_inner', 'p521_fe_impl_mul', 'p521_fe_impl_sqr')
fsyms = [(s['st_value'], s['st_value'] + s['st_size'], s.name) for s in elf.get_section_by_name('.symtab').iter_symbols()
         if s['st_info']['type'] == 'STT_FUNC' and s['st_size']]
def sym_of(a): return next((n for lo_, hi_, n in fsyms if lo_ <= a < hi_), '?')
grp = {}
for a in sites:   # field = innermost inlined function (addr2line -f -i) or containing symbol is the 21x25 multiply/square kernel
    inner = subprocess.run(['addr2line', '-f', '-i', '-e', path, hex(a)], capture_output=True, text=True).stdout.split('\n')[0]
    grp[a] = 'field' if (inner in FIELD or sym_of(a) in FIELD) else 'other'
def rd(uc, reg): return uc.reg_read(R[reg])
def ea(uc, mem, ins):
    a = mem.disp
    if mem.base: a += rd(uc, ins.reg_name(mem.base))
    if mem.index: a += rd(uc, ins.reg_name(mem.index)) * mem.scale
    return a & 0xffffffff
st = {}
def hook(uc, addr, size, _):
    ins = sites[addr]; src = ins.operands[-1]; signed = ins.mnemonic == 'imul'
    if src.type == X86_OP_REG: m = rd(uc, ins.reg_name(src.reg)); extra = 0
    else: m = int.from_bytes(uc.mem_read(ea(uc, src.mem, ins), 4), 'little'); extra = 3
    other = rd(uc, 'eax') if len(ins.operands) == 1 else rd(uc, ins.reg_name(ins.operands[0].reg))
    c = st.setdefault(grp[addr], [0, 0, 0]); c[0] += 1; c[1] += clocks(m, signed) + extra; c[2] += clocks(other, signed) + extra
for a in sites: mu.hook_add(UC_HOOK_CODE, hook, begin=a, end=a)
def run(entry, data):
    st.clear(); mu.mem_write(BUF, data + b'\0' * (0x100 - len(data))); mu.mem_write(BUF + 0x100, b'\0' * 200)
    sp = STK - 64
    mu.mem_write(sp, STOP.to_bytes(4, 'little') + BUF.to_bytes(4, 'little') + (BUF + 0x100).to_bytes(4, 'little'))
    mu.reg_write(UC_X86_REG_ESP, sp); mu.emu_start(syms[entry], STOP, timeout=300*1000000)
    return bytes(mu.mem_read(BUF + 0x100, 200)), {k: list(v) for k, v in st.items()}
mode, n = sys.argv[2], int(sys.argv[3]); rnd = random.Random(int(sys.argv[4]) if len(sys.argv) > 4 else 1)
BV = int.from_bytes(bytes([0x01,0x23,0x45,0x67,0x89,0xab,0xcd,0xef,0x10,0x32,0x54,0x76,0x98,0xba,0xdc,0xfe,0x0f,0x1e,0x2d,0x3c,0x4b,0x5a,0x69,0x78,0x87,0x96,0xa5,0xb4,0xc3,0xd2,0xe1,0xf0,0x11,0x22,0x33,0x44,0x55,0x66,0x77,0x88,0x99,0xaa,0xbb,0xcc,0xdd,0xee,0xff,0x00,0x13,0x57,0x9b,0xdf,0x24,0x68,0xac,0xe0,0x02,0x46,0x8a,0xce,0x13,0x57,0x9b,0xdf,0x24,0x68]), 'big') % P
entry = {'fe_mul': 'harness_fe_mul', 'fe_sqr': 'harness_fe_sqr', 'pubkey': 'harness_pubkey'}[mode]
nf = sum(1 for g in grp.values() if g == 'field')
print(f'# {path} {entry}: {len(sites)} MUL/IMUL r/m32 sites, {nf} in fe_mul_inner/fe_sqr_inner. Columns: field = fe_mul_inner/fe_sqr_inner multiplies, count/clocks/alt; other = remaining sites')
rows = []; bad = 0
fixed = [int(v, 16) for v in sys.argv[5].split(',')] if len(sys.argv) > 5 else None
for j in range(len(fixed) if fixed else n):
    mod = N if mode == 'pubkey' else P
    x = fixed[j] if fixed else rnd.randrange(1, mod)
    for rep in range(2 if j < 2 else 1):
        out, s = run(entry, x.to_bytes(66, 'big'))
        if mode == 'fe_mul': ok = int.from_bytes(out[:66], 'big') == x * BV % P
        elif mode == 'fe_sqr': ok = int.from_bytes(out[:66], 'big') == x * x % P
        else:
            X, Y = ec_mul(x); ok = out[0] == 1 and int.from_bytes(out[1:67], 'big') == X and int.from_bytes(out[67:133], 'big') == Y
        bad += not ok
        f = s.get('field', [0, 0, 0]); o = s.get('other', [0, 0, 0])
        rows.append((f[1], f[2], f[0], o[1], o[0]))
        print((f'x={x:#x}'[:24] if not fixed else f'x=...{x & ((1<<100)-1):#x}').ljust(24), f'rep{rep} ok={ok} field={f[0]}/{f[1]}/{f[2]} other={o[0]}/{o[1]}')
for i, name in ((0, 'field clocks (m=r/m)'), (1, 'field clocks (m=other)'), (3, 'other-site clocks')):
    v = [r[i] for r in rows]
    print(f'# {name}: {len(rows)} runs, distinct {len(set(v))}, min {min(v)} max {max(v)} spread {max(v)-min(v)} sd {S.pstdev(v):.1f}')
print(f'# field multiply count per run: {sorted(set(r[2] for r in rows))}; wrong results: {bad}')
