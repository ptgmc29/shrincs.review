#!/usr/bin/env python3
"""Static byte-offset model for secp521r1_musig_nonce_gen with an aliased
session_secrand32 (session_impl.h L329-441 at
5576d1da62415864b2046e0e208ad63f89d95258).

Pinned-source inspection only; nothing upstream was compiled or run.
"""
SECNONCE_SIZE = 317
PUBNONCE_SIZE = 268
LAYOUT = {
    "magic": (0, 4),
    "k1": (4, 70),
    "k2": (70, 136),
    "pk": (136, 268),
    "bound_mode": (268, 269),
    "bound_ctx_hash": (269, 301),
    "mac": (301, 317),
}
assert sum(b - a for a, b in LAYOUT.values()) == SECNONCE_SIZE

# L426: secp256k1_memclear_explicit(session_secrand32, 32) with
# session_secrand32 = secnonce->data + 0 inside the 317-byte secnonce object.
clear = (0, 32)
assert set(range(*clear)).issubset(range(SECNONCE_SIZE))
magic_hit = set(range(*LAYOUT["magic"])).issubset(range(*clear))
k1_hit = set(range(4, 32)).issubset(range(*LAYOUT["k1"]))
assert magic_hit and k1_hit

# Before the call the 32 bytes hold fresh nonzero session randomness (L352
# rand_nz must be true), and L423 saves the full 317-byte secnonce.
rand_bytes = bytes([0xA5]) * 32
assert any(rand_bytes)  # rand_nz = !is_zero_array(..., 32) is true
saved = bytearray(SECNONCE_SIZE)
saved[:4] = bytes([0x22, 0x0e, 0xdc, 0x53])  # p521_musig_secnonce_magic
saved[4:70] = bytes([0x7C]) * 66              # k1
saved[70:136] = bytes([0x3D]) * 66            # k2
saved[136:268] = bytes([0x11]) * 132          # pk
saved[268] = 0
saved[269:301] = bytes([0x55]) * 32
saved[301:317] = bytes([0x99]) * 16

# L426 clears the first 32 bytes of the just-saved secnonce.
after = bytearray(saved)
after[0:32] = bytes(32)
assert after[0:4] == bytes(4)                 # magic zeroed
assert after[4:32] == bytes(28)               # first 28 k1 bytes zeroed
assert after[32:70] == bytes([0x7C]) * 38     # rest of k1 survives
assert after[70:317] == saved[70:317]
assert after[:4] != saved[:4]

# Later secnonce_load checks the magic first (session_impl.h L70) and the MAC
# (L84-95); the magic is now 0x00000000, so the saved object is rejected.
magic_ok_after = after[0:4] == bytes([0x22, 0x0e, 0xdc, 0x53])
assert not magic_ok_after
# Even with magic preserved (offset 4), k1 is altered while the MAC over
# data[0..301) is unchanged, so the MAC check fails.
alt = bytearray(saved)
alt[4:36] = bytes(32)
assert alt[0:4] == bytes([0x22, 0x0e, 0xdc, 0x53])
assert alt[4:36] == bytes(32) and alt[36:70] == bytes([0x7C]) * 34
assert alt[301:317] == saved[301:317]

print("secnonce_size", SECNONCE_SIZE, "pubnonce_size", PUBNONCE_SIZE)
print("layout", LAYOUT)
print("clear_range", list(clear), "magic_zeroed", magic_hit, "k1_prefix_zeroed", k1_hit)
print("initial_rand_nonzero", any(rand_bytes))
print("saved_magic", saved[:4].hex(), "after_magic", after[:4].hex())
print("saved_k1_prefix", saved[4:10].hex(), "after_k1_prefix", after[4:10].hex())
print("later_secnonce_load_magic_ok", magic_ok_after)
print("alt_offset4_k1_altered_mac_unchanged", alt[301:317] == saved[301:317])
print("model_ok")
