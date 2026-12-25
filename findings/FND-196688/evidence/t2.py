import sys, random, collections, statistics; sys.path.insert(0,'.'); from emu import Emu
N=0x01fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409
e=Emu(sys.argv[1]); random.seed(int(sys.argv[2]) if len(sys.argv)>2 else 7); T=int(sys.argv[3]) if len(sys.argv)>3 else 60
tots=[]; byaddr=collections.Counter(); rs1neg=collections.Counter(); bl=collections.Counter()
for t in range(T):
    k=random.randrange(1,N); out,log=e.call('h_scalar_inv', k.to_bytes(66,'big'))
    assert (int.from_bytes(out,'big')*k)%N==1
    tots.append(sum(x[5] for x in log))
    for fn,a,kind,r1,r2,c in log:
        if kind=='mul':
            s=r1 if r1<2**63 else r1-2**64
            if c<8: byaddr[(fn,hex(a))]+=1; bl[abs(s).bit_length()]+=1
print('runs',T,'s_mul cycles per p521_scalar_inverse: min %d max %d mean %.1f sd %.1f distinct %d'%(min(tots),max(tots),statistics.mean(tots),statistics.pstdev(tots),len(set(tots))))
print('early-out MUL sites (fn, addr, count over runs), top 12:'); 
for k,v in byaddr.most_common(12): print('  ',k,v)
print('bitlen of early-out rs1 values:',sorted(bl.items()))
# repeatability
k=12345678901234567890; a=sum(x[5] for x in e.call('h_scalar_inv',k.to_bytes(66,'big'))[1]); b=sum(x[5] for x in e.call('h_scalar_inv',k.to_bytes(66,'big'))[1]); print('same input twice:',a,b)
