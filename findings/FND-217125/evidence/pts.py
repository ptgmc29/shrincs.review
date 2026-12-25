# P-521 helper: points with small-integer x; P = Q * inv(2j+1) mod n puts Q at ecmult_const table entry j.
import sys
p=2**521-1
n=int('01FF'+'FFFFFFFF'*7+'FFFFFFFA'+'51868783BF2F966B7FCC0148F709A5D03BB5C9B8899C47AEBB6FB71E91386409',16)
b=int('0051953EB9618E1C9A1F929A21A0B68540EEA2DA725B99B315F3B8B489918EF109E156193951EC7E937B1652C0BD3BB1BF073573DF883D2C34F1EF451FD46B503F00',16)
Gx=int('00C6858E06B70404E9CD9E3ECB662395B4429C648139053FB521F828AF606B4D3DBAA14B5E77EFE75928FE1DC127A2FFA8DE3348B3C1856A429BF97E7E31C2E5BD66',16)
Gy=int('011839296A789A3BC0045C8A5FB42C7D1BD998F54449579B446817AFBD17273E662C97EE72995EF42640C550B9013FAD0761353C7086A272C24088BE94769FD16650',16)
assert (Gy*Gy-(Gx**3-3*Gx+b))%p==0
def add(P,Q):
    if P is None: return Q
    if Q is None: return P
    (x1,y1),(x2,y2)=P,Q
    if x1==x2 and (y1+y2)%p==0: return None
    l=((3*x1*x1-3)*pow(2*y1,-1,p) if P==Q else (y2-y1)*pow(x2-x1,-1,p))%p
    x3=(l*l-x1-x2)%p; return (x3,(l*(x1-x3)-y1)%p)
def mul(k,P):
    R=None
    for bit in bin(k)[2:]:
        R=add(R,R)
        if bit=='1': R=add(R,P)
    return R
assert mul(n,(Gx,Gy)) is None
def lift(x):
    r=(x**3-3*x+b)%p; y=pow(r,(p+1)//4,p)
    return (x,y) if y*y%p==r else None
def small_x_points(lim=100):
    return [q for q in (lift(x) for x in range(1,lim)) if q]
def tobytes(P): return P[0].to_bytes(66,'big')+P[1].to_bytes(66,'big')
if __name__=='__main__':
    qs=small_x_points(30); print('small-x points: x =',[q[0] for q in qs])
    Q=qs[0]
    for j in (0,5):
        P=mul(pow(2*j+1,-1,n),Q); assert mul(2*j+1,P)==Q
        print('entry',j,'P =',tobytes(P).hex())
