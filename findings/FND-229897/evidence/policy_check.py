"""Feeds stand-in driver output to the pinned second.py (a9d52cd5, blob 8475609f) and reads the verdicts that its
l4l() gives. second.pipeline is replaced, so no checker is run: only second.py's parsing and its rules on axioms.
Lines are shaped as the pinned second/Replay.lean (blob 3730d608) prints them (L66-67, L82-83).
'without' cases drop the AXIOM or BARRED lines, as a driver form that does not print them would."""
import sys
import os; sys.path.insert(0, os.environ.get('SCAN_ROOT', '/work/src') + '/tools-machine')
import second
second.W = '/tmp/second-work'
out = {}
second.pipeline = lambda cmds, log: ([out['code']], [1], 0.1, out['text'], False)

def replayed(m, n=2, size=2, d=2, dup=0):      # Replay.lean L82-83
    return 'REPLAYED %s %d of %d constants, %d declarations added, %d duplicates, 5 ms\n' % (m, n, size, d, dup)

cases = [      # name, module, driver text, exit code, expected verdict
    ('ZzAxiom, pinned driver lines', 'ZzAxiom', 'AXIOM zz_given other false\n' + replayed('ZzAxiom'), 0, 'refused'),
    ('ZzAxiom, without the AXIOM line', 'ZzAxiom', replayed('ZzAxiom'), 0, 'pass'),
    ('ZzSorry, pinned driver lines', 'ZzSorry', 'BARRED zz_sorry sorryAx\n' + replayed('ZzSorry', 1, 1, 1), 0, 'refused'),
    ('ZzSorry, without the BARRED line', 'ZzSorry', replayed('ZzSorry', 1, 1, 1), 0, 'pass'),
    ('ofReduceBool use, pinned driver lines', 'M.X', 'BARRED M.t Lean.ofReduceBool\n' + replayed('M.X'), 0, 'refused'),
    ('ofReduceBool use, without the BARRED line', 'M.X', replayed('M.X'), 0, 'pass'),
    ('own native_decide axiom, second.py rules', 'M.N', 'AXIOM M.t._native.native_decide.ax_1_1 native true\n' + replayed('M.N'), 0, 'pass'),
    ('foreign native_decide axiom (OWN false)', 'M.N', 'AXIOM Q.t._native.native_decide.ax_1_1 native false\n' + replayed('M.N'), 0, 'refused'),
    ('REPLAYED line without the duplicates field', 'M.Y', 'REPLAYED M.Y 2 of 2 constants, 2 declarations added, 5 ms\n', 0, 'none'),
    ('REFUSED line, exit 1', 'M.Z', 'REFUSED M.Z: (kernel) declaration type mismatch\n', 1, 'refused'),
]
bad = 0
for name, m, text, code, want in cases:
    out.update(code=code, text=text)
    v = second.l4l(m)[0]
    ok = v == want
    bad += not ok
    print('%-48s verdict %-8s expected %-8s %s' % (name, v, want, 'ok' if ok else 'WRONG'))
# replay.py (gate) sets NATIVE to match nothing: the same own native axiom is then refused
second.NATIVE = __import__('re').compile('$^.')
out.update(code=0, text='AXIOM M.t._native.native_decide.ax_1_1 native true\n' + replayed('M.N'))
v = second.l4l('M.N')[0]; bad += v != 'refused'
print('%-48s verdict %-8s expected %-8s %s' % ('own native axiom under gate/replay.py L10', v, 'refused', 'ok' if v == 'refused' else 'WRONG'))
print('cases as expected: %d of %d' % (len(cases) + 1 - bad, len(cases) + 1))
sys.exit(1 if bad else 0)
