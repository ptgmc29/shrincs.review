#!/usr/bin/env python3
"""Reproducer for FND-154459 (TASK-112029):
Verifies that H_grind in impl/shrincs.py accepts any Address subclass without
checking for WotsCGrind and silently truncates payload bytes 10..21.
"""
import hashlib
import os
import sys

CANDIDATES = [
    os.environ.get("SHRINCS_BIP_DIR", ""),
    "/home/glovebox/.gemini/antigravity-cli/brain/15669490-b7fb-4750-bc15-593a0c7690b7/scratch/bip",
]
for d in CANDIDATES:
    if d and os.path.isfile(os.path.join(d, "impl", "shrincs.py")):
        sys.path.insert(0, d)
        break

from impl import shrincs  # type: ignore

src_path = os.path.abspath(shrincs.__file__)
raw = open(src_path, "rb").read()
blob = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
assert blob == "414ed01cf03ab909cc4c3e1e248b890a33d9b04b", f"Unexpected blob {blob}"
print(f"Verified impl/shrincs.py git blob: {blob}")

pk_seed = bytes(range(16))
digest = bytes(range(32))

# 1. Valid WotsCGrind reference output (type byte 0x16 at index 9)
adrs_grind = shrincs.WotsCGrind(height=254, index=1)
assert adrs_grind.serialize()[9] == shrincs.SF_WOTS_C_GRIND == 22
out_grind = shrincs.H_grind(pk_seed, adrs_grind, digest, 0)

# 2. Non-WotsCGrind subclasses are silently accepted without error and produce
#    hashes under foreign address_type bytes (0x10, 0x11, 0x12, 0x15, 0x00)
other_subclasses = [
    ("WotsCPk", shrincs.WotsCPk(height=254, index=1), shrincs.SF_WOTS_C_PK),
    ("WotsCHash", shrincs.WotsCHash(height=254, index=1, chain_index=0, hash_index=0), shrincs.SF_WOTS_C_HASH),
    ("WotsCPrf", shrincs.WotsCPrf(height=254, index=1, tree_shape=0, tree_depth=2, chain_index=0), shrincs.SF_WOTS_C_PRF),
    ("FxmssTree", shrincs.FxmssTree(height=254, index=1), shrincs.SF_FXMSS_TREE),
    ("WotsTwHash", shrincs.WotsTwHash(height=254, index=1, keypair_index=7, chain_index=3, hash_index=2), shrincs.SL_WOTS_TW_HASH),
]
for name, adrs, expected_type in other_subclasses:
    ser = adrs.serialize()
    assert len(ser) == 22 and ser[9] == expected_type
    out = shrincs.H_grind(pk_seed, adrs, digest, 0)
    assert len(out) == 16 and out != out_grind
    print(f"PASS H_grind silently accepted {name} (type=0x{expected_type:02x}) -> {out.hex()}")

# 3. Payload bytes 10..21 (word1, word2, word3) are silently truncated by [:10],
#    causing distinct addresses of the same subclass to collide in H_grind
h1 = shrincs.H_grind(pk_seed, shrincs.WotsCHash(height=254, index=1, chain_index=0, hash_index=0), digest, 0)
h2 = shrincs.H_grind(pk_seed, shrincs.WotsCHash(height=254, index=1, chain_index=31, hash_index=15), digest, 0)
assert h1 == h2
print(f"PASS WotsCHash payload collision: distinct (chain_index, hash_index) -> identical H_grind {h1.hex()}")

p1 = shrincs.H_grind(pk_seed, shrincs.WotsCPrf(height=254, index=1, tree_shape=0, tree_depth=1, chain_index=0), digest, 0)
p2 = shrincs.H_grind(pk_seed, shrincs.WotsCPrf(height=254, index=1, tree_shape=1, tree_depth=64, chain_index=31), digest, 0)
assert p1 == p2
print(f"PASS WotsCPrf payload collision: distinct (tree_shape, tree_depth, chain_index) -> identical H_grind {p1.hex()}")

print("ALL ASSERTIONS PASSED")
