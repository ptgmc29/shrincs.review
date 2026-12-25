#!/usr/bin/env python3
"""Minimal ARMv4T Thumb-1 interpreter for the clang-emitted harness functions mi2/mi3/mi4/mi8
(p521_fe_mul_int with literal multipliers) and the out-of-line -O0 p521_fe_impl_mul_int_unchecked.
Cycle model: ARM7TDMI TRM Thumb timings with zero-wait memory (S=N=I=1); MUL = 1S + mI where m is
taken from the Rdm register (Thumb MUL Rd,Rs == ARM MULS Rd,Rs,Rd, early termination on ARM Rs = Thumb Rd),
using the same m rule as mGBA's ARM_WAIT_SMUL (src/arm/isa-thumb.c MUL -> include/.../isa-inlines.h).
All other instructions used here have operand-independent timing, so any cycle variation comes from MUL m.
Usage: thumbsim.py <file.s> <entry-symbol> <limb-model> <trials>"""
import re, sys, random
M32 = 0xffffffff
LIT = {}
prog_last_label = [None]
def parse(path):
    lines = []
    for p in path.split('+'): lines += open(p).read().split('\n')
    prog = []; labels = {}
    for ln in lines:
        s = ln.split('@')[0].rstrip()
        if not s.strip(): continue
        m = re.match(r'^([A-Za-z_.][\w.]*):', s)
        if m: labels[m.group(1)] = len(prog); prog_last_label[0] = m.group(1); continue
        s = s.strip()
        if s.startswith('.long') and prog_last_label[0]:
            LIT[prog_last_label[0]] = int(s.split()[1], 0) & M32; continue
        if s.startswith('.'): continue
        op, _, rest = s.partition('\t') if '\t' in s else s.partition(' ')
        prog.append((op.strip(), rest.strip()))
    return prog, labels
def m_cycles(v):
    v &= M32
    for k, mask in ((1, 0xFFFFFF00), (2, 0xFFFF0000), (3, 0xFF000000)):
        if (v & mask) == 0 or (v & mask) == mask: return k
    return 4
def run(prog, labels, entry, mem, r0):
    R = {f'r{i}': 0 for i in range(13)}; R.update(sp=0x10000, lr=0xDEAD0000, r0=r0)
    stack = {}
    def rd(a): return mem.get(a, stack.get(a, 0))
    def wr(a, v):
        if a in mem: mem[a] = v & M32
        else: stack[a] = v & M32
    def val(x): return int(x[1:], 0) if x.startswith('#') else R[x]
    def addr(e):
        e = e.strip('[]!').split(','); e = [t.strip() for t in e]
        a = R[e[0]]
        if len(e) > 1: a += val(e[1])
        return a & M32
    pc = labels[entry]; cyc = 0; mulm = 0; calls = []
    while True:
        op, a = prog[pc]; args = [t.strip() for t in re.split(r',(?![^\[]*\])(?![^{]*})', a)] if a else []
        pc += 1
        if op == 'push':
            regs = re.findall(r'r\d+|lr', args[0])
            for r in reversed(regs): R['sp'] -= 4; wr(R['sp'], R[r])
            cyc += len(regs) - 1 + 2
        elif op == 'pop':
            regs = re.findall(r'r\d+|pc', args[0])
            for r in regs:
                v = rd(R['sp']); R['sp'] += 4
                if r == 'pc':
                    if not calls: return cyc, mulm
                    pc = calls.pop()
                else: R[r] = v
            cyc += len(regs) + 2
        elif op in ('sub', 'subs') and args[0] == 'sp': R['sp'] -= val(args[-1]); cyc += 1
        elif op in ('add', 'adds') and args[0] == 'sp': R['sp'] += val(args[-1]); cyc += 1
        elif op == 'ldr' and not args[1].startswith('['): R[args[0]] = LIT[args[1]]; cyc += 3
        elif op == 'ldr': R[args[0]] = rd(addr(args[1])); cyc += 3
        elif op == 'stm':
            base = args[0].rstrip('!'); regs = re.findall(r'r\d+', args[1])
            for r in regs: wr(R[base], R[r]); R[base] = (R[base] + 4) & M32
            cyc += len(regs) + 1
        elif op == 'ands': R[args[0]] = (R[args[0]] & R[args[1]]); cyc += 1
        elif op == 'lsrs': R[args[0]] = (val(args[1]) >> val(args[2])) & M32; cyc += 1
        elif op == 'asrs':
            v = val(args[1]); v = v - (1 << 32) if v >> 31 else v; R[args[0]] = (v >> val(args[2])) & M32; cyc += 1
        elif op == 'subs' and args[0] != 'sp':
            x, y = (args[1], args[2]) if len(args) == 3 else (args[0], args[1])
            R[args[0]] = (val(x) - val(y)) & M32; cyc += 1
        elif op == 'str': wr(addr(args[1]), R[args[0]]); cyc += 2
        elif op in ('movs', 'mov'): R[args[0]] = val(args[1]) & M32; cyc += 1
        elif op in ('adds', 'add'):
            x, y = (args[1], args[2]) if len(args) == 3 else (args[0], args[1])
            R[args[0]] = (val(x) + val(y)) & M32; cyc += 1
        elif op == 'lsls': R[args[0]] = (val(args[1]) << val(args[2])) & M32; cyc += 1
        elif op == 'muls':
            d, n, mm = args
            rdm, rn = (d, n) if mm == d else (n, mm)
            k = m_cycles(R[rdm]); mulm += k; cyc += 1 + k
            R[d] = (R[n] * R[mm]) & M32
        elif op == 'cmp': R['_cmp'] = (R[args[0]] - val(args[1])); cyc += 1
        elif op == 'bgt':
            cyc += 1
            if R['_cmp'] > 0: pc = labels[args[0]]; cyc += 2
        elif op == 'b': pc = labels[args[0]]; cyc += 3
        elif op == 'bl': calls.append(pc); pc = labels[args[0]]; cyc += 4
        elif op == 'bx':
            cyc += 3
            if not calls: return cyc, mulm
            pc = calls.pop()
        else: raise SystemExit('unsupported: %s %s' % (op, a))
P = (1 << 521) - 1
def limbs_normalized(rng):
    x = rng.randrange(P); return [(x >> (25 * i)) & ((1 << 25) - 1) for i in range(20)] + [x >> 500]
def limbs_all_low(rng):   # every limb below 2^24 (bit 24 clear)
    return [rng.randrange(1 << 16, 1 << 24) for _ in range(20)] + [rng.randrange(1 << 16, 1 << 21)]
def limbs_all_high(rng):  # every limb in [2^24, 2^25)
    return [rng.randrange(1 << 24, 1 << 25) for _ in range(20)] + [rng.randrange(1 << 16, 1 << 21)]
def limbs58(rng):
    x = rng.randrange(P); return [(x >> (58 * i)) & ((1 << 58) - 1) for i in range(8)] + [x >> 464]
MODELS = dict(n58=limbs58, normalized=limbs_normalized, all_low=limbs_all_low, all_high=limbs_all_high)
if __name__ == '__main__':
    path, entry, model, trials = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
    prog, labels = parse(path); rng = random.Random(521)
    base = 0x20000; seen = {}
    for _ in range(trials):
        L = MODELS[model](rng)
        if model == 'n58':
            mem = {}
            for i in range(9): mem[base + 8 * i] = L[i] & M32; mem[base + 8 * i + 4] = L[i] >> 32
        else: mem = {base + 4 * i: L[i] for i in range(21)}
        mult = {'mi2': 2, 'mi3': 3, 'mi4': 4, 'mi8': 8}.get(entry)
        cyc, mulm = run(prog, labels, entry, mem, base)
        if model == 'n58':
            out = [mem[base + 8 * i] | (mem[base + 8 * i + 4] << 32) for i in range(9)]
            assert mult is None or out == [(l * mult) & ((1 << 64) - 1) for l in L], 'wrong result'
        else:
            out = [mem[base + 4 * i] for i in range(21)]
            assert mult is None or out == [(l * mult) & M32 for l in L], 'wrong result'
        seen[cyc] = seen.get(cyc, 0) + 1
    ks = sorted(seen)
    print(f'{path.split("+")[0].split("/")[-1]} {entry} {model}: trials={trials} cycles min={ks[0]} max={ks[-1]} distinct={len(ks)}')
