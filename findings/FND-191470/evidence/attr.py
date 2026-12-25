import re,subprocess,sys,bisect,collections
elf=sys.argv[1]; t=sys.stdin.read()
pairs=[(int(a),int(b)) for a,b in re.findall(r'@(\d+):(\d+)',t)]
syms=[]
for l in subprocess.run(['sparc64-linux-gnu-nm','-n',elf],capture_output=True,text=True).stdout.split('\n'):
    p=l.split()
    if len(p)==3 and p[1] in 'tT': syms.append((int(p[0],16),p[2]))
addrs=[s[0] for s in syms]; c=collections.Counter()
for pc,n in pairs: c[syms[bisect.bisect(addrs,pc)-1][1]]+=n
tot=int(re.search(r'umul_short=(\d+)',t).group(1))
print(dict(c.most_common()), 'via __muldi3', sum(c.values()), 'direct .umul', tot-sum(c.values()))
