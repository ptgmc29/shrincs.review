#!/usr/bin/env python3
"""Show what Rs holds at the SMLAL sites of the inlined update_fg_30 loop (modinv32_impl.h:385-386) in p521_modinv32:
for each outer iteration the Rs value repeats for every limb (a divstep matrix entry u/q/v/r), and its XScale latency class varies with the input."""
import sys, re
sys.argv = [sys.argv[0], sys.argv[1], 'scalar', '0']
src = open('trace_xscale.py').read().split("mode, n = sys.argv[2]")[0]
exec(src)
def site_trace(x):
    seen = []
    def h2(uc, addr, size, _):
        w = cache.get(addr)
        if w and w[2] == 'p521_modinv32':
            seen.append((addr, uc.reg_read(REGS[w[0]])))
    hh = mu.hook_add(UC_HOOK_CODE, h2)
    run('harness_scalar_inv', x.to_bytes(66, 'big')); mu.hook_del(hh); return seen
import random
for x in (3, random.Random(5).randrange(1, N)):
    s = site_trace(x)
    sites = sorted(set(a for a, _ in s))
    print(f'x={x:#x}'[:30], 'SMULL/SMLAL sites in p521_modinv32:', [hex(a) for a in sites])
    for a in sites:
        vals = [v for b, v in s if b == a]
        sv = [v - (1 << 32) if v >> 31 else v for v in vals]
        print(f'  site {a:#x}: {len(vals)} executions, {len(set(vals))} distinct Rs, first 6: {sv[:6]}, class hist:',
              {k: sum(1 for v in vals if mval(v, 1) == k) for k in (0, 1, 2)})
