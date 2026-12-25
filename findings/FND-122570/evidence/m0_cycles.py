#!/usr/bin/env python3
"""m0_cycles.py <program.elf> <trace> [ncalls]
Reads the one-instruction-per-line execution log that qemu-system-arm wrote for m0_add.c, cuts it at
mark()/mark_end(), and for every call of p521_scalar_add reports the executed instruction sequence and a
cycle count under the instruction timings of the Cortex-M0 Technical Reference Manual (r0p0, table 3-1):
  data processing, shifts, compares, moves, extends: 1     load or store of one register: 2
  PUSH / POP / LDM / STM of N registers: 1+N  (POP that loads pc: 4+N)
  conditional branch: 1 not taken, 3 taken   B: 3   BL: 4   BX / BLX: 3   write to pc by MOV/ADD: 3
  MULS: 1 (single-cycle multiplier option)
The borrow bits of (k + offset) - n are computed here from the generator and constant used by m0_add.c."""
import sys, re, os, subprocess, collections
elf, trace = sys.argv[1], sys.argv[2]
N = 0x1fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409
ins = {}
for l in subprocess.run(['arm-none-eabi-objdump', '-d', elf], capture_output=True, text=True).stdout.splitlines():
    m = re.match(r'^\s*([0-9a-f]+):\t([0-9a-f]{4})( [0-9a-f]{4})?\s*\t(\S+)\s*(.*)$', l)
    if m: ins[int(m.group(1), 16)] = (m.group(4), m.group(5).split(';')[0].strip(), 4 if m.group(3) else 2)
sym = {}
for l in subprocess.run(['arm-none-eabi-nm', elf], capture_output=True, text=True).stdout.splitlines():
    p = l.split()
    if len(p) == 3: sym[p[2]] = int(p[0], 16) & ~1
off = int.from_bytes(bytes(int(x, 16) for x in re.search(r'OFFSET\[66\] = \{([^}]*)\}', open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'm0_add.c')).read()).group(1).split(',')), 'big')
def nregs(ops): 
    r = re.search(r'\{([^}]*)\}', ops); return len([x for x in r.group(1).split(',') if x.strip()]) if r else 0
COND = {'beq','bne','bcs','bcc','bhs','blo','bmi','bpl','bvs','bvc','bhi','bls','bge','blt','bgt','ble'}
def cost(pc, nxt):
    mn, ops, size = ins[pc]; mn = mn.replace('.n', '').replace('.w', '')
    if mn in COND: return 3 if nxt != pc + size else 1
    if mn == 'b': return 3
    if mn == 'bl': return 4
    if mn in ('bx', 'blx'): return 3
    if mn == 'push': return 1 + nregs(ops)
    if mn == 'pop': return (4 if 'pc' in ops else 1) + nregs(ops)
    if mn in ('ldmia', 'stmia', 'ldm', 'stm'): return 1 + nregs(ops)
    if mn.startswith('ldr') or mn.startswith('str'): return 2
    if mn in ('mov', 'add', 'adds', 'movs') and ops.split(',')[0].strip() == 'pc': return 3
    return 1
rx = re.compile(r'\[[0-9a-f]+/([0-9a-f]+)/')
calls = []; cur = None
for line in open(trace):
    m = rx.search(line)
    if not m: continue
    pc = int(m.group(1), 16) & ~1
    if pc == sym['mark']: cur = [pc]
    elif pc == sym['mark_end']:
        if cur is not None: calls.append(cur); cur = None
    elif cur is not None: cur.append(pc)
# drop the instructions of mark() itself: keep from the first instruction after it returns
res = []
for c in calls:
    i = 0
    while ins[c[i]][0] not in ('bx',) : i += 1
    body = c[i + 1:]
    cyc = sum(cost(body[j], body[j + 1] if j + 1 < len(body) else sym['mark_end']) for j in range(len(body)))
    res.append((tuple(body), cyc, len(body)))
lcg = 0x243f6a8885a308d3; ks = []
for _ in range(len(res)):
    b = bytearray()
    for _ in range(66):
        lcg = (lcg * 6364136223846793005 + 1442695040888963407) & (2**64 - 1); b.append(lcg >> 56)
    b[0] &= 1; k = int.from_bytes(b, 'big'); assert k < N; ks.append(k)
def bits(t):
    out = []; bi = 0
    for j in range(18):
        a = (t >> (32 * j)) & 0xffffffff; b = (N >> (32 * j)) & 0xffffffff
        bi = 1 if a < b + bi else 0; out.append(bi)
    return (out[0], out[2], out[4], out[6], out[17])
bv = [bits(k + off) for k in ks]
print('%s: %d calls of p521_scalar_add' % (elf, len(res)))
print('  distinct instruction sequences: %d; instructions per call: %d..%d' % (len(set(r[0] for r in res)), min(r[2] for r in res), max(r[2] for r in res)))
cyc = [r[1] for r in res]
print('  cycles per call (model): min %d, max %d, distinct values %d: %s' % (min(cyc), max(cyc), len(set(cyc)), dict(sorted(collections.Counter(cyc).items()))))
by = collections.defaultdict(set)
for b, c in zip(bv, cyc): by[b].add(c)
print('  five borrow bits (low half of words 0-3, final) -> cycles: one value per bit pattern: %s; patterns seen: %d' % (all(len(v) == 1 for v in by.values()), len(by)))
for j, name in enumerate(('borrow of word 0 low half', 'borrow of word 1 low half', 'borrow of word 2 low half', 'borrow of word 3 low half', 'final borrow (k + offset < n)')):
    a = [c for b, c in zip(bv, cyc) if b[j] == 1]; z = [c for b, c in zip(bv, cyc) if b[j] == 0]
    if a and z: print('    %-32s set in %3d calls: mean cycles %.2f when set, %.2f when clear' % (name, len(a), sum(a) / len(a), sum(z) / len(z)))
# exact linear fit cycles = c0 + sum w_j * bit_j
import itertools
pats = sorted(by)
if all(len(v) == 1 for v in by.values()) and len(pats) > 6:
    base = None
    for w in itertools.product(range(-6, 7), repeat=5):
        c0s = set(next(iter(by[p])) - sum(wi * bi for wi, bi in zip(w, p)) for p in pats)
        if len(c0s) == 1: base = (c0s.pop(), w); break
    print('  exact fit: cycles = %d %s' % (base[0], ' '.join('%+d*b%d' % (wi, j) for j, wi in enumerate(base[1]))) if base else '  no exact linear fit with small integer weights')
