#!/usr/bin/env python3
"""Minimal interpreter for the pre-v10 CRIS libgcc helpers (libgcc/config/cris/umulsidi3.S, mulsi3.S,
preprocessed for a given __CRIS_arch_version). Executes the exact instruction text, with CRIS delay slots
(branch/ret: the next instruction always runs), and counts executed instructions and taken paths.
Only the opcodes these two routines use are implemented; anything else raises.
Self-check: results are compared with exact u*v for every input (see selftest)."""
import re, sys, random
M = 0xffffffff

def load(path, entry):
    lines = []
    labels = {}
    started = False
    for raw in open(path):
        s = raw.split(';')[0].strip()
        if not s: continue
        if s.endswith(':'):
            lab = s[:-1]
            if lab == entry: started = True
            if started: labels[lab] = len(lines)
            continue
        if not started or s.startswith('.'): continue
        op, _, args = s.partition(' ')
        lines.append((op, [a.strip() for a in args.split(',')] if args else [], raw.rstrip()))
    return lines, labels

class CPU:
    def __init__(s): s.r = [0]*16; s.N = s.Z = s.C = 0
    def nz(s, v): s.N = (v >> 31) & 1; s.Z = int(v == 0)

def reg(a): return int(a.lstrip('$r'))

def run(prog, r10, r11, cpu_trace=None):
    lines, labels = prog
    c = CPU(); c.r[10] = r10 & M; c.r[11] = r11 & M
    pc = 0; n = 0; pending = None; path = []
    while True:
        op, a, raw = lines[pc]; n += 1
        nxt = pc + 1
        if op == 'move.d': v = c.r[reg(a[0])]; c.r[reg(a[1])] = v; c.nz(v)
        elif op == 'movu.w': v = c.r[reg(a[0])] & 0xffff; c.r[reg(a[1])] = v; c.nz(v)
        elif op == 'bound.d': d = reg(a[1]); v = min(c.r[reg(a[0])], c.r[d]); c.r[d] = v; c.nz(v)
        elif op == 'cmpu.w':
            imm = int(a[0]) & 0xffff; d = c.r[reg(a[1])]; v = (d - imm) & M; c.nz(v); c.C = int(d < imm)
        elif op == 'lslq': d = reg(a[1]); v = (c.r[d] << int(a[0])) & M; c.r[d] = v; c.nz(v); c.C = 0
        elif op == 'lsrq': d = reg(a[1]); v = c.r[d] >> int(a[0]); c.r[d] = v; c.nz(v); c.C = 0
        elif op == 'clear.w': d = reg(a[0]); c.r[d] &= 0xffff0000          # CLEAR: flags unaffected
        elif op == 'clear.d': d = reg(a[0]); c.r[d] = 0
        elif op == 'test.d': c.nz(c.r[reg(a[0])]); c.C = 0
        elif op == 'mstep':
            d = reg(a[1]); v = ((c.r[d] << 1) + (c.r[reg(a[0])] if c.N else 0)) & M; c.r[d] = v; c.nz(v)
        elif op == 'add.d':
            d = reg(a[1]); t = c.r[d] + c.r[reg(a[0])]; c.C = t >> 32; v = t & M; c.r[d] = v; c.nz(v)
        elif op == 'add.w':  # add.w Rs,Rd: word-size add, upper half of Rd unchanged
            d = reg(a[1]); t = (c.r[d] & 0xffff) + (c.r[reg(a[0])] & 0xffff); c.C = t >> 16
            c.r[d] = (c.r[d] & 0xffff0000) | (t & 0xffff); c.nz(c.r[d] & 0xffff)
        elif op == 'addu.w':
            d = reg(a[1]); t = c.r[d] + (c.r[reg(a[0])] & 0xffff); c.C = t >> 32; v = t & M; c.r[d] = v; c.nz(v)
        elif op == 'scs': c.r[reg(a[0])] = c.C
        elif op == 'swapw': d = reg(a[0]); v = ((c.r[d] << 16) | (c.r[d] >> 16)) & M; c.r[d] = v; c.nz(v)
        elif op == 'xor': d = reg(a[1]); v = c.r[d] ^ c.r[reg(a[0])]; c.r[d] = v; c.nz(v)
        elif op in ('beq', 'bls', 'ba', 'ret'):
            if op == 'ret': tgt = 'RET'
            else:
                take = {'beq': c.Z, 'bls': c.C or c.Z, 'ba': 1}[op]
                tgt = labels[a[0]] if take else None
                path.append(('T' if take else 'F') + op + ':' + a[0])
            if pending is not None: raise RuntimeError('branch in delay slot')
            pending = tgt if tgt is not None else 'NONE'
            pc = nxt; continue
        elif op == 'nop': pass
        else: raise RuntimeError('unimplemented ' + raw)
        if pending is not None:
            t = pending; pending = None
            if t == 'RET': return c, n, tuple(path)
            if t != 'NONE': nxt = t
        pc = nxt

def umulsidi3(prog, u, v):
    c, n, p = run(prog, u, v); return (c.r[11] << 32) | c.r[10], n, p
def mul(prog, u, v):
    c, n, p = run(prog, u, v); return c.r[10], n, p

def selftest(ver):
    pu = load(f'umulsidi3_v{ver}.s', '__umulsidi3'); pm = load(f'mulsi3_v{ver}.s', '___Mul')
    rnd = random.Random(1); bad = 0; cases = 0
    special = [0, 1, 2, 0xffff, 0x10000, 0x10001, 0x8000, 0x80000000, M, 0x7fffffff, 0xffff0000, 0x12340000]
    vals = special + [rnd.getrandbits(rnd.choice([8, 16, 17, 24, 30, 32])) for _ in range(300)]
    for u in vals:
        for v in vals[:120]:
            cases += 1
            r, _, _ = umulsidi3(pu, u, v); bad += r != u * v
            r, _, _ = mul(pm, u, v); bad += r != (u * v) & M
    return cases, bad

if __name__ == '__main__':
    for ver in (0, 8):
        cases, bad = selftest(ver)
        print(f'selftest v{ver}: {cases} operand pairs, wrong results umulsidi3+Mul = {bad}')
