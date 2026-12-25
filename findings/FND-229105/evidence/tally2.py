#!/usr/bin/env python3
"""tally2.py SAILDIR: rebuild mutants.py's fault list (without running Lean) and join it with the
recorded outcomes in results/mutants-{x86,arm}.txt. Prints counts per image and fault class and
asserts the claims of TASK-964608. Exit 1 if any assertion fails."""
import os, re, sys, collections
d = sys.argv[1]
src = open(os.path.join(d, 'mutants.py')).read()
cut = src.index('with ThreadPoolExecutor')            # stop before Lean would be invoked
os.environ['BUILT'] = '/nonexistent'
g = {'__file__': os.path.join(d, 'mutants.py'), '__name__': 'tally'}
exec(compile(src[:cut], 'mutants.py', 'exec'), g)
faults = g['faults']
rec = [l.rstrip('\n') for f in ('x86', 'arm') for l in open(f'{d}/results/mutants-{f}.txt') if l.strip()]
outc = [l.split('  ', 1) for l in rec]
names = [w for w, _, _ in faults]
ok = True
def need(c, m):
    global ok
    print(('PASS ' if c else 'FAIL ') + m); ok &= bool(c)
need(names == [w for _, w in outc], f'fault list ({len(names)}) equals recorded lines ({len(outc)}) in order')
# images written by images.py
imgsrc = open(os.path.join(d, 'images.py')).read()
print('images.py writes:', re.findall(r"^if want\('(\w+)'\)", imgsrc, re.M), re.findall(r"x86_go\('(\w+)'", imgsrc))
def cls(w):
    if 'no fault' in w: return 'control'
    if ': bit ' in w: return 'bit flip'
    if re.search(r': (a place|a hole|an addend|another register behind adrp)$', w): return 'link fault'
    return 'substitution'
tab = collections.Counter(); per = collections.Counter()
for (res, w), (_, img, _) in zip(outc, faults):
    tab[(img, cls(w), res)] += 1; per[img] += 1
for k in sorted(tab): print(f'{k[0]:11s} {k[1]:12s} {k[2]:8s} {tab[k]}')
print('lines per image:', dict(per))
for arch in ('Arm', 'X86'):
    ch = [(r, w, i) for (r, w), (_, i, _) in zip(outc, faults) if i.startswith(arch) and cls(w) != 'control']
    passed = [(w, i) for r, w, i in ch if r == 'passed']
    print(f'{arch}: {len(ch)} changes, {sum(r=="refused" for r,_,_ in ch)} refused, passed: {passed}')
    need(len(passed) == 1 and passed[0][1].endswith('.Small'), f'{arch}: exactly one change passes and it is in the Small image')
    go = [(r, w) for r, w, i in ch if '.Go' in i]
    need(go and all(r == 'refused' for r, _ in go), f'{arch}: all {len(go)} Go-image changes refused')
    need(all(cls(w) != 'substitution' for _, w in go), f'{arch}: no instruction substitution targets a Go image')
need(len([1 for r, w in outc if w.startswith('Arm') and cls(w) != 'control']) == 54, 'Arm total 54 (README.md:46)')
need(len([1 for r, w in outc if w.startswith('X86') and cls(w) != 'control']) == 46, 'X86 total 46 (README.md:46)')
print('RESULT', 'ok' if ok else 'FAILED'); sys.exit(0 if ok else 1)
