import re,sys,itertools
src=open(sys.argv[1]).read()
def arr(name):
    m=re.search(name+r'\[12\]\[21\]=\{(.*?)\};',src,re.S)
    rows=re.findall(r'\{([^{}]*)\}',m.group(1))
    return [[int(x,16) for x in r.split(',')] for r in rows]
A=arr('IN_A'); B=arr('IN_B')
def ms(r5,r6):
    if r5==0: return 4
    if r6==0: return 5
    c=9
    if r5>>31: c+=1; r5=(-r5)&0xffffffff
    if r6>>31: c+=1; r6=(-r6)&0xffffffff
    return c+4*r6.bit_length()+2*bin(r6).count('1')
def md(u,v,inner,cross):
    # u,v 64-bit unsigned; inner: 0 => r5 from u, r6 from v ; 1 swapped
    ulo,uhi,vlo,vhi=u&0xffffffff,u>>32,v&0xffffffff,v>>32
    ul,uh,vl,vh=ulo&0xffff,ulo>>16,vlo&0xffff,vlo>>16
    c=0
    for x,y in ((ul,vl),(ul,vh),(uh,vl),(uh,vh)):
        c+= ms(x,y) if inner==0 else ms(y,x)
    for x,y in ((ulo,vhi),(uhi,vlo)):
        c+= ms(x,y) if cross==0 else ms(y,x)
    return c
want=[139734,139104,136710,137844,137340,138852,136180,140406,135366,137424,13394,65688]
for site,inner,cross in itertools.product((0,1),(0,1),(0,1)):
    got=[]
    for s in range(12):
        t=0
        for i in range(21):
            for j in range(21):
                u,v=(A[s][i],B[s][j]) if site==0 else (B[s][j],A[s][i])
                t+=md(u,v,inner,cross)
        got.append(t)
    print(site,inner,cross,got==want,got[:3],got[10:])
