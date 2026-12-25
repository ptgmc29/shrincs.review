"""Own arithmetic + grind demonstration for the stateless SHRINCS charge question.

No contributor code is executed. The hash shape mirrors the pinned verifier
structure (seeded SHA-256 state, 22-byte address, 16-byte nodes) only to show
that each hypertree layer's input is the output of a hash whose one input the
signature itself supplies, so it can be ground independently.
"""
import hashlib, math, struct

# --- exact distribution of S = sum of the 32 message nibbles of one layer ---
dist = {0: 1}
for _ in range(32):
    nd = {}
    for s, c in dist.items():
        for v in range(16):
            nd[s + v] = nd.get(s + v, 0) + c
    dist = nd
TOT = 16 ** 32

def nibsum(x):
    return (x & 15) + ((x >> 4) & 15) + ((x >> 8) & 15)

def steps(S):
    """Verifier chain steps in one layer: 32 message chains (15 - digit each)
    plus 3 checksum chains encoding 480 - S."""
    return 525 - S - nibsum(480 - S)

mean_steps = sum(steps(s) * c for s, c in dist.items()) / TOT
# Fixed compressions outside the chains, counted from the pinned verifier:
# digest 2+2, FORS 10*(1+13)+3, per layer WOTS-pk hash 10 + auth 9 (x5),
# seeded-state block 1. Total 243.
FIXED = 243
mean_total = 5 * mean_steps + FIXED
max_total = 5 * steps(0) + FIXED
print(f"E[steps/layer]={mean_steps:.2f} fixed={FIXED}")
print(f"mean compressions={mean_total:.1f} max compressions={max_total} ratio={max_total/mean_total:.3f}")
for name, mean_ratio in [("SSE4", 9.79), ("portable C", 8.47), ("SHA extensions", 3.45)]:
    print(f"{name}: mean {mean_ratio}x BIP340 -> max {mean_ratio*max_total/mean_total:.2f}x (charge buys 15x)")

need_steps = mean_total * 15 / 9.79 - FIXED
print(f"SSE4: chain steps needed to reach 15x: {need_steps:.1f} (steps are multiples of 15, so >=2190)")
for lv in (390, 405, 420, 435, 450, 510):
    smax = max(S for S in range(481) if steps(S) >= lv)
    p = sum(c for s, c in dist.items() if s <= smax) / TOT
    print(f"  steps>={lv}: S<={smax} P={p:.3e} expected trials={1/p:.3e} (2^{math.log2(1/p):.1f})")
print("cheapest allocation reaching 2190: 435+435+435+435+450")
p435 = sum(c for s, c in dist.items() if s <= 80) / TOT
p450 = sum(c for s, c in dist.items() if s <= 64) / TOT
print(f"expected grind trials total = 4/{p435:.3e} + 1/{p450:.3e} = {4/p435 + 1/p450:.3e}")

# --- grind demonstration at a reduced threshold (S<=128, steps>=390) ---
pk_seed = bytes(range(16))
seeded_prefix = pk_seed + bytes(48)          # one full block, as in the verifier
def parent(layer, node, sibling):
    adrs = bytes([layer]) + struct.pack(">Q", 0) + bytes([2]) + struct.pack(">III", 0, 9, 0)
    return hashlib.sha256(seeded_prefix + adrs + node + sibling).digest()[:16]

def nibble_sum(b):
    return sum((x >> 4) + (x & 15) for x in b)

total_trials = 0
for layer in range(5):
    node = hashlib.sha256(b"layer-node" + bytes([layer])).digest()[:16]
    trials = 0
    while True:
        trials += 1
        sibling = struct.pack(">Q", trials) + bytes(8)   # attacker-supplied auth element
        out = parent(layer, node, sibling)
        if nibble_sum(out) <= 128:
            break
    total_trials += trials
    print(f"layer {layer}: ground input nibble sum {nibble_sum(out)} (steps {steps(nibble_sum(out))}) in {trials} trials")
print(f"demo total trials={total_trials} for 5x390=1950 chain steps (mean {5*mean_steps:.0f})")
print(f"demo compression ratio vs mean: {(1950+FIXED)/mean_total:.3f} -> SSE4 {9.79*(1950+FIXED)/mean_total:.2f}x BIP340")
