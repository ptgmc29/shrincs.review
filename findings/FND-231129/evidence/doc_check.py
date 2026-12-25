#!/usr/bin/env python3
"""Pinned C/Rust docs vs examples/sign.c's store-bypass call.  For every sentence that names sign.c (with the sentence after it) in a line about
store bypass/SSBD, print it and say whether it limits the example's call to some processors or builds (Zen, NO_ASM,
portable, Granite, 'only', 'these cores').  Also print the processor-table rows for Zen 3/4 and the duty sentences.
PASS means: the table restricts SSBD for C/Rust on Zen 3/4, yet no sentence that cites sign.c says its x86-64 call
should depend on the processor or the build.  Usage: doc_check.py <docs-dir>"""
import os, re, sys
d = sys.argv[1]
def lines(f): return open(os.path.join(d, f), encoding='utf-8').read().splitlines()
zen_row = [(f, n, l) for f in sorted(os.listdir(d)) for n, l in enumerate(lines(f), 1)
           if l.startswith('| Zen 3') and 'ssbd' in l.lower()]
for f, n, l in zen_row: print('Zen row  %s:%d: %s' % (f, n, l[:400]))
restrict = any('only for' in l.lower() and 'go' in l.lower() or 'does not help compiled code' in l.lower() for _, _, l in zen_row)
cites, qualified = [], []
for f in sorted(os.listdir(d)):
    for n, l in enumerate(lines(f), 1):
        if 'sign.c' not in l or not re.search(r'store.bypass|ssbd', l, re.I): continue
        parts = re.split(r'(?<=[.;])\s+', l)
        for i, s in enumerate(parts):
            if 'sign.c' not in s: continue
            s = ' '.join(parts[i:i + 2])        # the citing sentence and the one after it
            cond = [w for w in ('zen', 'no_asm', 'portable', 'granite', 'emerald', 'only', 'these cores', 'x86-64') if w in s.lower()]
            cites.append((f, n)); print('cites sign.c %s:%d [%s]: %s' % (f, n, ','.join(cond) or 'no condition', s[:330]))
            if any(w in cond for w in ('zen', 'no_asm', 'portable', 'only')): qualified.append((f, n))
print('processor table restricts SSBD for C/Rust on Zen 3/4:', restrict)
print('sentences citing sign.c for store bypass: %d; limited to Zen/NO_ASM/portable/only: %d' % (len(cites), len(qualified)))
ok = restrict and cites and not qualified
print(('PASS' if ok else 'FAIL') + ': the docs cite sign.c\'s store-bypass call %d times and never limit it by processor or build' % len(cites))
sys.exit(0 if ok else 1)
