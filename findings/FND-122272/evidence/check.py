import sys
sys.path.insert(0, ".")
from model import sqr
cases = [l.split() for l in open("cases.txt")]
for build in ("native", "struct"):
    outs = [l.split() for l in open(f"out_{build}.txt")]
    assert len(outs) == len(cases)
    mism = 0; r1max = {}; carrymax = {}
    for cse, o in zip(cases, outs):
        m = int(cse[0]); a = [int(x) for x in cse[1:]]
        t, carry, _ = sqr(a)
        mism += t != [int(x) for x in o[1:]]
        r1max[m] = max(r1max.get(m, 0), int(o[2])); carrymax[m] = max(carrymax.get(m, 0), carry)
    print(f"{build}: cases={len(cases)} model-vs-C limb mismatches={mism}; max carry into t1 by m={carrymax}; "
          f"max r[1] by m=" + ", ".join(f"{m}: 2^58{r1max[m]-2**58:+d}" for m in sorted(r1max)) + f"; r[1] < 2^59 for all: {all(v < 2**59 for v in r1max.values())}")
