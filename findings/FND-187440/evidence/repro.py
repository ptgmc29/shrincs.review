#!/usr/bin/env python3
"""Clean-state reproduction for FND-187440 (operator note 6.7 step 1).

Re-downloads the two pinned vector files from the pinned upstream commits into
a fresh directory, re-computes their git blob oids, and produces the boundary
and push census quoted in the finding. No contributor code is executed.
"""
import json, hashlib, os, sys, urllib.request

OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/repro-187440'
os.makedirs(OUT, exist_ok=True)

SRC = [
    ('test-vectors.json', 'bips', '621d3bb8e3ccf8643a1313177a997361cb538d52',
     'bip-tapscript-c2/test-vectors.json', '0a57e3e2c891f327d31691cf13b0a9de43875a3f'),
    ('pq_script_assets.json', 'bitcoin', 'b469e9c9409301429f46a1fbeda005df702e7ca0',
     'src/test/data/pq_script_assets.json', 'bbd10b27dfb115ee1d99ebb7a78e48ca36281e44'),
]

def git_blob_oid(data: bytes) -> str:
    h = hashlib.sha1()
    h.update(b'blob %d\x00' % len(data))
    h.update(data)
    return h.hexdigest()

files = {}
for name, repo, commit, path, oid in SRC:
    url = f'https://raw.githubusercontent.com/bitcoin-hashstone/{repo}/{commit}/{path}'
    req = urllib.request.Request(url, headers={'User-Agent': 'shrincs-review-repro'})
    data = urllib.request.urlopen(req, timeout=120).read()
    got = git_blob_oid(data)
    dst = os.path.join(OUT, name)
    open(dst, 'wb').write(data)
    files[name] = json.loads(data)
    status = 'OK' if got == oid else f'MISMATCH got {got}'
    print(f'{repo} {commit[:8]} {path} -> blob {got[:8]}.. expect {oid[:8]}.. [{status}]')
    assert got == oid, f'blob mismatch for {name}'

def row_of(e):
    return e['success'] if 'success' in e else e['failure']

def sizes(e):
    w = row_of(e)['witness']
    return sorted({len(x)//2 for x in w})

def group(e):
    return e['comment'].split(':', 1)[0]

def script_pushes(e):
    """Decode witness[-2] as a script; return list of push sizes."""
    w = row_of(e)['witness']
    if len(w) < 2:
        return []          # no script item in the witness
    s = bytes.fromhex(w[-2])
    out, i = [], 0
    while i < len(s):
        op = s[i]; i += 1
        if op == 0:
            out.append(0)
        elif op <= 75:
            if i + op > len(s):
                out.append(-1); break
            out.append(op); i += op          # skip the pushed payload
        elif op <= 78:
            width = 1 << (op - 76)
            if i + width > len(s):
                out.append(-1); break
            n = int.from_bytes(s[i:i+width], 'little'); i += width
            if i + n > len(s):
                out.append(-1); break
            out.append(n); i += n            # skip the pushed payload
        # opcodes > 0x4e are not pushes
    return out

def max_push(e):
    p = script_pushes(e)
    return max(p) if p else 0

os.makedirs(OUT, exist_ok=True)
LO, HI = 5000, 7000
for name, rows in files.items():
    print(f'\n== {name}: {len(rows)} rows ==')
    pushes = [(i, max_push(e), group(e)) for i, e in enumerate(rows)
              if max_push(e) >= 500]
    print(f'rows with a script push >= 500 B: {len(pushes)}')
    for i, m, g in pushes:
        print(f'  [{i:3d}] {g:16s} max push {m}')
    p2mr = [(i, e, max_push(e)) for i, e in enumerate(rows)
            if group(e).startswith('p2mr')]
    print(f'p2mr/ rows: {len(p2mr)}; script push sizes present: '
          f'{sorted({m for _,_,m in p2mr})}')
    print(f'p2mr/ rows with witness items in [{LO},{HI}]:')
    for i, e, m in p2mr:
        z = [x for x in sizes(e) if LO <= x <= HI]
        if z:
            print(f"  [{i:3d}] {e['comment'][:60]}: items {z} max push {m} "
                  f"{'FAIL' if 'failure' in e else 'OK'}")
    print('rows with witness items or pushes at 5777/5778/6000/6001:')
    for i, e in enumerate(rows):
        z = sizes(e); m = max_push(e)
        hot = [x for x in z if x in (5777, 5778, 6000, 6001)] + [m] * (m in (6000, 6001))
        if hot:
            v = 'FAIL' if 'failure' in e else 'OK'
            print(f"  [{i:3d}] {group(e):8s} {v}  items:{[x for x in z if x in (5777,5778,6000,6001)]} maxpush:{m}")

# cross-file identity
def fp(e):
    r = row_of(e)
    return hashlib.sha256(json.dumps(
        [e['tx'], e.get('prevouts'), e.get('index'), r.get('scriptSig'),
         r.get('witness'), e.get('flags'), e.get('requires'),
         r.get('error')], sort_keys=True).encode()).hexdigest()[:16]

tv, pq = files['test-vectors.json'], files['pq_script_assets.json']
n = min(len(tv), len(pq))
k = next((i for i in range(n) if fp(tv[i]) != fp(pq[i])), n)
print(f'\nidentical prefix rows at the same index: {k} (rows 0..{k-1})')
tvf = {fp(e) for e in tv}; pqf = {fp(e) for e in pq}
print(f'shared rows by content: {len(tvf & pqf)}; test-vectors only: {len(tvf-pqf)}; pq only: {len(pqf-tvf)}')
mism = [(i, tv[i]['comment'], pq[i]['comment']) for i in range(n)
        if fp(tv[i]) == fp(pq[i]) and ('success' in tv[i]) != ('success' in pq[i])]
print(f'same content, opposite verdict: {len(mism)}')
