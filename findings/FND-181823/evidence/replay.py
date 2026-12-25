# Replay of the XorShift sequence in properties.rs lines 10-18 and 171-196 (pinned wallet crate).
# Own script, standard library only. Reads nothing from the repository; no wallet code is executed.
M=(1<<64)-1
class X:
    def __init__(s,v): s.v=v
    def next(s):
        s.v^=(s.v<<13)&M; s.v^=s.v>>7; s.v^=(s.v<<17)&M; return s.v
rng=X(0x9E3779B97F4A7C15)
lens=[548,580,580,5777]
names=['unbal3 ctr0','unbal3 ctr3','bal3 ctr5','stateless']
res=[]
for L in lens:
    pos=list(range(40))+[rng.next()%L for _ in range(300)]
    flips=[]
    for p in pos:
        b=rng.next()%8
        flips.append((p,b))
    res.append(flips)
for n,L,f in zip(names,lens,res):
    bytes_=set(p for p,b in f); bits=set(f)
    print(n,L,'distinct bytes',len(bytes_),'distinct bits',len(bits),'max pos',max(bytes_))
# header bits coverage 0..39: bits per byte distinct count
for n,f in zip(names,res):
    hd={}
    for p,b in f:
        if p<40: hd.setdefault(p,set()).add(b)
    print(n,'bytes 0-39 distinct bits flipped (incl. sampled dup):',sum(len(v) for v in hd.values()),'of 320; bytes with 8 bits:',sum(1 for v in hd.values() if len(v)==8))
# per-node coverage
def nodes(f,L):
    hit=set(p for p,b in f)
    return hit
def unit(hit,start,end):
    return sum(1 for o in range(start,end,16) if any(o<=p<o+16 for p in hit))
# stateless
hit=set(p for p,b in res[3])
# FORS: 17..2257, 10 trees x 14 nodes
fors_total=140; fors_hit=0
lvl=[0]*14
for t in range(10):
    for j in range(14):
        s=17+t*224+j*16
        if any(s<=p<s+16 for p in hit): fors_hit+=1; lvl[j]+=1
print('FORS nodes touched',fors_hit,'of',fors_total,'per slot(sk,lvl0..12) touched of 10 trees:',lvl)
ht_hit=0; 
auth_lvl=[0]*9; wots=[0]*5; authl=[0]*5
for l in range(5):
    base=2257+l*704
    for c in range(35):
        s=base+c*16
        if any(s<=p<s+16 for p in hit): wots[l]+=1
    for k in range(9):
        s=base+560+k*16
        if any(s<=p<s+16 for p in hit): auth_lvl[k]+=1; authl[l]+=1
print('hypertree wots nodes touched per layer',wots,'of 35 each')
print('hypertree auth nodes touched per layer',authl,'of 9 each; per height across layers',auth_lvl,'of 5 each; total',sum(authl),'of 45')
# untouched auth nodes list
unt=[(l,k) for l in range(5) for k in range(9) if not any(2257+l*704+560+k*16<=p<2257+l*704+560+k*16+16 for p in hit)]
print('untouched xmss auth nodes (layer,height):',unt)
# fors untouched
unf=[(t,j) for t in range(10) for j in range(14) if not any(17+t*224+j*16<=p<17+t*224+j*16+16 for p in hit)]
print('untouched fors nodes (tree,slot):',len(unf),unf[:60])
# stateless nodes total
tot=(5777-17)//16
print('stateless 16-byte nodes after R:',tot,'untouched total',140-fors_hit+220-(sum(wots)+sum(authl)))
# widest untouched run
srt=sorted(hit); gaps=[(b-a-1,a+1,b-1) for a,b in zip(srt,srt[1:])]
print('largest untouched runs',sorted(gaps,reverse=True)[:3],'tail untouched', 5776-srt[-1])
# stateful: per node
for i in (0,1,2):
    h=set(p for p,b in res[i]); L=lens[i]
    chains=[any(20+c*16<=p<20+c*16+16 for p in h) for c in range(32)]
    auth=[any(532+k*16<=p<532+k*16+16 for p in h) for k in range((L-532)//16)]
    print(names[i],'counter bytes hit',[18 in h,19 in h],'wots chain nodes hit',sum(chains),'of 32; auth nodes hit',auth,'index byte hit',17 in h)
