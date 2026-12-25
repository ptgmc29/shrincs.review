#!/usr/bin/env python3
"""Static byte-offset model for secp521r1_musig_partial_sig_agg
(session_impl.h L719-748 at 5576d1da62415864b2046e0e208ad63f89d95258).

Pinned-source inspection only; nothing upstream was compiled or run.
"""
P = 2 ** 521 - 1
N_LIMBS = [0xbb6fb71e91386409, 0x3bb5c9b8899c47ae, 0x7fcc0148f709a5d0,
           0x51868783bf2f966b, 0xfffffffffffffffa, 0xffffffffffffffff,
           0xffffffffffffffff, 0xffffffffffffffff, 0x00000000000001ff]
N = sum(w << (64 * i) for i, w in enumerate(N_LIMBS))
assert N < P

MAGIC = bytes([0xeb, 0xfb, 0x1a, 0x52])  # p521_musig_partial_sig_magic
PARTIAL_SIZE = 70  # secp521r1_musig_partial_sig data[70]
LAYOUT = {
    "magic": (0, 4),
    "s": (4, 70),
}
assert sum(b - a for a, b in LAYOUT.values()) == PARTIAL_SIZE

# L726: memset(sig132, 0, 132) with sig132 = partial_sig->data + 4.
out = 4
clear = (out, out + 132)
assert clear == (4, 136)
assert set(range(*LAYOUT["magic"])).isdisjoint(range(*clear))
assert set(range(*LAYOUT["s"])).issubset(range(*clear))
assert clear[1] - PARTIAL_SIZE == 66  # 66 bytes past the 70-byte object

# L739 -> p521_musig_partial_sig_load: magic survives, zero s parses overflow 0.
def b66_overflow(b):
    assert len(b) == 66
    hi = ((b[0] << 8) | b[1]) >> 9
    val = int.from_bytes(b, "big")
    return int(hi != 0 or val >= N)

ps = bytearray(PARTIAL_SIZE)
ps[:4] = MAGIC
s0 = 12345678901234567890
ps[4:70] = s0.to_bytes(66, "big")
buf = bytearray(ps) + bytearray(66)  # tail models bytes past the 70-byte object
assert buf[:4] == MAGIC
assert int.from_bytes(buf[4:70], "big") == s0

buf[out:out + 132] = bytes(132)
assert buf[:4] == MAGIC                        # magic untouched
assert buf[4:70] == bytes(66)                  # s cleared
assert buf[70:136] == bytes(66)                # 66 bytes past the object cleared
s_field_zeroed = buf[4:70] == bytes(66)
assert b66_overflow(bytes(buf[4:70])) == 0     # zero scalar reloads accepted
assert int.from_bytes(buf[4:70], "big") == 0   # term becomes 0

# Scalar sum (L735-742 mod n): tweak_term + sum(partial_sigs).
tweak_term = 5
other_terms = [7]
s_correct = (tweak_term + s0 + sum(other_terms)) % N
s_returned = (tweak_term + 0 + sum(other_terms)) % N
assert s_returned != s_correct
assert s_returned == tweak_term + sum(other_terms)

# L745-746: write packed66(fin_nonce) || BE66(s) into sig132 = data+4.
fin_nonce_packed = bytes([0x01]) + bytes(range(65))  # canonical packed66-shaped bytes
s_be = s_returned.to_bytes(66, "big")
buf[4:4 + 66] = fin_nonce_packed
buf[70:70 + 66] = s_be
assert buf[:4] == MAGIC
assert buf[4:70] == fin_nonce_packed          # partial_sig s field overwritten
assert buf[70:136] == s_be                    # 66 bytes past object = aggregate s
assert len(buf) == 136

print("partial_sig_size", PARTIAL_SIZE)
print("layout", LAYOUT, "magic", MAGIC.hex())
print("memset_range", list(clear), "oob_past_object", clear[1] - PARTIAL_SIZE)
print("magic_survives", buf[:4] == MAGIC, "s_field_zeroed_before_write", s_field_zeroed)
print("zero_scalar_overflow", b66_overflow(bytes(66)))
print("tweak_term", tweak_term, "s0", s0, "partial_sigs[0]_term_after", 0)
print("s_returned", s_returned, "s_correct", s_correct, "differs", s_returned != s_correct)
print("final_partial_sig_field_eq_fin_nonce_prefix", buf[4:70] == fin_nonce_packed)
print("final_bytes_70_136_eq_s_be", buf[70:136] == s_be)
print("model_ok")
