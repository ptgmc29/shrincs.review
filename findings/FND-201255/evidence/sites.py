import re,sys
for f in sys.argv[1:]:
    fn=None; regs={}; cnt={}
    for line in open(f):
        m=re.match(r'^(_[A-Za-z0-9_.]+):',line)
        if m: fn=m.group(1); regs={}; continue
        m=re.search(r'move\.d (___muldi3|___Mul),(\$r\d+)',line)
        if m: regs[m.group(2)]=m.group(1); continue
        m=re.search(r'\b(jsr|bsr|bal|Jsr|jump)\s+(\S+)',line,re.I)
        if m:
            t=m.group(2); t=regs.get(t,t)
            if t in('___muldi3','___Mul'): cnt[(fn,t)]=cnt.get((fn,t),0)+1
    print('==',f)
    for (fn,t),c in sorted(cnt.items()): print(f'  {fn} {t} {c}')
