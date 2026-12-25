#!/usr/bin/env python3
"""Standalone clean-room reproducer for TASK-132387:
notes/000011-bitcoin-upgrade/scripts/shrincs/shrincs.py omits normative
InvalidFxmssStructure validation in shrincs_sign and shrincs_sf_leaf_select.

Usage:
  python3 -I repro.py /path/to/notes/000011-bitcoin-upgrade/scripts/shrincs
  # or set CRYPTO_NOTES_SHRINCS=/path/to/.../scripts/shrincs
"""

import hashlib
import os
import sys
from pathlib import Path

SHRINCS_DIR = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("CRYPTO_NOTES_SHRINCS", "")
if not SHRINCS_DIR or not os.path.isdir(SHRINCS_DIR):
    sys.exit(
        "Usage: python3 -I repro.py <path-to-notes/000011-bitcoin-upgrade/scripts/shrincs> "
        "(or set CRYPTO_NOTES_SHRINCS)"
    )

EXPECTED_BLOB = "979a5807f761dd9f2a8a77135ea5654f4228214f"
raw = (Path(SHRINCS_DIR) / "shrincs.py").read_bytes()
actual_blob = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
assert actual_blob == EXPECTED_BLOB, f"Blob mismatch: {actual_blob} != {EXPECTED_BLOB}"

sys.path.insert(0, SHRINCS_DIR)
import shrincs  # noqa: E402

seed = bytes(range(48))
sk_valid, _ = shrincs.shrincs_keygen(seed, b"\x00\x01")
sl_root, sf_root_valid = sk_valid[48:64], sk_valid[66:82]

# 1. shrincs_keygen rejects all 3 invalid structure classes
for bad in (b"\x00\x00", b"\x01\x00", b"\x02\x01", b"\x02\x02", b"\x01\x41", b"\xff\xff"):
    try:
        shrincs.shrincs_keygen(seed, bad)
        raise AssertionError(f"Expected ValueError for {bad.hex()}")
    except ValueError:
        pass
print("PASS 1: shrincs_keygen rejected all 6 invalid structures")

# 2. Depth zero (0x0000, 0x0100)
for bad in (b"\x00\x00", b"\x01\x00"):
    sk_bad = seed + sl_root + bad + sf_root_valid
    pk_bad = shrincs.shrincs_pubkey_from_seckey(sk_bad)
    assert shrincs.shrincs_sf_leaf_select(bad, 0) == (255, 0)
    sig_sf = shrincs.shrincs_sign(b"msg", b"", sk_bad, 0, None)
    assert len(sig_sf) == 531 and sig_sf[0] == 0xFF
    assert shrincs.shrincs_verify(b"msg", sig_sf, b"", pk_bad) is False
    sig_sl = shrincs.shrincs_sign(b"msg", b"", sk_bad, None, None)
    assert len(sig_sl) == 5777 and shrincs.shrincs_verify(b"msg", sig_sl, b"", pk_bad) is True
print("PASS 2: depth 0 emits 531-byte 0xff stateful sig (verify=False) and 5777-byte stateless sig (verify=True)")

# 3. Unknown shapes (0x0201, 0x0202): layout split between shrincs_sf_leaf_select and fxmss_node
for bad, exp0, exp1 in (
    (b"\x02\x01", (548, True), (548, True)),
    (b"\x02\x02", (548, False), (564, True)),
):
    sf_root_u = shrincs.fxmss_node(seed[:16], 0, 255, seed[32:], bad[0], bad[1])
    sk_bad = seed + sl_root + bad + sf_root_u
    pk_bad = shrincs.shrincs_pubkey_from_seckey(sk_bad)
    s0 = shrincs.shrincs_sign(b"msg", b"", sk_bad, 0, None)
    s1 = shrincs.shrincs_sign(b"msg", b"", sk_bad, 1, None)
    sl = shrincs.shrincs_sign(b"msg", b"", sk_bad, None, None)
    assert (len(s0), shrincs.shrincs_verify(b"msg", s0, b"", pk_bad)) == exp0
    assert (len(s1), shrincs.shrincs_verify(b"msg", s1, b"", pk_bad)) == exp1
    assert len(sl) == 5777 and shrincs.shrincs_verify(b"msg", sl, b"", pk_bad) is True
print("PASS 3: unknown shapes 0x0201/0x0202 split unbalanced selector from balanced fxmss_node")

# 4. Balanced depth > 64 (0x0141)
bad = b"\x01\x41"
sk_bad = seed + sl_root + bad + sf_root_valid
pk_bad = shrincs.shrincs_pubkey_from_seckey(sk_bad)
assert shrincs.shrincs_sf_leaf_select(bad, 2**64) == (190, 2**64)
try:
    shrincs.shrincs_sign(b"msg", b"", sk_bad, 2**64, None)
    raise AssertionError("Expected OverflowError")
except OverflowError:
    pass
sl = shrincs.shrincs_sign(b"msg", b"", sk_bad, None, None)
assert len(sl) == 5777 and shrincs.shrincs_verify(b"msg", sl, b"", pk_bad) is True
print("PASS 4: balanced depth 65 raises OverflowError at state=2**64 and signs statelessly (verify=True)")
