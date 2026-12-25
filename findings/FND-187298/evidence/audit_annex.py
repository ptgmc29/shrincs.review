#!/usr/bin/env python3
"""Audit 0x50 annex coverage in pq_script_assets.json (own analysis script, A7)."""
import json, sys, collections

path = sys.argv[1] if len(sys.argv) > 1 else 'pr7/pq_script_assets.json'
data = json.load(open(path))

def parse_prevout(h):
    b = bytes.fromhex(h)
    assert b[8] < 0xfd
    return b[9:9 + b[8]]

def witver(spk):
    if len(spk) == 34 and spk[0] in (0x00, 0x51, 0x52) and spk[1] == 0x20:
        return spk[0] - 0x50 if spk[0] else 0
    return None

rows = []
for i, e in enumerate(data):
    sp = e.get('success') or e.get('failure')
    w = [bytes.fromhex(x) for x in sp['witness']]
    ver = witver(parse_prevout(e['prevouts'][e['index']]))
    annex = None
    leafver = None
    role = None
    sw = list(w)
    if ver == 1:
        if len(sw) >= 2 and sw[-1] and sw[-1][0] == 0x50:
            annex = sw.pop()
        if len(sw) == 1:
            role = 'keypath'
        else:
            control = sw.pop(); script = sw.pop()
            leafver = control[0] & 0xfe
            role = 'scriptpath'
    elif ver == 2:
        if len(sw) == 0:
            role = 'empty'
        elif len(sw) < 2:
            role = 'short'
        elif len(sw) == 2 and sw[-1] and sw[-1][0] == 0x50:
            role = 'short-2elem-annex'
        else:
            if sw[-1] and sw[-1][0] == 0x50:
                annex = sw.pop()
            control = sw.pop(); script = sw.pop()
            leafver = (control[0] & 0xfe) if control else None
            role = 'scriptpath' if control else 'short'
    rows.append(dict(i=i, ver=ver, role=role, leaf=leafver, annex=annex,
                     n=len(w), wlens=[len(x) for x in w], comment=e['comment']))

print('file:', path)
print('entries:', len(rows))
print('by version:', dict(collections.Counter(r['ver'] for r in rows)))
print('v1 leaf counts:', dict(collections.Counter(hex(r['leaf']) for r in rows if r['ver'] == 1 and r['leaf'] is not None)))
print('v2 leaf counts:', dict(collections.Counter(hex(r['leaf']) for r in rows if r['ver'] == 2 and r['leaf'] is not None)))
annex_rows = [r for r in rows if r['annex'] is not None]
print('recognized annex entries:', len(annex_rows))
for r in annex_rows:
    print('  annex entry', r['i'], 'v', r['ver'], 'leaf', hex(r['leaf']) if r['leaf'] is not None else None,
          'annex_len', len(r['annex']), '|', r['comment'])
print('max annex length:', max((len(r['annex']) for r in annex_rows), default=0))
trailing50 = [r for r in rows if r['role'] == 'short-2elem-annex']
print('two-element 0x50 rejection entries:', [(r['i'], r['wlens'], r['comment']) for r in trailing50])
one_item_50 = [r for r in rows if r['n'] == 1 and r['wlens'][0] > 0 and
               (data[r['i']].get('success') or data[r['i']].get('failure'))['witness'][0].lower().startswith('50')]
print('one-item 0x50 witnesses:', one_item_50)
v2c2 = [r for r in rows if r['ver'] == 2 and r['leaf'] == 0xc2]
print('P2MR leaf-0xc2 entries:', [r['i'] for r in v2c2])
print('P2MR leaf-0xc2 entries with annex:', [r['i'] for r in v2c2 if r['annex'] is not None])
v1key = [r for r in rows if r['ver'] == 1 and r['role'] == 'keypath']
print('P2TR key-path entries:', [r['i'] for r in v1key])
v1c2annex = [r for r in rows if r['ver'] == 1 and r['leaf'] == 0xc2 and r['annex'] is not None]
print('P2TR leaf-0xc2 annex entries:', [(r['i'], len(r['annex'])) for r in v1c2annex])
