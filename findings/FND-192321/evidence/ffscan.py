import json,sys
# list every witness item that starts with 0xff, with leaf version and length, in every entry/side
for f in sys.argv[1:]:
    d=json.load(open(f)); tot=0; hits=[]
    for k,e in enumerate(d):
        for side in ('success','failure'):
            if side not in e: continue
            w=[bytes.fromhex(x) for x in e[side]['witness']]; tot+=len(w)
            ann = len(w)>=2 and w[-1][:1]==b'\x50'
            ww=w[:-1] if ann else w
            lv=hex(ww[-1][0]&0xfe) if len(ww)>=2 and ww[-1] and len(ww[-1])%32==1 else 'keypath'
            for i,x in enumerate(w):
                if x[:1]==b'\xff': hits.append((k,side,i,len(x),lv,e['comment'][:70]))
    print(f,'entries',len(d),'items',tot,'ff-led',len(hits))
    for h in hits:
        if h[3] not in (5777,5778): print('  NON-SHRINCS-LEN',h)
    print('  ff-led by (len,leaf):',sorted({(h[3],h[4]) for h in hits}))
