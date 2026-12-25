import re,sys,collections
# For each function: find "muls rD, rN, rD" (Thumb-1) where rN currently holds an immediate constant
# (set by movs rN,#k and not overwritten since, tracked linearly), report k and count; also report the
# Rdm (early-terminating operand on ARMv4T Thumb MUL) is NOT a constant.
fn=None; const={}; res=collections.defaultdict(collections.Counter); other=collections.Counter()
for line in open(sys.argv[1]):
    if re.match(r'^[A-Za-z_][\w.]*:',line):
        if not line.startswith('.L'): fn=line.split(':')[0]
        const={}; continue
    s=line.split('@')[0].strip()
    if not s or s.startswith('.'): continue
    parts=re.split(r'[\s,]+',s); op=parts[0]; args=[a for a in parts[1:] if a]
    if op in('muls','mul') and len(args)==3:
        d,n,m=args
        rdm = d if m==d else n   # thumb-1 form: muls Rdm, Rn, Rdm
        rn  = n if m==d else m
        if rn in const and rdm not in const: res[fn][('Rn=const',const[rn])]+=1
        elif rdm in const and rn not in const: res[fn][('Rdm=const',const[rdm])]+=1
        else: other[fn]+=1
        const.pop(d,None); continue
    if op in('movs','mov') and len(args)==2 and args[1].startswith('#'):
        const[args[0]]=int(args[1][1:],0); continue
    if args and re.match(r'^(r\d+|lr|r12)$',args[0]) and not op.startswith(('str','cmp','tst','push','b','cbz','cbnz')):
        const.pop(args[0],None)
    if op in ('bl','blx'): 
        for r in ('r0','r1','r2','r3','r12'): const.pop(r,None)
    if op.startswith(('ldm','pop')):
        const={}
for f in sorted(res):
    print(f, dict(res[f]))
print('other muls (both/neither const):', sum(other.values()))
