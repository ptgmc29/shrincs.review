#!/usr/bin/env python3
"""Independent byte-layout model of secp521r1_musig_partial_sig_parse and
secp521r1_musig_partial_sig_serialize (p521/src/modules/musig/session_impl.h
L214-225, L299-327 at rbitcoin-org/libsecp521r1 commit 5576d1da62).

Mirrors only the byte layout and control flow of the pinned text:
  struct secp521r1_musig_partial_sig { unsigned char data[70]; }  (header L55-57)
  magic 0xeb 0xfb 0x1a 0x52 at data[0..3], scalar BE66 at data[4..69]  (L214-225)
  BE66(v) = 66-byte big-endian of v (get_b66 L242-250 / set_b66 L209-224)
No upstream C is compiled or executed.
"""
MAGIC = bytes([0xeb, 0xfb, 0x1a, 0x52])
N = 0x01fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409


def be66(v):
    return v.to_bytes(66, 'big')


def set_b66(bin66):
    """Returns (scalar, overflow) following p521_scalar_set_b66 L209-224."""
    v = int.from_bytes(bin66, 'big')
    hi = v >> 521
    w = v & ((1 << 521) - 1)
    overflow = 1 if (hi != 0 or w >= N) else 0
    # set_b66_wide folds hi and reduces mod n; with overflow 1 the caller returns 0
    return (w % N), overflow


def parse(sig, in66):
    """secp521r1_musig_partial_sig_parse L299-313 on a mutable 70-byte buffer `sig`
    and a 66-byte view `in66` (a bytes-like view that may alias sig)."""
    # ARG_CHECK(sig != NULL) at L303
    sig[0:70] = b'\x00' * 70                                  # memset(sig, 0, sizeof(*sig)) L304
    # ARG_CHECK(in66 != NULL) at L305
    data = bytes(in66)                                        # observe in66 after the clear
    s, overflow = set_b66(data)                               # L307
    if overflow:                                              # L308-310
        return 0, None, bytes(sig)
    sig[0:4] = MAGIC                                          # p521_musig_partial_sig_save L214-217
    sig[4:70] = be66(s)
    return 1, s, bytes(sig)                                   # L311-312


def serialize(sig, out66):
    """secp521r1_musig_partial_sig_serialize L315-327 on a mutable 66-byte view `out66`
    that may alias sig."""
    out66[0:66] = b'\x00' * 66                                # memset(out66, 0, 66) L319
    if bytes(sig[0:4]) != MAGIC:                              # p521_musig_partial_sig_load L219-225
        return 0, None, bytes(sig)
    s, overflow = set_b66(bytes(sig[4:70]))                   # scalar set_b66 L222
    if overflow:
        return 0, None, bytes(sig)
    out66[0:66] = be66(s)                                     # p521_scalar_get_b66 L325
    return 1, s, bytes(out66)


if __name__ == '__main__':
    val = 7
    good = MAGIC + be66(val)
    print('control: valid partial sig struct = magic||BE66(7):', good[:8].hex(), '...', good[-4:].hex())

    # Alias case 1: in66 is the same 70-byte buffer as sig (in66 == sig->data, offset 0)
    buf = bytearray(good)
    in66 = memoryview(buf)[0:66]        # 66-byte input view at offset 0 (aliases sig)
    ret, s, out = parse(buf, in66)
    print('alias parse (in66 == sig->data): ret=%d scalar=%s' % (ret, '0' if s == 0 else s))
    print('  bytes after call:', out[:8].hex(), '...', out[-4:].hex())
    print('  equals magic||BE66(0):', out == MAGIC + be66(0), '; differs from caller input:', out != good)

    # Alias case 2: in66 == (const unsigned char *)sig, same 66 bytes at offset 0
    buf2 = bytearray(good)
    ret2, s2, out2 = parse(buf2, memoryview(buf2)[0:66])
    print('alias parse (in66 == sig): ret=%d scalar=%s equal_to_case1=%s' % (ret2, '0' if s2 == 0 else s2, out2 == out))

    # Control: disjoint 66-byte input buffer
    buf3 = bytearray(70)
    ret3, s3, out3 = parse(buf3, good[4:70])
    print('control parse (disjoint in66): ret=%d scalar=%d saved==magic||BE66(7):%s' % (ret3, s3, out3 == good))

    # Serialize alias: out66 is the 66-byte scalar field inside sig (sig->data + 4)
    sbuf = bytearray(good)
    view = memoryview(sbuf)[4:70]
    sret, ss, sout = serialize(sbuf, view)
    print('alias serialize (out66 == sig->data+4): ret=%d scalar=%s out66==zeros:%s struct==magic||zeros:%s'
          % (sret, ss, bytes(view) == b'\x00' * 66, bytes(sbuf) == MAGIC + be66(0)))
    # Serialize control: disjoint output buffer
    ob = bytearray(66)
    sret2, ss2, _ = serialize(good, ob)
    print('control serialize (disjoint out66): ret=%d scalar=%d out66==BE66(7):%s' % (sret2, ss2, bytes(ob) == be66(7)))
    # Serialize alias at the struct start zeroes the magic and fails closed
    sbuf2 = bytearray(good)
    sret3, ss3, _ = serialize(sbuf2, memoryview(sbuf2)[0:66])
    print('serialize overlap at sig->data+0: ret=%d (magic zeroed, fails closed)' % sret3)
