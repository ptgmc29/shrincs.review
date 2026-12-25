M32=0xffffffff
rs=0x12345678
def rnd():
    global rs
    rs^=(rs<<13)&M32; rs^=rs>>17; rs^=(rs<<5)&M32; return rs
def rnd66(mode):
    b=[rnd()&0xff for _ in range(66)]; b[0]&=1
    if mode==1: b=[x&0x11 for x in b]
    if mode==2: b=[1]+[x|0xee for x in b[1:]]
    return b
def limbs(b):
    x=int.from_bytes(bytes(b),'big'); return [(x>>(25*i))&((1<<25)-1) for i in range(20)]+[x>>500]
def ff1(v): return v.bit_length()-1 if v else -1
fixedb=limbs(rnd66(0))
obs_mul=[0x7363,0x6157,0x76ab,0x73e1,0x6a33,0x76d5,0x73b7,0x66c1,0x76ab]
obs_sqr=[0x423e,0x387e,0x4472,0x4368,0x3d0a,0x4484,0x4366,0x3b9a,0x4482]
rows=[]
for k in range(9):
    a=limbs(rnd66(k%3))
    s=sum(ff1(v) for v in a if v); z=sum(1 for v in a if v==0)
    rows.append((k,s,z,obs_mul[k],obs_sqr[k]))
    print(k,'sum_ff1(a)',s,'zero limbs',z,'mul',obs_mul[k],'sqr',obs_sqr[k])
# fit mul = c + 42*s (+ zero effect)
for k,s,z,m,q in rows: print(k,'mul-42*s',m-42*s,'z',z, 'sqr', q)
