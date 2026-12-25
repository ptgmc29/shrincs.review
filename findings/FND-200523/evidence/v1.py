import sys; sys.path.insert(0,'.')
from emu import Emu
import model
from model import rnd66, limbs, ff1 as f1
P=2**521-1
model.rs=0x12345678
B=rnd66(0)
e=Emu('em.elf')
obs=[0x7363,0x6157,0x76ab,0x73e1,0x6a33,0x76d5,0x73b7,0x66c1,0x76ab]
for k in range(9):
    A=rnd66(k%3)
    c,n,out=e.call('em_fe_mul',bytes(A)+bytes(B))
    ok=int.from_bytes(out,'big')==int.from_bytes(bytes(A),'big')*int.from_bytes(bytes(B),'big')%P
    print(k,'model',c,'nmul',n,'RTL',obs[k],'RTL-model',obs[k]-c,'correct',ok)
