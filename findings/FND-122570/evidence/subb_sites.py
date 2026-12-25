#!/usr/bin/env python3
"""subb_sites.py <qemu> <program> <nm> <addr2line> [ncalls]
Finds the blocks of p521_scalar_add that are executed in some calls and not in others, and matches each
against simple predicates of the inputs (borrows of the half-word chain (k + offset) - n, carries of
k + offset, plain comparisons)."""
import subprocess, sys, os, re
qemu, prog, nm, a2l = sys.argv[1:5]; ncalls = sys.argv[5] if len(sys.argv) > 5 else '300'
N = 0x1fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409
M = 0xffffffff
sym = {}
for line in subprocess.run([nm, prog], capture_output=True, text=True).stdout.splitlines():
    p = line.split()
    if len(p) == 3: sym[p[2]] = int(p[0], 16)
mark, mend = sym['mark'], sym['mark_end']
NONET = os.environ['NONET']        # launcher that denies socket system calls (nonet.c)
out = subprocess.run([NONET] + qemu.split() + [prog, ncalls], capture_output=True, text=True).stdout.split('\n')
off = int([l for l in out if l.startswith('offset')][0].split()[1], 16)
ks = [int(l.split()[1], 16) for l in out if l.startswith('k ')]
r, w = os.pipe()
p = subprocess.Popen([NONET] + qemu.split() + ['-d', 'exec,nochain', '-D', '/dev/fd/%d' % w, prog, ncalls], pass_fds=(w,), stdout=subprocess.DEVNULL)
os.close(w)
rx = re.compile(rb'\[[0-9a-f]+/([0-9a-f]+)/'); paths = []; cur = None
with os.fdopen(r, 'rb') as f:
    for line in f:
        m = rx.search(line)
        if not m: continue
        pc = int(m.group(1), 16)
        if pc == mark: cur = []
        elif pc == mend:
            if cur is not None: paths.append(cur); cur = None
        elif cur is not None: cur.append(pc)
p.wait()
allb = sorted(set(b for pa in paths for b in pa))
var = [b for b in allb if any(b not in pa for pa in paths)]
def half(x, j): return (x >> (32 * j)) & M
cands = {}
for idx, k in enumerate(ks):
    t = k + off; bin_ = 0; c = 0
    for j in range(18):
        a, b = half(t, j), half(N, j)
        bo = 1 if a < b + bin_ else 0
        cands.setdefault('borrow%d: half-word %d of (k+offset) < half-word %d of n + borrow-in' % (j, j, j), []).append(bo)
        cands.setdefault('lt%d: half-word %d of (k+offset) < half-word %d of n' % (j, j, j), []).append(1 if a < b else 0)
        cands.setdefault('eq%d: half-word %d of (k+offset) == half-word %d of n' % (j, j, j), []).append(1 if a == b else 0)
        s = half(k, j) + half(off, j) + c; c = s >> 32
        cands.setdefault('carry%d: carry out of half-word %d of k + offset' % (j, j), []).append(c)
        bin_ = bo
print('%s: %d calls, %d distinct blocks, %d executed in only some calls' % (os.path.basename(prog), len(ks), len(allb), len(var)))
def where(pc):
    o = subprocess.run([a2l, '-f', '-i', '-e', prog, hex(pc)], capture_output=True, text=True).stdout.split('\n')
    return ' <- '.join('%s:%s' % (o[i], o[i+1].split('/')[-1]) for i in range(0, len(o) - 1, 2))
seen = set()
for b in var:
    v = [1 if b in pa else 0 for pa in paths]
    hits = [name for name, c in cands.items() if c == v] + ['NOT ' + name for name, c in cands.items() if [1 - x for x in c] == v]
    print('  block %#x (%s): executed in %d of %d calls; matches: %s' % (b, where(b), sum(v), len(v), '; '.join(hits) if hits else 'none of the candidates'))
    for h in hits: seen.add(h.replace('NOT ', '').split(':')[0])
print('  predicates exposed:', sorted(seen))
