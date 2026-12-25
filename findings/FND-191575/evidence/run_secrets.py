import subprocess, random, sys
P = 2**521-1
N = 6864797660130609714981900799081393217269435300143305409394463459185543183397655394245057746333217197532963996371363321113864768612440380340372808892707005449
def run(a,b,f,elf='./m.elf'):
    o = subprocess.run(['qemu-sparc',elf,'%0132x'%a,'%0132x'%b,f],capture_output=True,text=True).stdout.split()
    d = dict(x.split('=') for x in o); return int(d['umul_calls']), int(d['umul_short']), int(d['out'],16)
random.seed(2026)
for f,name,mod in [('v','p521_scalar_inverse (ECDSA nonce inverse; p521_modinv32)',N),('i','p521_fe_impl_inv (p521_modinv32)',P)]:
    shorts=[]; calls=set(); allok=True
    for k in range(40):
        a = random.randrange(1,mod)
        c,s,out = run(a,0,f); c2,s2,_ = run(a,0,f)
        assert (c,s)==(c2,s2)
        ok = out == pow(a,-1,mod); allok &= ok
        shorts.append(s); calls.add(c)
    ins = [17*s for s in shorts]
    print(name)
    print('  40 random secrets: .umul calls per inverse =', sorted(calls), '; results correct:', allok, '; each secret rerun: identical counts')
    print('  shortway (0xfff early-out) count per secret: min %d max %d distinct %d' % (min(shorts), max(shorts), len(set(shorts))))
    print('  first 10:', shorts[:10])
    print('  => executed-instruction difference between secrets (17 fewer instructions per shortway call, uninstrumented .umul): up to %d' % (17*(max(shorts)-min(shorts))))
