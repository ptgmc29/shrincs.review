"""My own scan of the pinned git trees (fetched on the host from api.github.com at a9d52cd5) for lean4lean
drivers, and of the fetched text files for a list of 416 modules. Prints counts; exits 1 if the pin holds
more than one lean4lean driver (that is, if an earlier form is pinned beside second/Replay.lean)."""
import glob, json, os, re, sys
S = os.environ.get('SCAN_ROOT', '/work/src')
drivers, files = [], 0
for f in sorted(glob.glob(S + '/trees/*.json')):
    top = os.path.basename(f)[:-5]
    t = json.load(open(f))
    assert not t['truncated'], f
    for e in t['tree']:
        files += e['type'] == 'blob'
        p = top + '/' + e['path']
        if e['type'] == 'blob' and p.endswith('.lean') and os.path.basename(p).lower().startswith('replay'):
            drivers.append((p, e['sha']))
print('blobs in the 15 pinned proofs subtrees:', files)
print('files named Replay*.lean:', len(drivers))
for p, s in drivers: print('  ', s, p)
# which of them import lean4lean (fetched copies)
l4l = []
for p, s in drivers:
    local = os.path.join(S, p)
    if os.path.exists(local):
        txt = open(local).read()
        imp = bool(re.search(r'^import Lean4Lean', txt, re.M))
        print('  fetched %s: imports Lean4Lean = %s' % (p, imp))
        l4l += [p] if imp else []
    else:
        print('  not fetched:', p)
# second.py names the driver it builds
sp = open(S + '/tools-machine/second.py').read()
print('second.py builds lean4lean from:', re.findall(r"\('lean4lean', 'second-replay', 'SecondReplay', '([^']+)'\)", sp))
# a list of the 416 sampled modules: look for the number in every fetched text file
hits = []
for root, _, fs in os.walk(S):
    for n in fs:
        if n.endswith('.json'): continue
        q = os.path.join(root, n)
        for i, l in enumerate(open(q, errors='replace'), 1):
            if re.search(r'\b416\b', l): hits.append('%s:%d:%s' % (q[len(S)+1:], i, l.strip()[:60]))
tt = [h for h in hits if h.startswith('tools-machine/times.txt:')]
print('lines with the number 416 in fetched files, times.txt aside:', [h for h in hits if h not in tt])
print('times.txt lines with 416 (seconds column of the build times, not a module list): %d, all of the form "416 MODULE": %s'
      % (len(tt), all(h.split(':', 2)[2].startswith('416 ') for h in tt)))
print('lean4lean drivers in the pin:', l4l)
sys.exit(0 if len(l4l) == 1 else 1)
