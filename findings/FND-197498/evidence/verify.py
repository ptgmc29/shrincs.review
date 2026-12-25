import sys
P=2**521-1
N=int("01FF"+"F"*56+"FFFFFFFA"+"51868783BF2F966B7FCC0148F709A5D03BB5C9B8899C47AEBB6FB71E91386409",16)
Gx=int("00C6858E06B70404E9CD9E3ECB662395B4429C648139053FB521F828AF606B4D3DBAA14B5E77EFE75928FE1DC127A2FFA8DE3348B3C1856A429BF97E7E31C2E5BD66",16)
Gy=int("011839296A789A3BC0045C8A5FB42C7D1BD998F54449579B446817AFBD17273E662C97EE72995EF42640C550B9013FAD0761353C7086A272C24088BE94769FD16650",16)
def add(p,q):
    if p is None: return q
    if q is None: return p
    if p[0]==q[0] and (p[1]+q[1])%P==0: return None
    l=((3*p[0]*p[0]-3)*pow(2*p[1],-1,P) if p==q else (q[1]-p[1])*pow(q[0]-p[0],-1,P))%P
    x=(l*l-p[0]-q[0])%P; return (x,(l*(p[0]-x)-p[1])%P)
def mul(k,p):
    r=None
    while k:
        if k&1: r=add(r,p)
        p=add(p,p); k>>=1
    return r
ok=bad=0
for line in open(sys.argv[1]):
    f=line.split(); op=f[0]; a=int(f[2] if False else 0)
ins=[l.split() for l in open(sys.argv[2])]
outs=[l.split() for l in open(sys.argv[1])]
for i,o in zip(ins,outs):
    op=i[0]; a=int(i[1],16); b=int(i[2],16) if len(i)>2 else a
    out=[x for x in o if x.startswith('out=')][0][4:]
    if op=='g': X,Y=mul(a,(Gx,Gy)); exp='04'+X.to_bytes(66,'big').hex()+Y.to_bytes(66,'big').hex()
    elif op=='s': exp=(a*b%N).to_bytes(66,'big').hex()
    elif op=='i': exp=pow(a,-1,N).to_bytes(66,'big').hex()
    elif op=='m': exp=(a*b%P).to_bytes(66,'big').hex()
    elif op=='q': exp=(a*a%P).to_bytes(66,'big').hex()
    if out==exp: ok+=1
    else: bad+=1; print('MISMATCH',op,i[1][:16])
print('results correct:',ok,'mismatches:',bad)
