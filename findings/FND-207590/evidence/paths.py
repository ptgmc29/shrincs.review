import random, collections
from cris_sim import load, umulsidi3, mul
for ver in (0, 8):
    pu = load(f'umulsidi3_v{ver}.s', '__umulsidi3'); pm = load(f'mulsi3_v{ver}.s', '___Mul')
    rnd = random.Random(7); tu = collections.defaultdict(set); tm = collections.defaultdict(set)
    for i in range(60000):
        u = rnd.getrandbits(rnd.choice([1, 15, 16, 17, 30, 32])); v = rnd.getrandbits(rnd.choice([1, 15, 16, 17, 30, 32]))
        if i % 7 == 0: u &= 0xffff0000
        if i % 11 == 0: v &= 0xffff0000
        _, n, p = umulsidi3(pu, u, v); tu[p].add(n)
        _, n, p = mul(pm, u, v); tm[p].add(n)
    print('v%d __umulsidi3 paths:' % ver)
    for p, s in sorted(tu.items(), key=lambda x: min(x[1])): print('  ', sorted(s), ' '.join(p))
    print('v%d ___Mul paths:' % ver)
    for p, s in sorted(tm.items(), key=lambda x: min(x[1])): print('  ', sorted(s), ' '.join(p))
