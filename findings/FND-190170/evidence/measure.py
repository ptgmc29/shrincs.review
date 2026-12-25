# Live ColdFire MCF5208 run (qemu-m68k -cpu m5208, -d exec,nochain) of the pinned libsecp521r1 built with
# m68k-linux-gnu-gcc 13.3 -mcpu=5208 -O2, linked with libgcc's __muldi3 built from GCC 13.3 source for ColdFire.
# Per call of one library function on random secret inputs: checks the result against Python, counts __muldi3 calls,
# counts how often the helper's carry fix-up block (addil #65536,%d1 after bccs) runs, and counts library code blocks.
import random,subprocess,collections,sys,re
L=[0xbb6fb71e91386409,0x3bb5c9b8899c47ae,0x7fcc0148f709a5d0,0x51868783bf2f966b,0xfffffffffffffffa,0xffffffffffffffff,0xffffffffffffffff,0xffffffffffffffff,0x1ff]
N=sum(w<<(64*i) for i,w in enumerate(L)); P=2**521-1
dis=subprocess.run(['m68k-linux-gnu-objdump','-d','harness.elf'],capture_output=True,text=True).stdout
ADD=int(re.search(r'\n([0-9a-f]+):\s+0681 0001 0000\s+addil #65536,%d1',dis).group(1),16)
syms=sorted((int(l.split()[0],16),l.split()[2]) for l in subprocess.run(['m68k-linux-gnu-nm','-n','harness.elf'],capture_output=True,text=True).stdout.split('\n') if len(l.split())==3)
CALL=[a for a,n in syms if n=='__muldi3'][0]
HARN={'_start','memset','memcpy','memmove','memcmp','strlen','abort','out','hx','sys3','fprintf','fputs','free','malloc'}
def owner(a):
    b=[x for x in syms if x[0]<=a]; return b[-1][1] if b else '?'
def run(op,a,b):
    inp='%s %s %s\n'%(op,a.to_bytes(66,'big').hex(),b.to_bytes(66,'big').hex())
    p=subprocess.run(['qemu-m68k','-cpu','m5208','-d','exec,nochain','-D','/tmp/m.log','./harness.elf'],input=inp.encode(),capture_output=True)
    got=int(p.stdout.decode().split()[0],16)
    pcs=collections.Counter(int(m,16) for m in re.findall(r'\[[0-9a-f]+/([0-9a-f]+)/',open('/tmp/m.log').read()))
    lib=sum(v for k,v in pcs.items() if owner(k).split('.')[0] not in HARN)
    exp={'m':a*b%N,'i':pow(a,-1,N),'a':(a+b)%N,'f':pow(a,-1,P),'g':a*b%P}[op]
    return got==exp,pcs[CALL],pcs[ADD],lib
op=sys.argv[1]; random.seed(int(sys.argv[2])); n=int(sys.argv[3])
desc={'m':'p521_scalar_mul(secret d, fixed public e)','i':'p521_scalar_inverse(secret k)','a':'p521_scalar_add(secret d, fixed e) [control: no multiply]','f':'p521_fe_impl_inv(secret field element)','g':'p521_fe_impl_mul(secret, fixed) [control: 25-bit limbs]'}[op]
M=P if op in 'fg' else N
e=random.randrange(1,M); rows=[run(op,random.randrange(1,M),e) for _ in range(n)]
ca=[r[2] for r in rows]; lb=[r[3] for r in rows]
print('%s: %d random secrets, all results correct: %s'%(desc,n,all(r[0] for r in rows)))
print('  __muldi3 calls per op: %s | carry fix-up runs per op: min %d max %d, %d distinct values | library code blocks per op: min %d max %d, %d distinct'%(sorted(set(r[1] for r in rows)),min(ca),max(ca),len(set(ca)),min(lb),max(lb),len(set(lb))))
d=random.randrange(1,M); r1=run(op,d,e); r2=run(op,d^1,e); r3=run(op,d,e)
print('  one secret, its low bit flipped, same secret again: carry fix-up runs %d / %d / %d; library blocks %d / %d / %d'%(r1[2],r2[2],r3[2],r1[3],r2[3],r3[3]))
