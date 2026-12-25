import os,sys,statistics as st,time
sys.path.insert(0,'.'); from emu import Run
n=0x01FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFA51868783BF2F966B7FCC0148F709A5D03BB5C9B8899C47AEBB6FB71E91386409
p=2**521-1; a=p-3; b=0x0051953EB9618E1C9A1F929A21A0B68540EEA2DA725B99B315F3B8B489918EF109E156193951EC7E937B1652C0BD3BB1BF073573DF883D2C34F1EF451FD46B503F00
Gx=0x00C6858E06B70404E9CD9E3ECB662395B4429C648139053FB521F828AF606B4D3DBAA14B5E77EFE75928FE1DC127A2FFA8DE3348B3C1856A429BF97E7E31C2E5BD66
Gy=0x011839296A789A3BC0045C8A5FB42C7D1BD998F54449579B446817AFBD17273E662C97EE72995EF42640C550B9013FAD0761353C7086A272C24088BE94769FD16650
def add(P,Q):
    if P is None: return Q
    if Q is None: return P
    if P[0]==Q[0] and (P[1]+Q[1])%p==0: return None
    l=(3*P[0]*P[0]+a)*pow(2*P[1],-1,p)%p if P==Q else (Q[1]-P[1])*pow(Q[0]-P[0],-1,p)%p
    x=(l*l-P[0]-Q[0])%p; return (x,(l*(P[0]-x)-P[1])%p)
def mul(k,P):
    R=None
    while k:
        if k&1: R=add(R,P)
        P=add(P,P); k>>=1
    return R
fs=[]; r=Run(); cs=[]; ok=0; t=time.time(); per=None
N=int(sys.argv[1]) if len(sys.argv)>1 else 30
for i in range(N):
    k=int.from_bytes(os.urandom(66),'big')%n
    c,cnt,out,pp=r.go(2,k.to_bytes(66,'big'),per=True)
    per=pp; fs.append(sum(v for kk,v in pp.items() if not kk.startswith("p521_modinv32")))
    ok+=(int.from_bytes(out[:66],'big'),int.from_bytes(out[66:],'big'))==mul(k,(Gx,Gy)); cs.append(c)
print('ecmult_gen k*G (default context, fixed blinding) %d random secret k: correct %d/%d, MULs %d, modelled MUL cycles min %d max %d spread %d sd %.0f distinct %d'%(N,ok,N,cnt,min(cs),max(cs),max(cs)-min(cs),st.pstdev(cs),len(set(cs))))
k=int.from_bytes(os.urandom(66),'big')%n
print('same k twice:',r.go(2,k.to_bytes(66,'big'))[0],r.go(2,k.to_bytes(66,'big'))[0])
print('constant-latency MUL (data_ind_timing=1, 33 cycles each) would be',33*cnt)
print('per-function MUL cycles for one k (the last of the 40):',sorted(per.items(),key=lambda x:-x[1])[:8])
print('elapsed %.0fs'%(time.time()-t))
print('excluding modinv32 (already filed FND-196267): field/group MUL cycles min %d max %d spread %d sd %.0f'%(min(fs),max(fs),max(fs)-min(fs),st.pstdev(fs)))
