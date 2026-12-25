#!/usr/bin/env python3
"""Byte-layout model for FND-182941.

Models the 398-byte keyagg cache layout (keyagg_impl.h L20-27), the all-zero
check on session_secrand32 (session_impl.h L352-357), and the 32-byte
memclear_explicit at L426 with session_secrand32 = cache->data + 268.
Marker bytes stand in for the real field values.
"""

CACHE = 398
MAGIC = 0
PK = 4
SECOND = 136
PKSHASH = 268
TWEAK = 332
RAND_OFF = 268

assert PK + 132 == SECOND
assert SECOND + 132 == PKSHASH
assert PKSHASH + 64 == TWEAK
assert TWEAK + 66 == CACHE

buf = bytearray(CACHE)
buf[0:4] = b"MAGC"
buf[PK:PK + 132] = bytes([0x11]) * 132
buf[SECOND:SECOND + 132] = bytes([0x22]) * 132
buf[PKSHASH:PKSHASH + 64] = bytes([0x33]) * 64
buf[TWEAK:TWEAK + 66] = bytes([0x44]) * 66
saved = bytes(buf)

# L352-357: the 32 bytes at session_secrand32 must not all be zero.
rand = bytes(buf[RAND_OFF:RAND_OFF + 32])
print("session_secrand32 = cache->data + %d, bytes %d..%d" % (RAND_OFF, RAND_OFF, RAND_OFF + 31))
print("randomness nonzero:", any(rand), "-> accepted by L352-357")

# L426 secp256k1_memclear_explicit(session_secrand32, 32).
buf[RAND_OFF:RAND_OFF + 32] = bytes(32)

print("magic unchanged:", bytes(buf[MAGIC:MAGIC + 4]) == saved[MAGIC:MAGIC + 4])
print("pk unchanged:", bytes(buf[PK:PK + 132]) == saved[PK:PK + 132])
print("second_pk unchanged:", bytes(buf[SECOND:SECOND + 132]) == saved[SECOND:SECOND + 132])
print("tweak unchanged:", bytes(buf[TWEAK:TWEAK + 66]) == saved[TWEAK:TWEAK + 66])
print("pks_hash[0:32] zeroed:", all(b == 0 for b in buf[PKSHASH:PKSHASH + 32]))
print("pks_hash[32:64] intact:", bytes(buf[PKSHASH + 32:PKSHASH + 64]) == saved[PKSHASH + 32:PKSHASH + 64])
print("pks_hash changed:", bytes(buf[PKSHASH:PKSHASH + 64]) != saved[PKSHASH:PKSHASH + 64])
# Cache load: magic matches, pk and second_pk are valid canonical points,
# pks_hash is copied without validation, tweak is canonical with overflow 0.
print("cache load reads altered pks_hash:", bytes(buf[PKSHASH:PKSHASH + 64]) != saved[PKSHASH:PKSHASH + 64])
