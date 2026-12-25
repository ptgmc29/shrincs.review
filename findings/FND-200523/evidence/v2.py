import sys, random, statistics; sys.path.insert(0,'.')
from emu import Emu
P=2**521-1
e=Emu('em.elf'); random.seed(11); costs=[]
for i in range(300):
    x=random.randrange(1,P); c,n,out=e.call('em_fe_inv',x.to_bytes(66,'big'))
    assert int.from_bytes(out,'big')*x%P==1
    costs.append(c)
print('fe_inv random secrets',len(costs),'model mul-cycles min',min(costs),'max',max(costs),'mean %.0f sd %.0f'%(statistics.mean(costs),statistics.pstdev(costs)),'distinct',len(set(costs)))
