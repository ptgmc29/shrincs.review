#!/usr/bin/env python3
# Per mb<k>.elf (p521_scalar_inverse on input k, 21x25 Mul32 build linked with the -mno-xl-soft-mul libgcc __muldi3):
# run qemu-microblaze (-one-insn-per-tb -d nochain,exec), count __muldi3 calls, how often the generic umul_ppmm
# carry path runs (insn after 'cmpu; bgeid' = imm 1 / addik __x3 += 2^16), and instructions spent in
# p521_modinv32 + update_de_30 + __muldi3. Exit code = hash of the result, checked against the host build.
import subprocess, re
host = {int(m[1]): int(m[2]) for m in re.finditer(r'(\d+) code=(\d+)', subprocess.run(['./host'], capture_output=True, text=True).stdout)}
def syms(elf):
    d = {}
    for l in subprocess.run(['microblaze-elf-nm', '-S', elf], capture_output=True, text=True).stdout.split('\n'):
        p = l.split()
        if len(p) == 4: d[p[3]] = (int(p[0], 16), int(p[0], 16) + int(p[1], 16))
    return d
def carry_pc(elf, lo, hi):
    out = subprocess.run(['microblaze-elf-objdump', '-d', '--start-address=%d' % lo, '--stop-address=%d' % hi, elf], capture_output=True, text=True).stdout
    L = [l for l in out.split('\n') if re.match(r'\s*[0-9a-f]+:', l)]
    for i, l in enumerate(L):
        if re.search(r'\bcmpu\b', l) and re.search(r'\bbgeid\b', L[i + 1]):
            return int(L[i + 3].split(':')[0], 16), L[i].strip(), L[i + 1].strip(), L[i + 3].strip(), L[i + 4].strip()
res = []
for k in range(12):
    elf = 'mb%d.elf' % k; sy = syms(elf)
    rng = [sy['p521_modinv32'], sy['p521_modinv32_update_de_30'], sy['__muldi3']]
    cpc, *ins = carry_pc(elf, *sy['__muldi3'])
    if k == 0: print('carry site in __muldi3:', ' | '.join(ins))
    log = '/tmp/mbc_%d.log' % k
    r = subprocess.run(['qemu-microblaze', '-one-insn-per-tb', '-d', 'nochain,exec', '-D', log, './' + elf])
    n = calls = car = 0
    for l in open(log):
        m = re.search(r'/([0-9a-f]{16})/', l)
        if not m: continue
        pc = int(m[1], 16)
        if any(lo <= pc < hi for lo, hi in rng): n += 1
        if pc == sy['__muldi3'][0]: calls += 1
        if pc == cpc: car += 1
    res.append((n, car))
    print('set %2d: __muldi3 calls %5d, carry path taken %4d, insns in modinv32+update_de_30+__muldi3 %7d, exit %3d %s' % (k, calls, car, n, r.returncode, 'matches host' if r.returncode == host[k] else 'MISMATCH'))
print('carry path %d..%d; insns %d..%d (spread %d)' % (min(c for _, c in res), max(c for _, c in res), min(n for n, _ in res), max(n for n, _ in res), max(n for n, _ in res) - min(n for n, _ in res)))
