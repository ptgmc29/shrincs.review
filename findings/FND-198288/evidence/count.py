#!/usr/bin/env python3
# For each mb<set>.elf: run under qemu-microblaze (one insn per TB, exec log), count executed
# instructions in p521_scalar_inverse's callees p521_modinv32 + p521_modinv32_update_de_30, and at every
# extendsidi2 site (add/addc/beqi .+8/addi -1) in those two functions count how often the
# not-taken path (sign bit 1: 'addi rX,r0,-1' executes) runs. Exit code checked against host build.
import subprocess, re
host = {int(m[1]): int(m[2]) for m in re.finditer(r'(\d+) code=(\d+)', subprocess.run(['./host'], capture_output=True, text=True).stdout)}
def syms(elf):
    d = {}
    for l in subprocess.run(['microblaze-elf-nm', '-S', elf], capture_output=True, text=True).stdout.split('\n'):
        p = l.split()
        if len(p) == 4: d[p[3]] = (int(p[0], 16), int(p[0], 16) + int(p[1], 16))
    return d
def sites(elf, lo, hi):
    out = subprocess.run(['microblaze-elf-objdump', '-d', '--start-address=%d' % lo, '--stop-address=%d' % hi, elf], capture_output=True, text=True).stdout
    s = []
    lines = [l for l in out.split('\n') if re.match(r'\s*[0-9a-f]+:', l)]
    for i, l in enumerate(lines):
        if re.search(r'\bbeqi\s+r\d+, 8\b', l) and i + 1 < len(lines) and re.search(r'addi\s+r\d+, r0, -1', lines[i + 1]):
            s.append(int(lines[i + 1].split(':')[0], 16))
    return s
res = []
for k in range(12):
    elf = 'mb%d.elf' % k
    sy = syms(elf)
    rng = [sy['p521_modinv32'], sy['p521_modinv32_update_de_30']]
    st = []
    for lo, hi in rng: st += sites(elf, lo, hi)
    log = '/tmp/mbq_%d.log' % k
    r = subprocess.run(['qemu-microblaze', '-one-insn-per-tb', '-d', 'nochain,exec', '-D', log, './' + elf])
    n = 0; nt = 0; ss = set(st)
    for l in open(log):
        m = re.search(r'/([0-9a-f]{16})/', l)
        if not m: continue
        pc = int(m[1], 16)
        if any(lo <= pc < hi for lo, hi in rng): n += 1
        if pc in ss: nt += 1
    res.append(n)
    print('set %2d: modinv32+update_de_30 %8d insns, sign-extension sites %d, not-taken (negative) %6d, exit %3d %s' % (k, n, len(st), nt, r.returncode, 'matches host' if r.returncode == host[k] else 'MISMATCH'))
print('spread %d..%d (%d insns)' % (min(res), max(res), max(res) - min(res)))
