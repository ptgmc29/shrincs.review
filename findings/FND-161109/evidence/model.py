#!/usr/bin/env python3
"""Independent byte-layout model for secp521r1_musig_partial_sig_agg pointer overlap.

Uses only Python stdlib. Models a caller workspace where sig132 (132 bytes)
starts at offset 0 and the partial_sigs pointer array starts at offset 128
(one 8-byte entry on a 64-bit layout), then applies the L726 memset of 132
bytes and follows the L736-746 load/sum/save sequence.
"""
import hashlib
import struct

N = sum(limb << (64 * i) for i, limb in enumerate([
    0xbb6fb71e91386409, 0x3bb5c9b8899c47ae, 0x7fcc0148f709a5d0,
    0x51868783bf2f966b, 0xfffffffffffffffa, 0xffffffffffffffff,
    0xffffffffffffffff, 0xffffffffffffffff, 0x00000000000001ff]))
MAGIC_SESSION = bytes.fromhex('9dede953')
MAGIC_PARTIAL = bytes.fromhex('ebfb1a52')
# G from NIST P-521, used here only to build a valid fin_nonce field.
GX = int('00C6858E06B70404E9CD9E3ECB662395B4429C648139053FB521F828AF606B4D3DBAA14B5E77EFE75928FE1DC127A2FFA8DE3348B3C1856A429BF97E7E31C2E5BD66', 16)
GY = int('011839296A789A3BC0045C8A5FB42C7D1BD998F54449579B446817AFBD17273E662C97EE72995EF42640C550B9013FAD0761353C7086A272C24088BE94769FD16650', 16)


def b66(v):
    return int(v).to_bytes(66, 'big')


def packed66(pt):
    out = bytearray(b66(pt[0]))
    if pt[1] & 1:
        out[0] |= 0x80
    return bytes(out)


def make_partial(scalar):
    obj = bytearray(MAGIC_PARTIAL + b66(scalar))
    assert len(obj) == 70
    return bytes(obj)


def load_partial(obj):
    assert len(obj) >= 70
    assert obj[0:4] == MAGIC_PARTIAL
    s = int.from_bytes(obj[4:70], 'big')
    assert s < N
    return s


def make_session(tweak_term):
    data = bytearray(398)
    data[0:4] = MAGIC_SESSION
    data[4:136] = b66(GX) + b66(GY)
    data[136:202] = b66(1)        # noncecoef
    data[202:268] = b66(2)        # challenge
    data[268:334] = b66(tweak_term)
    # pre_ctx_hash and bound_ctx_hash remain zero
    return bytes(data)


def load_session(data):
    assert len(data) == 398
    assert data[0:4] == MAGIC_SESSION
    x = int.from_bytes(data[4:70], 'big')
    y = int.from_bytes(data[70:136], 'big')
    assert x < (1 << 521) - 1 and y < (1 << 521) - 1 and y != 0
    noncecoef = int.from_bytes(data[136:202], 'big')
    challenge = int.from_bytes(data[202:268], 'big')
    tweak_term = int.from_bytes(data[268:334], 'big')
    assert noncecoef < N and challenge < N and tweak_term < N
    return tweak_term


def main():
    tweak_term = 5
    s_intended = 7
    s_unintended = 3
    session = make_session(tweak_term)
    assert load_session(session) == tweak_term

    # Two valid partial-signature objects at synthetic addresses whose low
    # 32 bits differ by 0x100; the clear zeroes the low 32 bits of the pointer.
    addr_s1 = 0x00007f0000000100
    addr_s0 = 0x00007f0000000000
    sig1 = make_partial(s_intended)
    sig0 = make_partial(s_unintended)
    assert load_partial(sig1) == s_intended and load_partial(sig0) == s_unintended

    # Workspace: sig132 at 0..131, partial_sigs[0] (8-byte pointer) at 128..135.
    buf = bytearray(136)
    struct.pack_into('<Q', buf, 128, addr_s1)
    ptr_before = struct.unpack_from('<Q', buf, 128)[0]
    # session_impl.h:726 memset(sig132, 0, 132)
    buf[0:132] = b'\x00' * 132
    ptr_after = struct.unpack_from('<Q', buf, 128)[0]
    assert ptr_before == addr_s1 and ptr_after == addr_s0
    assert ptr_after != 0

    # L736-742: one iteration, partial_sigs[0] resolves to addr_s0.
    chosen = sig0 if ptr_after == addr_s0 else sig1
    s = (tweak_term + load_partial(chosen)) % N
    s_expected = (tweak_term + load_partial(sig1)) % N
    assert s == 8 and s_expected == 12 and s != s_expected

    # L745-746: output packed66(fin_nonce) || BE66(s).
    out_actual = packed66((GX, GY)) + b66(s)
    out_expected = packed66((GX, GY)) + b66(s_expected)
    assert len(out_actual) == 132 and out_actual != out_expected
    print('workspace_len=136 sig132_offset=0 partial_sigs_offset=128')
    print('pointer_before=', hex(ptr_before), struct.pack('<Q', ptr_before).hex())
    print('pointer_after =', hex(ptr_after), struct.pack('<Q', ptr_after).hex())
    print('pointer_after_nonnull=', ptr_after != 0)
    print('tweak_term=', tweak_term, 's_intended=', s_intended,
          's_unintended=', s_unintended)
    print('aggregate_s_expected=', s_expected, 'aggregate_s_actual=', s)
    print('s_differs=', s != s_expected)
    print('out_sha256_expected=', hashlib.sha256(out_expected).hexdigest())
    print('out_sha256_actual  =', hashlib.sha256(out_actual).hexdigest())
    print('session_load_passes_unmodified=', load_session(session) == tweak_term)
    print('return_1_path: partial_sigs[0] nonnull, session_load ok, scalar sum ok ->',
          ptr_after != 0 and s < N)


if __name__ == '__main__':
    main()
