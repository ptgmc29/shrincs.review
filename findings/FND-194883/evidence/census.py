import json, sys, re
# Census of the pinned PR 7 test sources for the v0-first / P2MR-second shape.
# Usage: census.py <dir with feature_p2mr.py feature_tapscript_c2.py feature_p521_tapscript.py pq_script_assets.json>
d = sys.argv[1]
def prevtype(hexstr):
    b = bytes.fromhex(hexstr); i = 8; l = b[i]
    if l < 0xfd: sl = l; i += 1
    elif l == 0xfd: sl = int.from_bytes(b[i+1:i+3], 'little'); i += 3
    else: sl = int.from_bytes(b[i+1:i+5], 'little'); i += 5
    s = b[i:i+sl]
    if len(s) >= 2 and s[0] == 0x00: return 'witness-v0'
    if len(s) >= 2 and s[0] == 0x51 and s[1] == 0x20: return 'OP_1/P2TR'
    if len(s) >= 2 and s[0] == 0x52 and s[1] == 0x20: return 'OP_2/P2MR'
    return s[:4].hex()
data = json.load(open(d + '/pq_script_assets.json'))
multi = []
v0 = 0; p2mr = 0; p2mr_multi = 0
for e in data:
    types = [prevtype(p) for p in e['prevouts']]
    if any(t == 'witness-v0' for t in types): v0 += 1
    if any(t == 'OP_2/P2MR' for t in types):
        p2mr += 1
        if len(types) > 1: p2mr_multi += 1
    if len(types) > 1: multi.append((types, 'success' if 'success' in e else 'failure', e.get('comment')))
print(f"pq_script_assets.json: {len(data)} entries, {len(multi)} multi-input, {v0} with any witness v0 prevout, {p2mr} with a P2MR prevout, {p2mr_multi} multi-input among P2MR entries")
for m in multi: print(' multi:', m)
for name in ('feature_tapscript_c2.py', 'feature_p521_tapscript.py', 'feature_p2mr.py'):
    src = open(d + '/' + name).read()
    vins = re.findall(r'\.vin = \[([^\]]*)\]', src)
    print(f"{name}: vin constructions = {[v.count('CTxIn') for v in vins]}")
