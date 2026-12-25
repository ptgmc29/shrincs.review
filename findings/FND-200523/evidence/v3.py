import sys, random, statistics; sys.path.insert(0,'.')
from emu import Emu
import model
from model import rnd66
N=0x01fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409
e=Emu('em.elf')
model.rs=0x12345678
print('RTL-input costs (PART3 order, modes 0,1,2):')
for k in range(3):
    A=rnd66(k%3); c,n,out=e.call('em_scalar_inverse',bytes(A))
    x=int.from_bytes(bytes(A),'big')%N; ok=int.from_bytes(out,'big')*x%N==1
    print(' k',k,'cost',c,'nmul',n,'inverse ok',ok)
random.seed(7); costs=[]; seen={}
for i in range(int(sys.argv[1])):
    x=random.randrange(1,N); c,n,out=e.call('em_scalar_inverse',x.to_bytes(66,'big'))
    assert int.from_bytes(out,'big')*x%N==1
    costs.append(c); seen[x]=c
print('random secrets',len(costs),'model mul-cycles min',min(costs),'max',max(costs),'mean %.0f sd %.0f'%(statistics.mean(costs),statistics.pstdev(costs)),'distinct',len(set(costs)),'nmul',n)
x=random.randrange(1,N); c1=e.call('em_scalar_inverse',x.to_bytes(66,'big'))[0]; c2=e.call('em_scalar_inverse',x.to_bytes(66,'big'))[0]; c3=e.call('em_scalar_inverse',(x^1).to_bytes(66,'big'))[0]
print('repeat same x',c1,c2,' x^1',c3)
