"""p2mr.py (PIN-EXT-ext-hashstone-bips at 621d3bb8) refuses an empty leaf script that BIP 341/360 accept.
Run: python3 -I test_empty_leaf.py <path to bip-0360/ref-impl/python>"""
import sys, hashlib
sys.path.insert(0, sys.argv[1])
import p2mr

def th(tag, b):
    t = hashlib.sha256(tag.encode()).digest(); return hashlib.sha256(t + t + b).digest()

def bip341_leaf(v, s):  # BIP 341: hash_TapLeaf(v || compact_size(len s) || s); BIP 360 reuses it
    assert len(s) < 0xfd
    return th("TapLeaf", bytes([v & 0xfe, len(s)]) + s)

def bip341_branch(a, b):
    return th("TapBranch", a + b if a < b else b + a)

empty = {"leafVersion": 0xC0, "script": ""}
true_leaf = {"leafVersion": 0xC0, "script": "51"}
future = {"leafVersion": 0xC4, "script": ""}   # unknown leaf version, empty script
cases = {"single empty 0xc0 leaf": empty,
         "two leaves, one empty": [empty, true_leaf],
         "two leaves, empty unknown-version leaf": [future, true_leaf]}
for name, tree in cases.items():
    # independent BIP 341 / BIP 360 root
    if isinstance(tree, dict):
        root = bip341_leaf(tree["leafVersion"], bytes.fromhex(tree["script"]))
    else:
        root = bip341_branch(*(bip341_leaf(l["leafVersion"], bytes.fromhex(l["script"])) for l in tree))
    print(f"{name}: BIP 341 root {root.hex()}  scriptPubKey 5220{root.hex()}")
    for fn in ("compute_merkle_root", "collect_control_blocks", "collect_leaf_hashes"):
        try:
            r = getattr(p2mr, fn)(tree)
            print(f"   p2mr.{fn}: returned {r if isinstance(r, bytes) else [x.hex() if isinstance(x, bytes) else x for x in r]}")
        except Exception as ex:
            print(f"   p2mr.{fn}: {type(ex).__name__}: {ex}")
    # also the leaf that IS non-empty: can its control block be made?
    if isinstance(tree, list):
        try:
            print("   p2mr.compute_control_block(path=1, the non-empty leaf):", p2mr.compute_control_block(1, tree).hex())
        except Exception as ex:
            print(f"   p2mr.compute_control_block(path=1, the non-empty leaf): {type(ex).__name__}: {ex}")

# BIP 360 Script Validation applied by hand to a spend of the single empty 0xc0 leaf:
# witness = [0x01, <empty script>, <control block 0xc1>]
q = bip341_leaf(0xC0, b"")
w = [b"\x01", b"", b"\xc1"]
c, s, stack = w[-1], w[-2], w[:-2]
assert len(c) == 1 and c[0] & 1 == 1          # length 1 + 32*0, low bit 1
k = th("TapLeaf", bytes([c[0] & 0xfe, len(s)]) + s)
print("BIP 360 commitment check q == r:", k == q)
# BIP 342 execution of an empty script: nothing runs; final stack [0x01] is exactly one true element.
print("BIP 342 final stack exactly one true element:", len(stack) == 1 and any(stack[0]))
