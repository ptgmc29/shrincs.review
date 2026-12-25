import hashlib
R=136
def keccak(s): # use hashlib to permute: emulate via padding trick is impossible; implement f1600
    RC=[0x0000000000000001,0x0000000000008082,0x800000000000808a,0x8000000080008000,0x000000000000808b,0x0000000080000001,0x8000000080008081,0x8000000000008009,0x000000000000008a,0x0000000000000088,0x0000000080008009,0x000000008000000a,0x000000008000808b,0x800000000000008b,0x8000000000008089,0x8000000000008003,0x8000000000008002,0x8000000000000080,0x000000000000800a,0x800000008000000a,0x8000000080008081,0x8000000000008080,0x0000000080000001,0x8000000080008008]
    rot=[1,3,6,10,15,21,28,36,45,55,2,14,27,41,56,8,25,43,62,18,39,61,20,44]
    pi=[10,7,11,17,18,3,5,16,8,21,24,4,15,23,19,13,12,2,20,14,22,9,6,1]
    M=(1<<64)-1
    r=lambda x,n:((x<<n)|(x>>(64-n)))&M
    for rd in range(24):
        bc=[s[i]^s[i+5]^s[i+10]^s[i+15]^s[i+20] for i in range(5)]
        for i in range(5):
            t=bc[(i+4)%5]^r(bc[(i+1)%5],1)
            for j in range(0,25,5): s[j+i]^=t
        t=s[1]
        for i in range(24):
            j=pi[i]; b=s[j]; s[j]=r(t,rot[i]); t=b
        for j in range(0,25,5):
            bc=s[j:j+5]
            for i in range(5): s[j+i]^=(~bc[(i+1)%5])&bc[(i+2)%5]&M
        s[0]^=RC[rd]
class Sp:
    def __init__(s,mut=None): s.s=[0]*25; s.pos=0; s.mut=mut
    def write(s,d):
        for b in d:
            s.s[s.pos>>3]^=b<<((s.pos&7)*8); s.pos+=1
            if s.mut!='lazy' and s.pos==R: keccak(s.s); s.pos=0
            elif s.mut=='lazy' and s.pos>R: pass
    def fin(s):
        if s.mut=='noreset':  # permutes at 136 but keeps pos=136 -> pad lands in capacity lane
            pass
        s.s[s.pos>>3]^=0x1f<<((s.pos&7)*8)
        s.s[(R-1)>>3]^=0x80<<(((R-1)&7)*8)
        keccak(s.s); s.pos=0
    def sq(s,n):
        out=bytearray()
        while len(out)<n:
            for i in range(R):
                out.append((s.s[i>>3]>>((i&7)*8))&0xff)
            if len(out)<n: keccak(s.s)
        return bytes(out[:n])
def be64(n): return n.to_bytes(8,'big')
def fr(x): return be64(len(x))+x
def chal_input(msglen,msg):
    return fr(b'libp521/v4')+fr(b'SHAKE256')+fr(b'schnorr/challenge')+be64(66)+fr(bytes(66))+fr(bytes(range(66)))+fr(msg)
bad=[];align=[]
for ml in list(range(0,700)):
    msg=bytes((i*7+3)&255 for i in range(ml)); inp=chal_input(ml,msg)
    assert len(inp)==223+ml
    # C logic: absorb whole input bytewise
    sp=Sp(); sp.write(inp); sp.fin(); out=sp.sq(66)
    ref=hashlib.shake_256(inp).digest(66)
    if out!=ref: bad.append(ml)
    if len(inp)%136==0: align.append(ml)
print("mismatches vs hashlib:",bad); print("aligned msglens (<700):",align)
# control: mutant that leaves pad at wrong place when aligned (write permutes lazily at next byte, finalize does not flush)
def mut_hash(inp):
    s=[0]*25;pos=0
    for b in inp:
        if pos==R: keccak(s); pos=0
        s[pos>>3]^=b<<((pos&7)*8); pos+=1
    # finalize without handling pos==R: pads at s[17] lane (capacity)
    s[pos>>3 if pos<R else 17]^=0x1f<<((pos&7)*8)
    s[(R-1)>>3]^=0x80<<(((R-1)&7)*8); keccak(s)
    return bytes((s[i>>3]>>((i&7)*8))&0xff for i in range(66))
diff=[]
for ml in range(0,700):
    msg=bytes((i*7+3)&255 for i in range(ml)); inp=chal_input(ml,msg)
    if mut_hash(inp)!=hashlib.shake_256(inp).digest(66): diff.append(ml)
print("mutant differs at msglens:",diff)
print("shipped test msglens 4,7,32 detect mutant:",any(m in diff for m in (4,7,32)))
