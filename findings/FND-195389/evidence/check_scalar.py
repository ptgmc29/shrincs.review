# Independent check of rk_scalar output: identifies the secret value in each timed MUL operand and shows the
# modelled Rocket MUL cycles of p521_scalar_mul are 576 + 9*lat(word8) (+ rare extra for words < 2^48),
# i.e. they reveal bit 520 of the secret operand on every call.
import sys,re
N=0x1fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409  # P521_SC_N, src/curves/secp521r1.h:62
def lat(x):
    for c in range(1,7):
        if x>>(8*c)==0: return c+1
    return 8
def cyc(v): return sum(9*lat((v>>(64*i))&(2**64-1)) for i in range(9))
L=open(sys.argv[1]).read().split('\n')
st={'ecdsa_d':[0,0],'ecdsa_n':[0,0],'schnorr_d':[0,0]}
cls={'clang_d':{0:set(),1:set()},'clang_n':{0:set(),1:set()},'gcc_kinv':{0:set(),1:set()}}
i=0; nsig=0
while i<len(L):
    if L[i].startswith('ECDSA'):
        d=int(L[i+1][2:],16); m=int(L[i+2][2:],16)
        muls=[]; j=i+3
        while L[j].startswith('MUL'):
            g=re.match(r'MUL clang=(\d+) gcc=(\d+) a=(\w+) b=(\w+)',L[j]); muls.append(tuple(int(g.group(k)) for k in (1,2))+(int(g.group(3),16),int(g.group(4),16))); j+=1
        sig=bytes.fromhex(L[j][4:]); r=int.from_bytes(sig[:66],'big'); s=int.from_bytes(sig[66:],'big')
        (c1,g1,a1,b1),(c2,g2,a2,b2)=muls[0],muls[1]
        n=(r*d+m)%N
        ok1 = (a1==r and b1==d and c1==cyc(d)); st['ecdsa_d'][ok1]+=1
        ok2 = (a2*n%N in (s,N-s) and b2==n and c2==cyc(n) and g2==cyc(a2)); st['ecdsa_n'][ok2]+=1
        cls['clang_d'][d>>520].add(c1); cls['clang_n'][n>>520].add(c2); cls['gcc_kinv'][a2>>520].add(g2)
        nsig+=1; i=j+1; continue
    if L[i].startswith('SCHNORR'):
        g=re.match(r'MUL clang=(\d+) gcc=(\d+) a=(\w+) b=(\w+)',L[i+1]); b=int(g.group(4),16)
        st['schnorr_d'][b==d and int(g.group(1))==cyc(d)]+=1
    i+=1
print("signatures:",nsig)
for k,v in st.items(): print("%-10s operand identified and cycles match model: %d ok, %d mismatch"%(k,v[1],v[0]))
for k,v in cls.items(): print("%-9s cycles seen when bit520=0: %s   when bit520=1: %s"%(k,sorted(v[0]),sorted(v[1])))
