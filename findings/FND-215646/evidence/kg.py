import emu, random, sys, time
e=emu.Emu(sys.argv[1]); rnd=random.Random(int(sys.argv[3])); cnt=int(sys.argv[2])
P=emu.P; N=emu.N
# P-521 generator
Gx=0x00C6858E06B70404E9CD9E3ECB662395B4429C648139053FB521F828AF606B4D3DBAA14B5E77EFE75928FE1DC127A2FFA8DE3348B3C1856A429BF97E7E31C2E5BD66
Gy=0x011839296A789A3BC0045C8A5FB42C7D1BD998F54449579B446817AFBD17273E662C97EE72995EF42640C550B9013FAD0761353C7086A272C24088BE94769FD16650
a=-3
def add(Pt,Q):
    if Pt is None: return Q
    if Q is None: return Pt
    (x1,y1),(x2,y2)=Pt,Q
    if x1==x2 and (y1+y2)%P==0: return None
    l=((3*x1*x1+a)*pow(2*y1,-1,P) if Pt==Q else (y2-y1)*pow(x2-x1,-1,P))%P
    x3=(l*l-x1-x2)%P; return (x3,(l*(x1-x3)-y1)%P)
def mul(k,Pt):
    R=None
    while k:
        if k&1: R=add(R,Pt)
        Pt=add(Pt,Pt); k>>=1
    return R
res=[]
for i in range(cnt):
    k=rnd.randrange(1,N)
    t=time.time(); out,n,sp,cyc=e.run(0,k)
    o=bytes(e.uc.mem_read(e.sym['out_buf'],200))
    X,Y=mul(k,(Gx,Gy)); exp=b'\x04'+X.to_bytes(66,'big')+Y.to_bytes(66,'big')
    assert o[199]==1 and o[:133]==exp, 'mismatch'
    res.append(sp); print(i, hex(k)[:14], 'MULs',n,'split',sp,'nosplit',n-sp,'stall cycles',3*sp,'%.1fs'%(time.time()-t), flush=True)
print('keys',cnt,'MULs/key',n,'split min/max',min(res),max(res),'distinct',len(set(res)))
