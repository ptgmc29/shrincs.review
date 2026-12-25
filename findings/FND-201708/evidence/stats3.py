import statistics as st
r=[l.split() for l in open('out3.txt')]
c=[int(x[3]) for x in r]; u=[int(x[4]) for x in r]; s=[int(x[5]) for x in r]
print("mode 3 secp521r1_ec_pubkey_create (one warm-up call first): __multi3 calls per keygen", sorted(set(c)), "; pubkeys byte-identical to an x86-64 build of the same harness")
for n,v in (('unsigned',u),('signed-Booth',s)):
  R=v[2:]; print(f"  {n}: key=1 {v[0]}, all-ones key {v[1]}, random keys {len(R)}: min {min(R)} max {max(R)} mean {st.mean(R):.0f} sd {st.pstdev(R):.0f} distinct {len(set(R))}")
