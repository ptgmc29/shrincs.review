import random
random.seed(3)
N=int("01FF"+"F"*56+"FFFFFFFA"+"51868783BF2F966B7FCC0148F709A5D03BB5C9B8899C47AEBB6FB71E91386409",16)
assert N.bit_length()==521
ks=[random.randrange(1,N) for i in range(8)]
k=ks[0]; ks.append(k^1); ks.append(k^(1<<300))
h=lambda x:x.to_bytes(66,'big').hex()
for k in ks: print('g',h(k))
for k in ks[:6]: print('s',h(k),h(ks[7]))
for k in ks[:6]: print('i',h(k))
