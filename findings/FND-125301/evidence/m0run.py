#!/usr/bin/env python3
# m0run.py <binary> <function-numbers> <seeds> [nm] [objdump]
# Runs the path harness as ARMv6-M code under qemu-arm with one instruction per translation block, so that the
# exec log lists every executed instruction. For each (function, seed) it reports, for the instructions between
# trace_begin() and trace_end():
#   insns    number of executed instructions
#   cycles   Cortex-M0 cycles computed from the instruction timings of the Cortex-M0 Technical Reference Manual
#            (DDI 0432C, table 3-1), single-cycle multiplier
#   calls    number of calls of __aeabi_lmul
#   carries  how often the four instructions after the "bls" in __aeabi_lmul ran (the helper's carry path)
#   path     md5 of the whole instruction-address sequence
#   masked   md5 of the sequence with every address inside __aeabi_lmul removed
import sys, subprocess, hashlib, os, re, tempfile
from concurrent.futures import ThreadPoolExecutor
binary = sys.argv[1]
fns = [int(x) for x in sys.argv[2].split(',')]
seeds = [int(x, 0) for x in sys.argv[3].split(',')]
nm = sys.argv[4] if len(sys.argv) > 4 else 'arm-none-eabi-nm'
objdump = sys.argv[5] if len(sys.argv) > 5 else 'arm-none-eabi-objdump'
sym = {}
for l in subprocess.run([nm, '-n', binary], capture_output=True, text=True).stdout.splitlines():
    p = l.split()
    if len(p) == 3: sym[p[2]] = int(p[0], 16) & ~1
names = [l.split()[1] for l in subprocess.run(['qemu-arm', binary, 'list'], capture_output=True, text=True).stdout.splitlines()]
ins = {}
for l in subprocess.run([objdump, '-d', '--no-show-raw-insn', binary], capture_output=True, text=True).stdout.splitlines():
    m = re.match(r'^\s+([0-9a-f]+):\s+(\S+)\s*(.*)$', l)
    if m: ins[int(m.group(1), 16)] = (m.group(2), m.group(3).split('@')[0].strip())
lm0 = sym.get('__aeabi_lmul', -1)                    # absent when the compiler multiplies inline
lm1 = min([a for a in sym.values() if a > lm0]) if lm0 >= 0 else -1          # next symbol after the helper
bls = [a for a in sorted(ins) if lm0 <= a < lm1 and ins[a][0].startswith('bls')]
carry_pc = bls[0] + 2 if bls else None
def nreg(args):
    m = re.search(r'\{(.*)\}', args); return len(m.group(1).split(',')) if m else 0
def cycles(pc, nxt):
    op, args = ins[pc]; op = op.replace('.n', '')
    if op in ('bl', 'blx') and not args.startswith('r'): return 4
    if op in ('bx', 'blx'): return 3
    if op == 'b': return 3
    if re.match(r'^b(eq|ne|cs|cc|hs|lo|mi|pl|vs|vc|hi|ls|ge|lt|gt|le)$', op): return 3 if nxt != pc + 2 else 1
    if op in ('ldr', 'ldrb', 'ldrh', 'ldrsb', 'ldrsh', 'str', 'strb', 'strh'): return 2
    if op in ('ldmia', 'stmia', 'ldm', 'stm', 'push'): return 1 + nreg(args)
    if op == 'pop': return (4 if 'pc' in args else 1) + nreg(args)
    if op in ('mov', 'add', 'adds', 'movs') and args.startswith('pc'): return 3
    return 1
pat = re.compile(r'\[[0-9a-f]+/([0-9a-f]+)/')
def run(fn, seed):
    d = tempfile.mkdtemp(prefix='m0_', dir='/tmp'); log = os.path.join(d, 'log'); os.mkfifo(log)   # a pipe: nothing is stored
    r = subprocess.Popen(['qemu-arm', '-one-insn-per-tb', '-d', 'exec,nochain', '-D', log, binary, str(fn), str(seed)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    h = hashlib.md5(); hm = hashlib.md5(); n = cyc = car = calls = 0; on = False; prev = None; done = False
    with open(log) as f:
        for line in f:
            m = pat.search(line)
            if not m: continue
            pc = int(m.group(1), 16) & ~1
            if on is None: continue          # after the end marker: keep draining the pipe
            if not on:
                if pc == sym['trace_begin']: on = True
                continue
            if prev is not None: cyc += cycles(prev, pc)
            if pc == sym['trace_end']: done = True; on = None; continue
            h.update(m.group(1).encode()); n += 1
            if not (lm0 <= pc < lm1): hm.update(m.group(1).encode())
            if pc == carry_pc: car += 1
            if pc == lm0: calls += 1
            prev = pc
    r.wait(); os.unlink(log); os.rmdir(d)
    return (fn, seed, r.returncode, done, n, cyc, car, h.hexdigest()[:10], hm.hexdigest()[:10], calls)
jobs = [(f, s) for f in fns for s in seeds]
with ThreadPoolExecutor(max_workers=int(os.environ.get('JOBS', '6'))) as ex: res = list(ex.map(lambda a: run(*a), jobs))
detail = os.environ.get('DETAIL')
for fn in fns:
    rs = [r for r in res if r[0] == fn]
    if any(not r[3] or r[2] for r in rs): print(f"{fn} {names[fn]}: RUN PROBLEM"); continue
    cy = sorted(r[5] for r in rs); ca = [r[6] for r in rs]
    lin = len({r[5] - 2 * r[6] for r in rs}) == 1
    print(f"{fn:2d} {names[fn]:26s} inputs {len(rs):4d} | instruction sequences {len({r[7] for r in rs}):4d} | with __aeabi_lmul masked {len({r[8] for r in rs}):2d} | "
          f"cycles {cy[0]}..{cy[-1]} ({len(set(cy))} values) | __aeabi_lmul calls {rs[0][9]}{'' if len({r[9] for r in rs}) == 1 else ' (varies)'}, carry path {min(ca)}..{max(ca)} times | cycles - 2*carries constant: {'yes' if lin else 'no'}")
    if detail:
        for r in rs: print(f"      seed {r[1]:#x}: insns {r[4]} cycles {r[5]} calls {r[9]} carries {r[6]} path {r[7]} masked {r[8]}")
