# Own scan: every script-path spend in the given vector files; for leaf version 0xc2 report
# failing entries (error, items) and any entry whose error names a Schnorr/BIP340 signature failure.
import json, sys, ast, collections
def L(x): return ast.literal_eval(x) if isinstance(x, str) and x[:1] in '[{' else x
def pushes(s):
    i=0; out=[]
    while i < len(s):
        o=s[i]; i+=1
        if 1<=o<=75: out.append(s[i:i+o]); i+=o
        elif o==76: n=s[i]; out.append(s[i+1:i+1+n]); i+=1+n
        elif o==77: n=int.from_bytes(s[i:i+2],'little'); out.append(s[i+2:i+2+n]); i+=2+n
        elif o==78: n=int.from_bytes(s[i:i+4],'little'); out.append(s[i+4:i+4+n]); i+=4+n
    return out
for f in sys.argv[1:]:
    data=json.load(open(f)); errs=collections.Counter(); c2=0; schnorr_any=[]
    for k,e in enumerate(data):
        e={kk:L(v) for kk,v in e.items()}
        w=[bytes.fromhex(h) for h in (e.get('success') or e.get('failure'))['witness']]
        idx=int(e['index']); spk=bytes.fromhex(e['prevouts'][idx])[9:]  # skip 8-byte amount + 1-byte len
        if 'Schnorr' in e.get('error','') or 'chnorr' in e.get('error',''): schnorr_any.append((k,spk[:1].hex(),e['comment'][:60],e['error']))
        ann = len(w)>=2 and w[-1][:1]==b'\x50'
        if ann: w=w[:-1]
        if len(w)<2 or not w[-1] or spk[:1] not in (b'\x51',b'\x52'): continue
        if w[-1][0]&0xfe != 0xc2: continue
        c2+=1
        keys=sorted({len(p) for p in pushes(w[-2]) if len(p) in (32,48,66)})
        items=[len(x) for x in w[:-2]]
        if 'failure' in e:
            errs[e['error']]+=1
            sig64=[n for n in items if n in (64,65)]
            if 32 in keys or sig64:
                print(f"{f.split('/')[-1]} #{k} v{spk[0]-0x50} keys{keys} items{items} | {e['comment'][:80]} | {e['error']}")
    print(f, 'entries',len(data),'0xc2 spends',c2, 'errors on 0xc2 failures:',dict(errs))
    print('  all entries with a Schnorr error (spk version byte, comment, error):')
    for s in schnorr_any: print('   ',s)
