import sys,statistics as st
n=0x1fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409
p=2**521-1
B=int("0123456789abcdef1032547698badcfe0f1e2d3c4b5a69788796a5b4c3d2e1f0112233445566778899aabbccddeeff0013579bdf2468ace002468ace13579bdf2468",16)
for f in sys.argv[1:]:
    rows=[l.split() for l in open(f)]
    bad=0; S=[]; S2=[]; C=set()
    for m,i,o,c,s,s2 in rows:
        x=int(i,16); y=int(o,16); m=int(m)
        exp = (x*B)%n if m==0 else (pow(x,-1,n) if x%n else 0) if m==1 else pow(x%p,3,p)
        bad += (exp!=y); S.append(int(s)); S2.append(int(s2)); C.add(int(c))
    for name,S in (('unsigned',S),('signed-Booth',S2)):
     R=S[2:] if rows[0][0]!='2' else S
     print(name,f"{f}: mode {rows[0][0]} rows {len(rows)} wrong {bad} __multi3 calls/op {sorted(C)} steps: zero/one-input {S[0]} all-ones {S[1]} random min {min(R)} max {max(R)} mean {st.mean(R):.1f} sd {st.pstdev(R):.1f} distinct {len(set(R))}")
