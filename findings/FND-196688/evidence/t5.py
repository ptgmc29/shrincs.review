import sys, random, statistics; sys.path.insert(0,'.'); from emu import Emu
P=2**521-1
e=Emu(sys.argv[1]); random.seed(5); tots=[]
for t in range(int(sys.argv[2])):
    x=random.randrange(1,P); out,log=e.call('h_fe_inv',x.to_bytes(66,'big'))
    assert (int.from_bytes(out,'big')*x)%P==1
    tots.append(sum(c[5] for c in log))
print('p521_fe_inv (modinv64 over p): runs %d, s_mul cycles min %d max %d sd %.1f distinct %d; inverse correct for all'%(len(tots),min(tots),max(tots),statistics.pstdev(tots),len(set(tots))))
