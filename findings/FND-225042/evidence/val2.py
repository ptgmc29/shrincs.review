import re,sys,itertools
exec(open('val.py').read().split("want=")[0].replace("sys.argv[1]","'/tmp/sr_crowd_src/repo/findings/FND-195171/evidence/inputs.h'"))
want=[139734,139104,136710,137844,137340,138852,136180,140406,135366,137424,13394,65688]
wsq=[72082,73614,72118,71858,72580,73540,71365,72422,72458,71046,5577,15701]
def md6(u,v,o):
    ulo,uhi,vlo,vhi=u&0xffffffff,u>>32,v&0xffffffff,v>>32
    ul,uh,vl,vh=ulo&0xffff,ulo>>16,vlo&0xffff,vlo>>16
    c=0
    for k,(x,y) in enumerate(((ul,vl),(ul,vh),(uh,vl),(uh,vh),(ulo,vhi),(uhi,vlo))):
        c+= ms(x,y) if not (o>>k)&1 else ms(y,x)
    return c
hits=[]
for o in range(64):
  for site in (0,1):
    ok=True
    for s in (0,10,11,1,2,3,4,5,6,7,8,9):
        t=0
        for i in range(21):
            for j in range(21):
                u,v=(A[s][i],B[s][j]) if site==0 else (B[s][j],A[s][i])
                t+=md6(u,v,o)
        if t!=want[s]: ok=False;break
    if ok: hits.append((o,site))
print('mul hits (inner-order mask bits x0,x1,x2,x3,lo*hi,hi*lo ; site swap):',[(format(o,'06b')[::-1],s) for o,s in hits])
