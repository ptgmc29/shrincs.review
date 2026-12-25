# Independent reference for one fixed mr() descriptor, computed with the node's own
# test framework at d8b78453 (p2mr.py, script.py, segwit_addr.py), plus a second,
# hand-written hashlib path. Nothing from rust-miniscript-dev is used.
import sys, hashlib
sys.path.insert(0, "/work/pin/test/functional")
from test_framework.p2mr import p2mr_construct, LEAF_VERSION_PQC, LEAF_VERSION_ECC
from test_framework.script import CScript, OP_CHECKSIG
from test_framework.segwit_addr import encode_segwit_address

def shrincs(tag): return bytes([tag]) * 48
def p521(tag): return b"\x00" + bytes([tag]) * 65

# mr({pk_mr(shrincs(01..)),{pk_mr(hybrid(02..,p521(03))),pk_mr(p521(04))}})
# (the descriptor of the shipped test `descriptor` in src/descriptor/mr.rs)
s1 = CScript([b"\x01" + shrincs(1), OP_CHECKSIG])
s2 = CScript([b"\x03" + shrincs(2) + p521(3), OP_CHECKSIG])
s3 = CScript([p521(4), OP_CHECKSIG])
info = p2mr_construct([("a", s1, LEAF_VERSION_PQC), [("b", s2, LEAF_VERSION_PQC), ("c", s3, LEAF_VERSION_ECC)]])
spk = bytes(info.scriptPubKey)

# Second path: BIP 341 tagged hashes written out by hand.
def th(tag, m):
    t = hashlib.sha256(tag.encode()).digest(); return hashlib.sha256(t + t + m).digest()
def leaf(ver, sc): sc = bytes(sc); return th("TapLeaf", bytes([ver, len(sc)]) + sc)  # all scripts < 253 bytes
def branch(a, b): return th("TapBranch", min(a, b) + max(a, b))
root2 = branch(leaf(0xc2, s1), branch(leaf(0xc2, s2), leaf(0xc4, s3)))
assert root2 == info.merkle_root, "two reference paths disagree"
assert spk == b"\x52\x20" + root2

print("ROOT", root2.hex())
print("SPK", spk.hex())
for hrp, name in (("tb", "signet"), ("bcrt", "regtest")):
    print("ADDR", name, encode_segwit_address(hrp, 2, root2))
# Taproot-leaf-version counterfactual (what a 0xc0 leaf hash would give), for the mutant M1.
alt = branch(leaf(0xc0, s1), branch(leaf(0xc0, s2), leaf(0xc0, s3)))
print("ALT_ROOT_C0", alt.hex())
# Checksum-variant check: the same v2 program with the BIP 173 (bech32) checksum keeps the
# tb1z prefix (as bc1z on mainnet) that the shipped tests check, and the node framework's decoder refuses it.
from test_framework.segwit_addr import bech32_encode, convertbits, Encoding, decode_segwit_address
for hrp in ("tb",):
    a = bech32_encode(Encoding.BECH32, hrp, [2] + convertbits(root2, 8, 5))
    print("BECH32_VARIANT", hrp, a, "prefix_ok", a.startswith(hrp + "1z"), "node_decode", decode_segwit_address(hrp, a))
