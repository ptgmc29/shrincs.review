"""Runs the pure-Python part of the pinned second.py controls (L478-488): the five made-up record sets given to
second.join(), with their expected counts. The checker-dependent controls (CONTROLS, L400-408) need lean, lean4lean
and nanoda builds, which this container does not have; they are not run."""
import re, sys
sys.path.insert(0, '/work/src/tools-machine')
import second
src = open('/work/src/tools-machine/second.py').read()
block = src[src.index("    rec = lambda imports"):src.index("    for name, recs, want in cases:")]
ns = {}
exec('\n'.join(l[4:] for l in block.splitlines()), ns)
bad = 0
for name, recs, want in ns['cases']:
    got = tuple(map(len, second.join(recs)))
    bad += got != want
    print('join, %s: got %s, expected %s%s' % (name, got, want, '' if got == want else ' (WRONG)'))
print('join controls as expected: %d of %d' % (len(ns['cases']) - bad, len(ns['cases'])))
sys.exit(1 if bad else 0)
