import os,sys,statistics as st
sys.path.insert(0,'.'); from emu import Run
p=2**521-1
n=0x01FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFA51868783BF2F966B7FCC0148F709A5D03BB5C9B8899C47AEBB6FB71E91386409
r=Run()
# fe_mul correctness + timing
cs=[];ok=0
for i in range(200):
    x=int.from_bytes(os.urandom(66),'big')%p; y=int.from_bytes(os.urandom(66),'big')%p
    c,cnt,out,_=r.go(0,x.to_bytes(66,'big'),y.to_bytes(66,'big'))
    ok+=int.from_bytes(out[:66],'big')==x*y%p; cs.append(c)
print('fe_mul 200 random secret pairs: correct',ok,'/200, MULs',cnt,'cycles min',min(cs),'max',max(cs),'sd %.1f'%st.pstdev(cs),'distinct',len(set(cs)))
c1=r.go(0,(5).to_bytes(66,'big'),(7).to_bytes(66,'big'))[0]; print('fe_mul 5*7 cycles',c1)
x=int.from_bytes(os.urandom(66),'big')%p
print('same input twice:',r.go(0,x.to_bytes(66,'big'),x.to_bytes(66,'big'))[0],r.go(0,x.to_bytes(66,'big'),x.to_bytes(66,'big'))[0])
cs=[];ok=0
for i in range(200):
    x=int.from_bytes(os.urandom(66),'big')%p
    c,cnt,out,_=r.go(1,x.to_bytes(66,'big'))
    ok+=int.from_bytes(out[:66],'big')==x*x%p; cs.append(c)
print('fe_sqr 200 random: correct',ok,'/200, MULs',cnt,'cycles min',min(cs),'max',max(cs),'sd %.1f'%st.pstdev(cs),'distinct',len(set(cs)))
