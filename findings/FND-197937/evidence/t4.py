import os,sys
sys.path.insert(0,'.'); from emu import Run
p=2**521-1; r=Run()
def limbs(v): return [(v>>(25*i))&(0x1ffffff if i<20 else 0x1fffff) for i in range(21)]
def fromlimbs(L): return sum(v<<(25*i) for i,v in enumerate(L))
y=int.from_bytes(os.urandom(66),'big')%p
xs=[int.from_bytes(os.urandom(66),'big')%p for i in range(300)]
res=[(r.go(0,x.to_bytes(66,'big'),y.to_bytes(66,'big'))[0], sum(max(l.bit_length(),1)+1 for l in limbs(x))) for x in xs]
print('fe_mul(r,a,b), fixed b, 300 random a: offsets cycles - 21*sum_i(bitlen(a_i)+1):', set(c-21*q for c,q in res))
x=xs[0]; L=limbs(x)
for v in (0x1ffffff,0x1000000,0xffff,0xff,0x1,0):
    M=list(L); M[3]=v; print('a limb 3 = %#9x -> fe_mul MUL cycles %d'%(v,r.go(0,fromlimbs(M).to_bytes(66,'big'),y.to_bytes(66,'big'))[0]))
