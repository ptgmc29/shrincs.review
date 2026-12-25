#!/usr/bin/env python3
"""subb_paths.py <qemu> <program> <nm> [ncalls]
For each call of p521_scalar_add(d, offset, k) made by subb_paths.c, takes the sequence of executed block
addresses from the emulator log and the 18 borrow bits of the half-word subtraction chain (k + offset) - n,
computed here independently, and reports how the two relate."""
import subprocess, sys, os, re, math
qemu, prog, nm = sys.argv[1:4]; ncalls = sys.argv[4] if len(sys.argv) > 4 else '200'
N = 0x1fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409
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
            if cur is not None: paths.append(tuple(cur)); cur = None
        elif cur is not None: cur.append(pc)
p.wait()
assert len(paths) == len(ks), (len(paths), len(ks))
def borrows(t):
    bits = []; bin_ = 0
    for j in range(18):
        a = (t >> (32 * j)) & 0xffffffff; b = (N >> (32 * j)) & 0xffffffff
        bo = 1 if a < b + bin_ else 0
        bits.append(bo); bin_ = bo
    return tuple(bits)
bv = [borrows(k + off) for k in ks]
p2b = {}; b2p = {}
for pa, b in zip(paths, bv):
    p2b.setdefault(pa, set()).add(b); b2p.setdefault(b, set()).add(pa)
print('%s: %d calls; block count per call: %s' % (os.path.basename(prog), len(ks), sorted(set(len(x) for x in paths))))
print('  distinct block sequences: %d; distinct borrow-bit vectors: %d' % (len(p2b), len(b2p)))
print('  every borrow vector maps to one sequence: %s; every sequence maps to one borrow vector: %s' % (all(len(v) == 1 for v in b2p.values()), all(len(v) == 1 for v in p2b.values())))
varying = [j for j in range(18) if len(set(b[j] for b in bv)) > 1]
H = 0.0
for j in varying:
    q = sum(b[j] for b in bv) / len(bv); H += -(q * math.log2(q) + (1 - q) * math.log2(1 - q))
print('  borrow bits that vary over the sample: %s (sum of their one-bit entropies: %.2f bits)' % (varying, H))
wrap = [1 - b[17] for b in bv]
print('  calls with k + offset >= n (last borrow 0): %d of %d' % (sum(wrap), len(wrap)))
# does the sequence determine the last borrow alone?
last = {}
for pa, b in zip(paths, bv): last.setdefault(pa, set()).add(b[17])
print('  the block sequence determines the last borrow (whether k + offset >= n): %s' % all(len(v) == 1 for v in last.values()))
