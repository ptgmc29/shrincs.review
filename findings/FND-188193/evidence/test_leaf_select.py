"""Hashstone test_framework/crypto/shrincs.py shrincs_sf_leaf_select vs BIP 363 at 19e39029 impl/shrincs.py.
Usage: python3 -I test_leaf_select.py <hashstone shrincs.py> <bip363 shrincs.py>"""
import sys, importlib.util
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
hs = load("hs", sys.argv[1]); bip = load("bip", sys.argv[2])
print("hashstone FXMSS_INDEX_BITS", hs.FXMSS_INDEX_BITS, "BXMSS_MAX_DEPTH", hs.BXMSS_MAX_DEPTH)
print("bip363    FXMSS_INDEX_BITS", bip.FXMSS_INDEX_BITS, "BXMSS_MAX_DEPTH", bip.BXMSS_MAX_DEPTH)
diffs = 0; cases = 0
for d in range(1, 33):
    for ctr in sorted({0, 2**d - 1, 2**d, 2**d + 1, 2**32 - 1, 2**32, 2**32 + 7, 2**63, 2**64 - 1}):
        a = hs.shrincs_sf_leaf_select(bytes([1, d]), ctr)
        b = bip.shrincs_sf_leaf_select(bytes([1, d]), ctr)
        cases += 1
        if a != b:
            diffs += 1
            print(f"DIFF balanced depth {d} state_ctr {ctr}: hashstone {a}  bip363 {b}")
for d in range(1, 256):
    for ctr in (0, d - 1, d, d + 1, 2**64 - 1):
        if ctr < 0: continue
        cases += 1
        if hs.shrincs_sf_leaf_select(bytes([0, d]), ctr) != bip.shrincs_sf_leaf_select(bytes([0, d]), ctr):
            diffs += 1; print("DIFF unbalanced", d, ctr)
print(f"{cases} cases, {diffs} differences")
# Consequence in shrincs_sign: stub fxmss_sign (a depth-32 auth path costs 2**32-1 WOTS+C keygens)
# so the run reaches the leaf-index encoding that follows it.
calls = []
def stub(message_digest, sk_seed, leaf_index, leaf_height, pk_seed, tree_balanced, tree_depth):
    calls.append((leaf_index, leaf_height, tree_balanced, tree_depth))
    return bytes(2 + hs.WOTS_C_CHAINS_SIZE + 16 * (hs.FXMSS_HEIGHT - leaf_height))
hs.fxmss_sign = stub
sk = bytes(range(16)) * 4 + bytes([1, 32]) + bytes(16)   # 82 bytes, balanced depth 32
for ctr in (2**32 - 1, 2**32):
    calls.clear()
    try:
        sig = hs.shrincs_sign(b"m", b"", sk, ctr, None)
        print(f"hashstone shrincs_sign state_ctr {ctr}: fxmss_sign called with {calls}, returned {len(sig)}-byte sig, indicator {sig[0]}")
    except Exception as e:
        print(f"hashstone shrincs_sign state_ctr {ctr}: fxmss_sign called with {calls}, raised {type(e).__name__}: {e}")
print("bip363 shrincs_sf_leaf_select(balanced 32, 2**32) =", bip.shrincs_sf_leaf_select(bytes([1, 32]), 2**32), "-> stateless path")
