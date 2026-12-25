# Copies nothing itself: run after "cp -a pin inst". Rewrites every int64 product in
# inst/p521/src/modinv32_impl.h (outside VERIFY_CHECK) to P521_MULS and the four
# 32x32->64 products of p521_mul64 in inst/p521/src/scalar_impl.h to P521_MULU,
# both defined in repro/xt_helpers.h (LX106 libgcc __muldi3/__umulsidi3 model).
import re
p='inst/p521/src/modinv32_impl.h'; s=open(p).read()
pat=re.compile(r'\(int64_t\)((?:[A-Za-z_]\w*)(?:->\w+|\.\w+|\[[^\]]+\])*) \* ([A-Za-z_]\w*)')
out=[]; n=0
for l in s.split('\n'):
    # VERIFY_CHECK lines (and the continuation line of the one at L282-283) are only
    # compiled with -DVERIFY and are left unchanged.
    if 'VERIFY_CHECK' in l or 't->u * t->r' in l: out.append(l); continue
    l,k=pat.subn(r'P521_MULS(\1, \2)',l); n+=k; out.append(l)
open(p,'w').write('#include "../../../repro/xt_helpers.h"\n'+'\n'.join(out))
p='inst/p521/src/scalar_impl.h'; s=open(p).read()
s,k=re.subn(r'\(uint64_t\)(a[01]) \* (b[01])',r'P521_MULU(\1, \2)',s)
open(p,'w').write('#include "../../../repro/xt_helpers.h"\n'+s)
print('modinv32 products:',n,'p521_mul64 products:',k)
