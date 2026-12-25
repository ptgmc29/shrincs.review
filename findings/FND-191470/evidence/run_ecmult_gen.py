import subprocess, random, re, collections
N = 6864797660130609714981900799081393217269435300143305409394463459185543183397655394245057746333217197532963996371363321113864768612440380340372808892707005449
P = 2**521-1
def run(f,a,b=0):
    t = subprocess.run(['qemu-sparc','./m3.elf','%0132x'%a,'%0132x'%b,f],capture_output=True,text=True).stdout
    att = subprocess.run(['python3','/home/claude/tools/attr.py','m3.elf'],input=t,capture_output=True,text=True).stdout
    d = eval(att.split(' via')[0])
    return int(re.search(r'umul_calls=(\d+)',t).group(1)), int(re.search(r'umul_short=(\d+)',t).group(1)), d, int(re.search(r'out=([0-9a-f]+)',t).group(1),16)
random.seed(4242)
# correctness check of ecmult_gen x-coordinate against Python affine k*G is not possible from Jacobian X alone; check fe_mul instead
rows=[]
for k in range(30):
    a = random.randrange(1,N)
    c,s,d,_ = run('g',a); c2,s2,_,_ = run('g',a); assert (c,s)==(c2,s2)
    rows.append((c,s,d.get('p521_fe_mul_inner',0),d.get('p521_fe_sqr_inner',0)))
print('p521_ecmult_gen(k*G), 30 random secret scalars, each run twice (identical):')
print('  .umul calls per run:', sorted(set(r[0] for r in rows)))
print('  short paths total min %d max %d distinct %d' % (min(r[1] for r in rows), max(r[1] for r in rows), len(set(r[1] for r in rows))))
print('  from p521_fe_mul_inner: %d..%d ; from p521_fe_sqr_inner: %d..%d' % (min(r[2] for r in rows), max(r[2] for r in rows), min(r[3] for r in rows), max(r[3] for r in rows)))
print('  first 10 (total, mul_inner, sqr_inner):', [(r[1],r[2],r[3]) for r in rows[:10]])
# fe_mul unit check: correctness + per-input dependence
ok=True; sh=[]
for k in range(10):
    a=random.randrange(P); b=random.randrange(P)
    c,s,d,out = run('m',a,b); ok &= out==a*b%P; sh.append(s)
a=(1<<500)|5; b=random.randrange(P); c,s,d,out=run('m',a,b); ok&=out==a*b%P
print('p521_fe_mul unit: 10 random pairs short paths', sh, '; a with 19 zero limbs:', s, '; all products correct:', ok)
