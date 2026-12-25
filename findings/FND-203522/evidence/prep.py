import re,sys
src,dst=sys.argv[1],sys.argv[2]
L=open(src).read().split('\n'); files={}
for l in L:
    m=re.match(r'\s*\.file\s+(\d+)\s+"([^"]+)"(?:\s+"([^"]+)")?',l)
    if m: files[m.group(1)]=(m.group(3) or m.group(2))
fm={k for k,v in files.items() if v.endswith('secp521r1_field_mul.h')}
out=[];cur=None;n=0
for l in L:
    m=re.match(r'\s*\.loc\s+(\d+)\s+(\d+)',l)
    if m: cur=(m.group(1),int(m.group(2)))
    if re.match(r'\s*[us]m(ull|lal)\w*\s',l) and cur and cur[0] in fm:
        out.append(f'.globl XSH_{n}_L{cur[1]}\nXSH_{n}_L{cur[1]}:'); n+=1
    out.append(l)
open(dst,'w').write('\n'.join(out)); print('hooks',n,'fileids',fm)
