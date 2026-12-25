import os, statistics, collections, bisect
from emu import Run, muls, f
N = 0x1fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409
funcs = sorted((s['st_value'], s.name) for s in f.get_section_by_name('.symtab').iter_symbols() if s['st_info']['type'] == 'STT_FUNC' and s['st_value'])
fa = [a for a, _ in funcs]
fn = lambda a: funcs[bisect.bisect_right(fa, a) - 1][1]
r = Run(); B = lambda v: v.to_bytes(66, 'big')
per = collections.defaultdict(list)
for i in range(60):
    k = int.from_bytes(os.urandom(66), 'big') % N
    r.go(0, B(k), keep=True)
    tot = collections.Counter(); cnt = collections.Counter()
    for a, c in r.trace: tot[a] += c; cnt[a] += 1
    for a in tot: per[a].append((tot[a], cnt[a]))
for a in sorted(per):
    v = [t for t, _ in per[a]]
    print(f'{a:x} {fn(a):40s} mul {muls[a][0]:>4},{muls[a][1]:<4} execs/inv {per[a][0][1]:5d} cycles mean {statistics.mean(v):8.0f} sd {statistics.pstdev(v):6.0f} range {min(v)}-{max(v)}')
