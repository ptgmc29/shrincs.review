#!/usr/bin/env python3
"""Instruction-level interpreter for GCC 13.3 libgcc ARC helpers __muldi3 -> __umulsidi3 / __mulsi3 as
assembled for -mcpu=em4 (no MPY/MUL64, no barrel shifter, no NORM) from libgcc/config/arc/lib1funcs.S,
read from arc-linux-gnu-objdump -d output. Only the opcodes these helpers use. ARC .d delay-slot
instructions execute whether or not the branch is taken. Checks each product, counts executed instructions.
usage: arcinterp.py muldi3.dis umulsidi3.dis mulsi3.dis NPAIRS [SEED]  -> lines 'a b total umulsidi3 mulsi3#1 mulsi3#2'"""
import re, sys, random
M = 0xffffffff
FN = {}
def load(name, fn):
    ins = []
    for l in open(fn):
        m = re.match(r'\s+([0-9a-f]+):\t(\S+)\s*([^;]*)(?:;\s*([0-9a-f]+))?', l)
        if m:
            ops = [o.strip() for o in m.group(3).strip().split(',')] if m.group(3).strip() else []
            ins.append((int(m.group(1), 16), m.group(2), ops, int(m.group(4), 16) if m.group(4) else None))
    FN[name] = (ins, {a: i for i, (a, *_ ) in enumerate(ins)})
class CPU:
    def __init__(s): s.r = {}; s.C = s.Z = s.N = 0; s.count = 0; s.sub = []
    def g(s, o): return s.r.get(o, 0) if o.startswith('r') else int(o, 0) & M
    def cond(s, op):
        c = next((p for p in op.split('.')[1:] if p in ('c', 'cs', 'nc', 'n', 'mi', 'eq', 'ne')), None)
        return {None: 1, 'c': s.C, 'cs': s.C, 'nc': 1 - s.C, 'n': s.N, 'mi': s.N, 'eq': s.Z, 'ne': 1 - s.Z}[c]
    def alu(s, op, ops):
        s.count += 1; base = op.split('.')[0]; fl = '.f' in op.split('.')[1:] or op.endswith('.f') or '.f.' in op
        fl = 'f' in op.split('.')[1:]
        if base in ('mov_s', 'mov'): s.r[ops[0]] = s.g(ops[1])
        elif base in ('add', 'add_s', 'add1', 'add2', 'add3', 'adc'):
            if s.cond(op):
                sh = {'add1': 1, 'add2': 2, 'add3': 3}.get(base, 0)
                v = s.g(ops[1]) + ((s.g(ops[2]) << sh) & M) + (s.C if base == 'adc' else 0)
                s.r[ops[0]] = v & M
                if fl: s.C = v >> 32 & 1; s.Z = int(v & M == 0); s.N = v >> 31 & 1
        elif base in ('lsr', 'lsr_s'):
            src = s.g(ops[-1]); v = src >> 1; s.r[ops[0]] = v
            if fl: s.C = src & 1; s.Z = int(v == 0); s.N = 0
        elif base in ('asl', 'asl_s'):
            src = s.g(ops[1]); v = (src << 1) & M; s.r[ops[0]] = v
            if fl: s.C = src >> 31 & 1; s.Z = int(v == 0); s.N = v >> 31
        elif base == 'rlc':
            src = s.g(ops[1]); s.r[ops[0]] = ((src << 1) | s.C) & M
        elif base in ('push_s', 'pop_s', 'nop_s'): pass
        else: raise SystemExit('unhandled ' + op)
    def call(s, name):
        ins, idx = FN[name]; pc = 0; n0 = s.count
        while True:
            a, op, ops, tgt = ins[pc]; base = op.split('.')[0]; d = 'd' in op.split('.')[1:]
            if base in ('j_s', 'j'):
                s.count += 1
                if d: s.alu(*ins[pc + 1][1:3])
                return s.count - n0
            if base == 'bl':
                s.count += 1; s.alu(*ins[pc + 1][1:3])
                sub = '__umulsidi3' if a == 0x0a else '__mulsi3'
                s.sub.append(s.call(sub)); pc += 2; continue
            if base in ('bbit0', 'bbit1', 'breq', 'brne', 'bne', 'beq', 'breq_s', 'brne_s', 'bne_s', 'beq_s'):
                s.count += 1
                if base in ('bbit0', 'bbit1'): t = (s.g(ops[0]) >> int(ops[1], 0) & 1) == (base == 'bbit1')
                elif base.startswith('br'): t = (s.g(ops[0]) == s.g(ops[1])) == base.startswith('breq')
                else: t = bool(s.Z) == base.startswith('beq')
                if d: s.alu(*ins[pc + 1][1:3]); pc += 1
                pc = idx[tgt] if t else pc + 1; continue
            s.alu(op, ops); pc += 1
def main():
    load('__muldi3', sys.argv[1]); load('__umulsidi3', sys.argv[2]); load('__mulsi3', sys.argv[3])
    n = int(sys.argv[4]); rnd = random.Random(int(sys.argv[5]) if len(sys.argv) > 5 else 1)
    pairs = [(0, 0), (1, 1), (M, M), (2**64 - 1, 2**64 - 1), (1 << 63, 3), (5, 1 << 40)]
    while len(pairs) < n:
        pairs.append((rnd.getrandbits(rnd.choice((1, 8, 16, 25, 26, 30, 32, 50, 64))) * rnd.choice((1, -1)) % 2**64,
                      rnd.getrandbits(rnd.choice((1, 8, 25, 32, 64))) * rnd.choice((1, -1)) % 2**64))
    bad = 0
    for a, b in pairs:
        c = CPU(); c.r.update(r0=a & M, r1=a >> 32, r2=b & M, r3=b >> 32)
        tot = c.call('__muldi3'); got = c.r['r1'] << 32 | c.r['r0']
        bad += got != (a * b) % 2**64
        print('%016x %016x %d %d %d %d' % (a, b, tot, *c.sub))
    print('# pairs=%d wrong_products=%d' % (len(pairs), bad), file=sys.stderr)
main()
