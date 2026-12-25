#!/usr/bin/env python3
"""Self-written model for feature_tapscript_c2.py L397 (bitcoin-hashstone b469e9c9).
1. Witness budget of the "single" spend: 50 + serialized witness [64-byte sig, 50-byte script, control].
2. Weight charged by bip-tapscript-c2.md step 3 for a 48-byte key: 750 if sig[0] == 0xff else 160.
3. How often the top byte of a secp256k1 x-coordinate is 0xff: count over consecutive multiples of G,
   and the heuristic value (p - 255*2^248)/p. A BIP340 signature starts with x(R)."""
P = 2**256 - 2**32 - 977
G = (0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
     0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8)

def depth(n, i):  # taproot_tree_helper: split at len//2
    d = 0
    while n > 1:
        h = n // 2
        if i < h: n = h
        else: n, i = n - h, i - h
        d += 1
    return d

def add(a, b):
    if a == b: l = 3 * a[0] * a[0] * pow(2 * a[1], -1, P) % P
    else: l = (b[1] - a[1]) * pow(b[0] - a[0], -1, P) % P
    x = (l * l - a[0] - b[0]) % P
    return x, (l * (a[0] - x) - a[1]) % P

d = depth(51, 0)
control = 33 + 32 * d
items = [64, 50, control]
witness = 1 + sum(1 + n for n in items)  # all items < 253 bytes: 1-byte length
budget = 50 + witness
print(f"leaf 'single' depth {d}, control {control} bytes, witness {witness} bytes, budget {budget}")
for first, w in ((0x69, 160), (0xff, 750)):
    print(f"sig[0]=0x{first:02x}: charge {w}, budget left {budget - w} -> "
          + ("size check reached (ERR_SIG_SIZE)" if budget - w >= 0 else "fails on validation weight (ERR_WEIGHT)"))
N = 65536
pt, hits = G, 0
for _ in range(N):
    hits += pt[0] >> 248 == 0xff
    pt = add(pt, G)
print(f"x top byte 0xff in {hits} of {N} consecutive points (expected {N/256:.0f})")
p_ff = (P - 255 * 2**248) / P
print(f"heuristic per-run probability {p_ff:.6f} (1/256 = {1/256:.6f}); P(at least one in 100 runs) {1-(1-p_ff)**100:.3f}")
