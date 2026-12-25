#!/usr/bin/env python3
"""Reproducer for FND-154458 (TASK-113441):
Verifies that shrincs_sf_leaf_select and shrincs_sign accept bool and float
state_ctr values without runtime integer type checks.
"""
import hashlib
import os
import sys

# Locate pinned impl/shrincs.py (blob 414ed01cf03ab909cc4c3e1e248b890a33d9b04b)
CANDIDATES = [
    os.environ.get("SHRINCS_BIP_DIR", ""),
    "/home/glovebox/.gemini/antigravity-cli/brain/15669490-b7fb-4750-bc15-593a0c7690b7/scratch/bip",
]
for d in CANDIDATES:
    if d and os.path.isfile(os.path.join(d, "impl", "shrincs.py")):
        sys.path.insert(0, d)
        break

from impl import shrincs  # type: ignore

# Verify pinned blob hash
src_path = os.path.abspath(shrincs.__file__)
raw = open(src_path, "rb").read()
blob = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
assert blob == "414ed01cf03ab909cc4c3e1e248b890a33d9b04b", f"Unexpected blob {blob}"
print(f"Verified impl/shrincs.py git blob: {blob}")

seed = bytes(48)
sk_u, pk_u = shrincs.shrincs_keygen(seed, bytes([0, 2]))
sk_b, pk_b = shrincs.shrincs_keygen(seed, bytes([1, 2]))

# 1. bool state_ctr silently signs statefully (False -> leaf 0, True -> leaf 1)
for label, sk, pk, struct in [
    ("UXMSS-2", sk_u, pk_u, bytes([0, 2])),
    ("BXMSS-2", sk_b, pk_b, bytes([1, 2])),
]:
    for bval, expected_int in [(False, 0), (True, 1)]:
        sig_bool = shrincs.shrincs_sign(b"msg", b"", sk, bval, None)
        sig_int = shrincs.shrincs_sign(b"msg", b"", sk, expected_int, None)
        assert isinstance(sig_bool, bytes) and sig_bool == sig_int
        assert sig_bool[0] != 255
        assert shrincs.shrincs_verify(b"msg", sig_bool, b"", pk)
        print(f"PASS {label} state_ctr={bval!r} silently produced stateful sig identical to {expected_int} (ind={sig_bool[0]})")

# 2. Exact float matching UXMSS depth (2.0) silently signs statefully!
ls_2f = shrincs.shrincs_sf_leaf_select(bytes([0, 2]), 2.0)
assert ls_2f == (0, 253) and all(type(v) is int for v in ls_2f)
sig_2f = shrincs.shrincs_sign(b"msg", b"", sk_u, 2.0, None)
sig_2i = shrincs.shrincs_sign(b"msg", b"", sk_u, 2, None)
assert isinstance(sig_2f, bytes) and sig_2f == sig_2i and sig_2f[0] == 253
assert shrincs.shrincs_verify(b"msg", sig_2f, b"", pk_u)
print(f"PASS UXMSS-2 state_ctr=2.0 (float) silently produced stateful sig identical to 2 (ind={sig_2f[0]})")

# 3. NaN, +inf, and out-of-range float silently fall back to stateless SLH-DSA!
for fval in [2.5, float("nan"), float("inf")]:
    ls = shrincs.shrincs_sf_leaf_select(bytes([0, 2]), fval)
    assert ls is None, f"Expected None for {fval!r}, got {ls!r}"
    print(f"PASS UXMSS-2 leaf_select({fval!r}) returned None -> silent stateless fallback")

sig_nan = shrincs.shrincs_sign(b"msg", b"", sk_u, float("nan"), None)
assert isinstance(sig_nan, bytes) and len(sig_nan) == 5777 and sig_nan[0] == 255
assert shrincs.shrincs_verify(b"msg", sig_nan, b"", pk_u)
print("PASS UXMSS-2 state_ctr=float('nan') silently fell back to 5777-byte stateless SLH-DSA sig")

# 4. In-range floats (0.0, 1.0, 1.5) return float coordinates and crash in to_bytes()
for label, sk, struct in [("UXMSS-2", sk_u, bytes([0, 2])), ("BXMSS-2", sk_b, bytes([1, 2]))]:
    for fval in [0.0, 1.0, 1.5]:
        ls = shrincs.shrincs_sf_leaf_select(struct, fval)
        assert ls is not None and any(type(v) is float for v in ls), f"Expected float coord for {fval!r}: {ls!r}"
        try:
            shrincs.shrincs_sign(b"msg", b"", sk, fval, None)
            raise AssertionError(f"Expected AttributeError for {label} {fval!r}")
        except AttributeError as e:
            assert "to_bytes" in str(e)
            print(f"PASS {label} state_ctr={fval!r} -> leaf_select={ls!r} -> crash AttributeError: {e}")

print("ALL ASSERTIONS PASSED")
