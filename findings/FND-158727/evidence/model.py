import sys
P = (1<<521) - 1
B = 0x0051953eb9618e1c9a1f929a21a0b68540eea2da725b99b315f3b8b489918ef109e156193951ec7e937b1652c0bd3bb1bf073573df883d2c34f1ef451fd46b503f00
Gx = 0x00c6858e06b70404e9cd9e3ecb662395b4429c648139053fb521f828af606b4d3dbaa14b5e77efe75928fe1dc127a2ffa8de3348b3c1856a429bf97e7e31c2e5bd66
Gy = 0x011839296a789a3bc0045c8a5fb42c7d1bd998f54449579b446817afbd17273e662c97ee72995ef42640c550b9013fad0761353c7086a272c24088be94769fd16650

def rhs(x): return (pow(x,3,P) - 3*x + B) % P
def inv(a): return pow(a, P-2, P)
def add(p1,p2):
    x1,y1=p1; x2,y2=p2
    if x1==x2 and (y1+y2)%P==0: return None
    lam=((3*x1*x1-3)*inv(2*y1) if p1==p2 else (y2-y1)*inv(x2-x1))%P
    x3=(lam*lam-x1-x2)%P; y3=(lam*(x1-x3)-y1)%P
    return (x3,y3)
def mulG(k):
    r=None; base=(Gx,Gy)
    while k:
        if k&1: r=base if r is None else add(r,base)
        base=add(base,base); k>>=1
    return r
def key_bytes(x,y): return x.to_bytes(66,'big')+y.to_bytes(66,'big')
def load_ok(data):
    if len(data)!=132: return False
    x=int.from_bytes(data[:66],'big'); y=int.from_bytes(data[66:],'big')
    return x<P and y<P and y!=0 and (y*y-rhs(x))%P==0
def serialize_packed(data):
    if not load_ok(data): return bytes(66)
    x=int.from_bytes(data[:66],'big'); y=int.from_bytes(data[66:],'big')
    out=bytearray(x.to_bytes(66,'big'))
    if y&1: out[0]|=0x80
    return bytes(out)
def cmp_keys(da,db):
    sa=serialize_packed(da); sb=serialize_packed(db)
    return (sa>sb)-(sa<sb)

A_addr=0x00007f0000000100; B_addr=0x00007f0000000200; K_addr=0x00007f0000000300; D_addr=0x00007f0000000400
keys={}
for addr,k in ((A_addr,1),(B_addr,2),(D_addr,3)):
    x,y=mulG(k); keys[addr]=key_bytes(x,y)
# K x from the search (print match); verify prefix equals pointers of initial perm [D,B,K,A]
Kx=int('00040000007f000000020000007f000000030000007f000000010000007f000002a6fd0bd1cb4a861de3ed2d144ceb669d858968dfde9e047a8bdf3ef0e40bad0780',16)
Ky=int('00cb874fe3dd1d2711d763746c4eb26244c21724d7009d6d000550d4bbd73fc459c918dc464547d475c3b7e76eb1658e63f4525993d22899a296a05386cef13f27a9',16)
Kdata=key_bytes(Kx,Ky)
keys[K_addr]=Kdata
init_perm=[D_addr,B_addr,K_addr,A_addr]
pref=b''.join(a.to_bytes(8,'little') for a in init_perm)
print('prefix matches K x top 32 bytes:', Kdata[:32]==pref)
print('K valid initially:', load_ok(Kdata))
print('A/B/D valid:', [load_ok(keys[a]) for a in (A_addr,B_addr,D_addr)])
print('initial array:', [hex(a) for a in init_perm])
print('initial K x:', Kx.to_bytes(66,'big').hex())
print('initial K y:', Ky.to_bytes(66,'big').hex())
for a,k in ((A_addr,1),(B_addr,2),(D_addr,3)):
    print('key',hex(a),'serial',serialize_packed(keys[a]).hex())
orig_sorted=sorted([A_addr,B_addr,D_addr,K_addr], key=lambda a: serialize_packed(keys[a]))
print('sorted-by-initial-keys order:', [hex(a) for a in orig_sorted])

arr=list(init_perm)
def cur(addr):
    if addr==K_addr:
        p=b''.join(x.to_bytes(8,'little') for x in arr)
        return p+Kdata[len(p):]
    return keys[addr]
swaps=[]
def cmps(i,j): return cmp_keys(cur(arr[i]),cur(arr[j]))
def sw(i,j):
    arr[i],arr[j]=arr[j],arr[i]
    swaps.append((i,j))
    print('swap(%d,%d) -> array %s ; K valid after: %s' % (i,j,[hex(a) for a in arr],load_ok(cur(K_addr))))
def hd(i,hs):
    while i<hs//2:
        c2=2*i+2; c1=2*i+1
        if c2<hs and 0<=cmps(c2,c1):
            if 0<cmps(c2,i): sw(i,c2); i=c2
            else: return
        elif c1<hs and 0<cmps(c1,i):
            sw(i,c1); i=c1
        else: return
def hs(count):
    for ii in range(count//2,0,-1): hd(ii-1,count)
    for ii in range(count,1,-1): sw(0,ii-1); hd(0,ii-1)
hs(4)
print('final array:', [hex(a) for a in arr])
print('final order equals sorted-by-original-keys:', arr==orig_sorted)
print('final K valid:', load_ok(cur(K_addr)), '; final K serial:', serialize_packed(cur(K_addr)).hex())
print('final K differs from initial:', cur(K_addr)!=Kdata)
print('final array sorted by original serials:', all(serialize_packed(keys[arr[i]])<=serialize_packed(keys[arr[i+1]]) for i in range(3)))
