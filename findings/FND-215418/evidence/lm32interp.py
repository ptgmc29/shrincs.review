#!/usr/bin/env python3
"""L10-lm32-nomul-fe-mul: tiny LatticeMico32 interpreter for the libgcc helpers exactly as GCC 13.3 cc1 (lm32-elf, default
multilib: no multiplier, no barrel shifter) assembles them: __muldi3 (libgcc2.c -DL_muldi3 -O2) and __mulsi3 (config/lm32/_mulsi3.c -O2).
__lshrsi3/__ashlsi3 (config/lm32/_lshrsi3.S/_ashlsi3.S, unrolled jump table) are value-independent: counted as 7 + n + 1 insns (non-PIC path).
Usage: lm32interp.py muldi3.s mulsi3.s N seed  -> per line: u v product insns_muldi3_total
Checks every 64-bit product against Python."""
import re, sys, random
M = 0xffffffff
def parse(path, name):
    lines = open(path).read().split('\n'); out = []; on = False
    for l in lines:
        s = l.strip()
        if s == name + ':': on = True; continue
        if not on: continue
        if s.startswith('.size'): break
        if not s or s.startswith('.') and not s.endswith(':') : continue
        out.append(s)
    prog, labels = [], {}
    for s in out:
        if s.endswith(':'): labels[s[:-1]] = len(prog)
        else: prog.append(s)
    return prog, labels
FUN = {}
def reg(r):
    sp = {'sp': 28, 'ra': 29, 'fp': 27, 'gp': 26}
    return sp[r] if r in sp else int(r[1:])
class CPU:
    def __init__(s): s.r = [0]*32; s.mem = {}; s.r[28] = 0x100000; s.n = 0
    def g(s, x): i = reg(x); return 0 if i == 0 else s.r[i]
    def p(s, x, v):
        i = reg(x)
        if i != 0: s.r[i] = v & M
    def imm(s, t):
        m = re.match(r'hi\((-?\d+)\)', t)
        if m: return (int(m.group(1)) >> 16) & 0xffff
        return int(t, 0)
    def call(s, name):
        if name in ('__lshrsi3', '__ashlsi3'):
            n = s.r[2] & 31; s.n += 7 + n + 1
            s.r[1] = (s.r[1] >> n) if name == '__lshrsi3' else (s.r[1] << n) & M
            return
        prog, lab = FUN[name]; pc = 0
        while True:
            ins = prog[pc]; s.n += 1; op, _, rest = ins.partition(' ')
            a = [x.strip() for x in rest.split(',')] if rest.strip() else []
            pc += 1
            if op == 'addi': s.p(a[0], s.g(a[1]) + s.imm(a[2]))
            elif op == 'andi': s.p(a[0], s.g(a[1]) & (s.imm(a[2]) & 0xffff))
            elif op == 'ori': s.p(a[0], s.g(a[1]) | (s.imm(a[2]) & 0xffff))
            elif op == 'orhi': s.p(a[0], s.g(a[1]) | (s.imm(a[2]) << 16))
            elif op == 'srui': s.p(a[0], s.g(a[1]) >> s.imm(a[2]))
            elif op == 'or': s.p(a[0], s.g(a[1]) | s.g(a[2]))
            elif op == 'and': s.p(a[0], s.g(a[1]) & s.g(a[2]))
            elif op == 'add': s.p(a[0], s.g(a[1]) + s.g(a[2]))
            elif op == 'sub': s.p(a[0], s.g(a[1]) - s.g(a[2]))
            elif op == 'cmpgu': s.p(a[0], 1 if s.g(a[1]) > s.g(a[2]) else 0)
            elif op == 'sw':
                m = re.match(r'\((\w+)\+(-?\d+)\)', a[0]); s.mem[(s.g(m.group(1)) + int(m.group(2))) & M] = s.g(a[1])
            elif op == 'lw':
                m = re.match(r'\((\w+)\+(-?\d+)\)', a[1]); s.p(a[0], s.mem.get((s.g(m.group(1)) + int(m.group(2))) & M, 0))
            elif op == 'calli':
                ra = s.r[29]; s.call(a[0]); s.r[29] = ra
            elif op in ('be', 'bne', 'bgeu', 'bgu', 'bg', 'bge'):
                x, y = s.g(a[0]), s.g(a[1])
                t = {'be': x == y, 'bne': x != y, 'bgeu': x >= y, 'bgu': x > y}[op]
                if t: pc = lab[a[2]]
            elif op == 'b' and a == ['ra']: return
            elif op == 'bi': pc = lab[a[0]]
            else: raise SystemExit('unhandled: ' + ins)
def main():
    FUN['__muldi3'] = parse(sys.argv[1], '__muldi3'); FUN['__mulsi3'] = parse(sys.argv[2], '__mulsi3')
    N = int(sys.argv[3]); random.seed(int(sys.argv[4])); bad = 0
    for k in range(N):
        kind = k % 4
        if kind == 0: u, v = random.getrandbits(25), random.getrandbits(25)          # 21x25 limbs (magnitude 1)
        elif kind == 1: u, v = random.getrandbits(32), random.getrandbits(32)
        elif kind == 2: u, v = random.getrandbits(random.randint(0, 32)), random.getrandbits(random.randint(0, 32))
        else: u, v = random.getrandbits(64), random.getrandbits(64)
        c = CPU(); c.r[1], c.r[2], c.r[3], c.r[4] = u >> 32, u & M, v >> 32, v & M   # big-endian DImode pairs
        c.call('__muldi3'); got = (c.r[1] << 32) | c.r[2]
        if got != (u * v) & 0xffffffffffffffff: bad += 1
        print('%x %x %d' % (u, v, c.n))
    print('# interpreter products wrong: %d of %d' % (bad, N), file=sys.stderr)
main()
