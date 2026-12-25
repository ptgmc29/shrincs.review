#!/usr/bin/env python3
"""Byte-layout model for finding FND-182592 (no upstream code run).

secp521r1_musig_nonce_process: memset(session, 0, 398) at session_impl.h:528
runs before the optional adaptor pubkey load at :540.  A secp521r1_pubkey is
132 bytes: data[0..65] = x, data[66..131] = y.  secp521r1_pubkey_load
(p521_impl.h:262-272) rejects y == 0 through ARG_CHECK(0).
"""
SESSION = 398
PUBKEY = 132
P = (1 << 521) - 1


def pubkey_load_arg_check_0(pubkey_bytes):
    """Mirror of p521_impl.h:264-268 for a pubkey object."""
    x = int.from_bytes(bytes(pubkey_bytes[0:66]), "big")
    y = int.from_bytes(bytes(pubkey_bytes[66:132]), "big")
    return (x >= P) or (y >= P) or (y == 0)


for offset in (0, 136):
    session = bytearray(SESSION)
    view = memoryview(session)[offset:offset + PUBKEY]
    view[0] = 0x01       # x marker: 2^520 < p
    view[66] = 0x01      # y marker: 2^520 < p, nonzero
    before = pubkey_load_arg_check_0(view)
    session[0:SESSION] = b"\x00" * SESSION   # memset(session, 0, 398) L528
    after = pubkey_load_arg_check_0(view)
    print("offset", offset,
          "before_arg_check_0", before,
          "adaptor_fully_zeroed", all(b == 0 for b in view),
          "after_arg_check_0", after)
print("=> after the clear pubkey_load hits ARG_CHECK(0) (default abort; returning callback yields 0)")
