#!/usr/bin/env python3
"""flow.py <qemu-binary> <program> <addr2line> <nm> [nseeds]
Runs <program> under the emulator with block-execution logging for several seeds (class 0) and for the
three input classes at seed 1, cuts each log at calls to mark(), and compares the per-stage sequences of
executed block addresses. Prints stages whose sequence differs, with the first diverging address."""
import subprocess, sys, re, os
from array import array
qemu, prog, a2l, nm = sys.argv[1:5]
nseeds = int(sys.argv[5]) if len(sys.argv) > 5 else 6
NONET = os.environ['NONET']        # launcher that denies socket system calls (nonet.c)
mark = mend = None
for line in subprocess.run([nm, prog], capture_output=True, text=True).stdout.splitlines():
    p = line.split()
    if len(p) == 3 and p[2] == 'mark': mark = int(p[0], 16)
    if len(p) == 3 and p[2] == 'mark_end': mend = int(p[0], 16)
assert mark is not None and mend is not None
def entry_pcs(a):
    """Addresses at which the emulator can log the first block of a function whose symbol value is a."""
    if 'ppc64le' in qemu:                 # ELFv2: local entry point 8 bytes after the global one
        return {a, a + 8}
    if 'ppc64' in qemu:                   # ELFv1: the symbol names a descriptor whose first word is the code address
        o = subprocess.run([nm[:-2] + 'objdump', '-s', '--start-address=%#x' % a, '--stop-address=%#x' % (a + 8), prog], capture_output=True, text=True).stdout
        for line in o.splitlines():
            p = line.split()
            if len(p) >= 3 and p[0] == '%x' % a: return {int(p[1] + p[2], 16)}
        raise SystemExit('no descriptor for %#x' % a)
    return {a}
mark_set, mend_set = entry_pcs(mark), entry_pcs(mend)
rx = re.compile(rb'\[[0-9a-f]+/([0-9a-f]+)/')
def run(seed, cls):
    r, w = os.pipe()
    p = subprocess.Popen([NONET] + qemu.split() + ['-d', 'exec,nochain', '-D', '/dev/fd/%d' % w, prog, str(seed), str(cls)], pass_fds=(w,), stdout=subprocess.DEVNULL)
    os.close(w)
    stages = {}; cur = 0; pcs = None
    with os.fdopen(r, 'rb') as f:
        for line in f:
            m = rx.search(line)
            if not m: continue
            pc = int(m.group(1), 16)
            if pc in mark_set:                  # a new compared stage opens (closing any open one)
                if pcs is not None: stages[cur] = pcs
                cur += 1; pcs = array('Q')
            elif pc in mend_set:
                if pcs is not None: stages[cur] = pcs
                pcs = None
            elif pcs is not None:
                pcs.append(pc)
    p.wait()
    assert p.returncode == 0, p.returncode
    return stages
def sym(pc):
    o = subprocess.run([a2l, '-f', '-i', '-e', prog, hex(pc)], capture_output=True, text=True).stdout.split('\n')
    return ' <- '.join('%s (%s)' % (o[i], '/'.join(o[i+1].split('/')[-2:])) for i in range(0, len(o) - 1, 2))
CONTROL = 20
def compare(label, a, b):
    bad = 0
    for st in sorted(a):
        if st == CONTROL:
            global control_seen
            control_seen += (a[st] != b.get(st))
            continue
        if a[st] != b.get(st):
            bad += 1
            x, y = a[st], b[st]
            i = 0
            while i < min(len(x), len(y)) and x[i] == y[i]: i += 1
            print('  DIFF %s stage %d: %d vs %d blocks, first divergence at block %d' % (label, st, len(x), len(y), i))
            if i > 0: print('     last common block: %s' % sym(x[i-1]))
            if i < len(x): print('     then run A: %s' % sym(x[i]))
            if i < len(y): print('     then run B: %s' % sym(y[i]))
    return bad
FIRST_FLAG = 10
control_seen = 0
base = run(1, 0)
print('%s: %d compared stages, %d blocks' % (os.path.basename(prog), len(base), sum(len(v) for v in base.values())))
tot = 0
for s in range(2, nseeds + 1):
    tot += compare('seed 1 vs seed %d (all secrets differ, all valid)' % s, base, run(s, 0))
print('  secret-value comparison: %d differing stage(s) over %d seed pairs; positive control differed in %d of %d pairs' % (tot, nseeds - 1, control_seen, nseeds - 1))
for c in (1, 2):
    n = compare('class 0 vs class %d (seed 1)' % c, {k: v for k, v in base.items() if FIRST_FLAG <= k < 18}, run(1, c))
    print('  class %d: %d differing stage(s) among the flag stages' % (c, n))
