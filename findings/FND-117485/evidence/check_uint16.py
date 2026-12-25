# Own model of p521_scalar_get_bits_limb32 (scalar_impl.h L155-170), no upstream code run.
M64=(1<<64)-1
def get_bits(d,offset,count,uint_bits):
    w=offset>>6; b=offset&63
    if w>=9: return 0
    val=d[w]>>b
    if b+count>64 and w+1<9: val|=(d[w+1]<<(64-b))&M64
    return (val&((1<<count)-1))&((1<<uint_bits)-1)   # (unsigned int) conversion
def words(x): return [(x>>(64*i))&M64 for i in range(9)]
a=1<<520; d=words(a)
print("d=", [hex(x) for x in d])
for off in range(489,521):
    c=521-off; exp=(a>>off)&((1<<c)-1)
    r32=get_bits(d,off,c,32); r16=get_bits(d,off,c,16)
    print(off,c,hex(exp),hex(r32),hex(r16),"FAIL16" if r16!=exp else "ok16")
