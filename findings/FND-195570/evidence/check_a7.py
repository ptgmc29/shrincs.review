# Independent check of a7_scalar output (ARM7TDMI model). Identifies the secret operand of each timed
# p521_mul_acc call from public signature data and the key, then shows the modelled m-cycles split on the
# top bit of the 9-bit top word of that secret (bit 520 of a scalar, bit 1041 of a product).
import sys,re
w=[0xbb6fb71e91386409,0x3bb5c9b8899c47ae,0x7fcc0148f709a5d0,0x51868783bf2f966b,0xfffffffffffffffa,0xffffffffffffffff,0xffffffffffffffff,0xffffffffffffffff,0x1ff]
N=sum(x<<(64*i) for i,x in enumerate(w))
def m7(x):
    for k,t in ((1,8),(2,16),(3,24)):
        if x>>t==0: return k
    return 4
def words(v,n): return [(v>>(64*i))&(2**64-1) for i in range(n)]
def model(a,an,b,bn):
    A=words(a,an); B=words(b,bn); cl=gc=0
    for x in A:
        for y in B:
            al,ah,bl,bh=x&0xffffffff,x>>32,y&0xffffffff,y>>32
            cl+=m7(al)+2*m7(ah)+m7(al); gc+=m7(bl)+m7(al)+m7(bl)+m7(bh)
    return cl,gc
def top_bit_class(v,n): return (words(v,n)[n-1] & 0xffffffff)>>8   # 0 or 1: is the top word >= 2^8
L=open(sys.argv[1]).read().split('\n')
rows=[]; i=0; bad=0; nsig=0
def acc(l):
    g=re.match(r'ACC an=(\d+) bn=(\d+) clang=(\d+) gcc=(\d+) a=(\w+) b=(\w+)',l)
    return [int(g.group(k)) for k in (1,2,3,4)]+[int(g.group(5),16),int(g.group(6),16)]
stats={}
def put(name,secret_word_bit,delta):
    stats.setdefault(name,{0:[],1:[]})[secret_word_bit].append(delta)
while i<len(L):
    if L[i].startswith('ECDSA'):
        d=int(L[i+1][2:],16); m=int(L[i+2][2:],16); C=[acc(L[i+3+k]) for k in range(6)]
        sig=bytes.fromhex(L[i+9][4:]); r=int.from_bytes(sig[:66],'big'); s=int.from_bytes(sig[66:],'big')
        n=(r*d+m)%N
        for c in C:
            if model(c[4],c[0],c[5],c[1])!=(c[2],c[3]): bad+=1
        an,bn,cl,gc,a,b=C[0]; assert a==r and b==d
        # gcc: Rs includes b_lo -> bit 520 of d. delta = gcc cycles minus the part from b[0..7]
        put('gcc  ECDSA r*d  (secret b = d, bit 520)', d>>520, gc-model(a,9,b&((1<<512)-1),8)[1])
        an,bn,cl,gc,a,b=C[1]; assert a==(r*d)>>521
        put('clang ECDSA r*d reduction (a = (r*d)>>521, bit 1041 of r*d)', (r*d)>>1041, cl-model(a&((1<<512)-1),8,b,5)[0])
        an,bn,cl,gc,a,b=C[3]; assert b==n and (a*b)%N in (s,N-s)
        put('clang ECDSA k^-1*n (secret a = k^-1, bit 520)', a>>520, cl-model(a&((1<<512)-1),8,b,9)[0])
        put('gcc  ECDSA k^-1*n (secret b = r*d+m mod n, bit 520)', b>>520, gc-model(a,9,b&((1<<512)-1),8)[1])
        nsig+=1; i+=10; continue
    if L[i].startswith('SCHNORR'):
        C=[acc(L[i+1+k]) for k in range(3)]
        an,bn,cl,gc,a,b=C[0]; e=a; assert b==d
        put('gcc  Schnorr e*d (secret b = d, bit 520)', d>>520, gc-model(a,9,b&((1<<512)-1),8)[1])
        an,bn,cl,gc,a,b=C[1]; assert a==(e*d)>>521
        put('clang Schnorr e*d reduction (a = (e*d)>>521, bit 1041 of e*d, e public)', (e*d)>>1041, cl-model(a&((1<<512)-1),8,b,5)[0])
        for c in C:
            if model(c[4],c[0],c[5],c[1])!=(c[2],c[3]): bad+=1
    i+=1
print("signatures:",nsig,"| logged cycles that differ from the model:",bad,"| all operand identities asserted")
print("cycles contributed by the top word, by the secret bit (should be two disjoint single values):")
for k,v in stats.items(): print("  %-75s bit=0: %s  bit=1: %s  (n=%d/%d)"%(k,sorted(set(v[0])),sorted(set(v[1])),len(v[0]),len(v[1])))
