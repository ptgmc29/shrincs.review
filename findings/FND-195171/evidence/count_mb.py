#!/usr/bin/env python3
# Runs each mb_<kind>_<set>.elf under qemu-microblaze (one insn per TB, exec log) and counts
# executed instructions in total and inside __mulsi3; checks the exit code against the host result.
import subprocess, re, sys, os
host = {}
for l in subprocess.run(['./host'], capture_output=True, text=True).stdout.split('\n'):
    m = re.match(r'(\d+) mul=\S+ code=(\d+) sqr code=(\d+)', l)
    if m: host[int(m[1])] = (int(m[2]), int(m[3]))
def syms(elf):
    out = subprocess.run(['microblaze-elf-nm', '-S', elf], capture_output=True, text=True).stdout
    d = {}
    for l in out.split('\n'):
        p = l.split()
        if len(p) == 4: d[p[3]] = (int(p[0], 16), int(p[0], 16) + int(p[1], 16))
        elif len(p) == 3: d[p[2]] = (int(p[0], 16), None)
    return d
for kind in ('mul', 'sqr'):
    tot = []
    for s in range(12):
        elf = 'mb_%s_%d.elf' % (kind, s)
        sy = syms(elf); lo = sy['__mulsi3'][0]
        # __mulsi3 from mulsi3.S has .size; fall back to next symbol
        hi = sy['__mulsi3'][1] or min(a for a, _ in sy.values() if a > lo)
        log = '/tmp/q_%s_%d.log' % (kind, s)
        r = subprocess.run(['qemu-microblaze', '-one-insn-per-tb', '-d', 'nochain,exec', '-D', log, './' + elf])
        n = ins = calls = 0
        for l in open(log):
            m = re.search(r'/([0-9a-f]{16})/', l)
            if not m: continue
            pc = int(m[1], 16); n += 1
            if lo <= pc < hi:
                ins += 1
                if pc == lo: calls += 1
        ok = r.returncode == host[s][0 if kind == 'mul' else 1]
        tot.append(n)
        print('%s set %2d: total %7d insns, in __mulsi3 %7d over %4d calls, exit %3d %s' % (kind, s, n, ins, calls, r.returncode, 'matches host' if ok else 'MISMATCH'))
    print('%s spread over 12 inputs: %d..%d (%d)' % (kind, min(tot), max(tot), max(tot) - min(tot)))
