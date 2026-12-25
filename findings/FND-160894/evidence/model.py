#!/usr/bin/env python3
"""Byte-layout model for secp521r1_musig_pubkey_ec_tweak_add aliasing.

Pure Python standard library: models the 132-byte output_pubkey buffer sharing
storage with the 66-byte tweak66 input, the L185 memset, the L192 scalar parse,
the L196 zero-tweak pubkey tweak (P + 0*G = P), and the L199/L200 cache update.
No upstream C code was compiled or executed.
"""

N = (1 << 521) - 1 - (1 << 0)  # placeholder replaced below

# P-521 group order n (gcd(2^521 - 1) with cofactor 1; Mersenne prime p = 2^521-1)
P = (1 << 521) - 1
# n is the order of the P-521 base point; use the standard constant.
N = int(
    "01fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffa"
    "51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409",
    16,
)
assert 0 < N < (1 << 521)


def be66_int(b: bytes) -> int:
    assert len(b) == 66
    return int.from_bytes(b, "big")


def set_b66(b: bytes):
    """Mirror p521_scalar_set_b66 overflow predicate: top 9 bits zero and w < n."""
    v = be66_int(b)
    hi = v >> 512
    ov = int(hi != 0 or v >= N)
    return v, ov


def main():
    # One caller-chosen 132-byte output_pubkey buffer. The first 66 bytes hold
    # the caller's tweak66 = BE66(5); bytes 66..131 are arbitrary marker bytes.
    buf = bytearray([0xAA] * 132)
    tweak = (5).to_bytes(66, "big")
    buf[0:66] = tweak
    print("layout: output_pubkey->data = 132 bytes; tweak66 = data[0:66]")
    print("caller tweak66 first byte/last byte: 0x%02x / 0x%02x" % (buf[0], buf[65]))
    print("caller tweak value: %d (overflow=%d)" % set_b66(bytes(buf[0:66])))

    # L185: memset(output_pubkey, 0, sizeof(*output_pubkey)) == 132 zero bytes.
    buf[0:132] = bytes(132)
    after = bytes(buf[0:66])
    print("after L185 memset: tweak66 bytes all zero =", after == bytes(66))
    v, ov = set_b66(after)
    print("after clear: parsed tweak value=%d overflow=%d (zero is canonical)" % (v, ov))

    # L196: p521_eckey_pubkey_tweak_add(cache_i.pk, t) computes 1*P + t*G with
    # t = 0: p521_ecmult sets bits_na=1 for na=1, bits_ng=0 for t=0 and returns
    # the finite input point P (not infinity), so the helper returns 1.
    finite_input = True
    tweak_applied = (v % N) != 0
    helper_ret = 1 if (finite_input and ov == 0) else 0
    print("L196 helper return (nonzero valid key, t=0):", helper_ret)
    print("tweak actually applied (expected %d): %s" % (5, tweak_applied))

    # L199: cache_i.tweak += 0 (unchanged); L200 save cache; L201-202 if
    # output_pubkey != NULL save untweaked cache_i.pk; L204 return 1.
    print("L199 tweak accumulator increment:", v)
    print("L204 return value:", helper_ret)
    print("result: caller asked tweak=5, got return 1 with untweaked key and unchanged cache")

    # Sweep valid start offsets of tweak66 inside the 132-byte object: offsets
    # 0..66 keep all 66 tweak bytes inside the memset range, so the parsed tweak
    # is 0 (start 0) or a partially cleared value (start 1..66, first bytes zero).
    weird = 0
    for off in range(0, 67):
        b = bytearray([0x11] * 132)
        b[off:off + 66] = (0x123456789ABCDEF).to_bytes(66, "big")
        before, _ = set_b66(bytes(b[off:off + 66]))
        b[0:132] = bytes(132)
        after_v, ov2 = set_b66(bytes(b[off:off + 66]))
        if after_v != before and ov2 == 0:
            weird += 1
    print("offsets 0..66 where cleared tweak parses canonical (ov=0) and differs:", weird)


if __name__ == "__main__":
    main()
