import os, collections, math
from emu import Run, muls, f
N = 0x1fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409
s = {x.name: x['st_value'] for x in f.get_section_by_name('.symtab').iter_symbols()}
lo, hi = s['p521_modinv32_update_de_30'], s['p521_modinv32_update_de_30'] + 0x200
de = [a for a in muls if lo <= a < hi]
r = Run(); B = lambda v: v.to_bytes(66, 'big')
def calls(k):
    r.go(0, B(k), keep=True)
    t = [c for a, c in r.trace if a in de]
    per = len(t) // 43
    return [sum(t[i*per:(i+1)*per]) for i in range(43)]
rnd = lambda: int.from_bytes(os.urandom(66), 'big') % N
same = diff = 0; first = collections.Counter()
for i in range(100):
    k = rnd(); k2 = (rnd() >> 30 << 30) | (k & (2**30 - 1))   # same low 30 bits, other bits random
    c1, c2 = calls(k), calls(k2)
    same += c1[0] == c2[0]; diff += c1[1:] != c2[1:]; first[c1[0]] += 1
H = -sum(v/100*math.log2(v/100) for v in first.values())
print(f'update_de_30 per call: {len(de)} MUL sites, first call cycles equal for k,k2 sharing k mod 2^30: {same}/100; later calls differ: {diff}/100')
print(f'first-call cycle value: {len(first)} distinct values over 100 random k (empirical entropy {H:.1f} bits; 100 samples cap it at 6.6)')
