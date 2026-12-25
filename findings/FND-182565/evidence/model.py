#!/usr/bin/env python3
"""Byte-layout model for FND-182565.

Independent of upstream C: models the 398-byte keyagg cache layout, the
398-byte save at keyagg_impl.h L157, and the 132-byte agg_pk save at L160
placed at cache->data + 268. Marker bytes stand in for the real field values.
"""

CACHE = 398
PUBKEY = 132
PK_OFF = 4
SECOND_OFF = 136
PKSHASH_OFF = 268
TWEAK_OFF = 332
AGG_OFF = 268  # agg_pk placed at cache->data + 268

assert PK_OFF + 132 == SECOND_OFF
assert SECOND_OFF + 132 == PKSHASH_OFF
assert PKSHASH_OFF + 64 == TWEAK_OFF
assert TWEAK_OFF + 66 == CACHE

# One 400-byte allocation: cache bytes 0..397, two spare bytes 398..399.
buf = bytearray(400)
for i in range(400):
    buf[i] = 0xA0

# L157 p521_musig_keyagg_cache_save: magic, pk, second_pk, pks_hash, tweak.
buf[0:4] = b"MAGC"
buf[PK_OFF:PK_OFF + 132] = bytes([0x11]) * 132       # aggregate pk
buf[SECOND_OFF:SECOND_OFF + 132] = bytes([0x22]) * 132  # second_pk
buf[PKSHASH_OFF:PKSHASH_OFF + 64] = bytes([0x33]) * 64  # pks_hash
buf[TWEAK_OFF:TWEAK_OFF + 66] = bytes([0x44]) * 66      # tweak
saved = bytes(buf[:CACHE])

# L160 secp521r1_pubkey_save(agg_pk, &cache_i.pk), agg_pk = buf + 268.
q = bytes([0x55]) * 132
buf[AGG_OFF:AGG_OFF + 132] = q

print("cache size:", CACHE, "pubkey size:", PUBKEY)
print("agg_pk write range: [%d, %d)" % (AGG_OFF, AGG_OFF + 132))
print("cache object range: [0, %d)" % CACHE)
print("bytes written outside cache object:", max(0, AGG_OFF + 132 - CACHE),
      "at offsets", list(range(CACHE, AGG_OFF + 132)))
print("magic unchanged:", bytes(buf[0:4]) == saved[0:4])
print("pk unchanged:", bytes(buf[PK_OFF:PK_OFF + 132]) == saved[PK_OFF:PK_OFF + 132])
print("second_pk unchanged:",
      bytes(buf[SECOND_OFF:SECOND_OFF + 132]) == saved[SECOND_OFF:SECOND_OFF + 132])
print("pks_hash changed:", bytes(buf[PKSHASH_OFF:PKSHASH_OFF + 64]) != saved[PKSHASH_OFF:PKSHASH_OFF + 64])
print("pks_hash now packed66(Q)[0:64]:",
      bytes(buf[PKSHASH_OFF:PKSHASH_OFF + 64]) == q[0:64])
print("tweak changed:", bytes(buf[TWEAK_OFF:TWEAK_OFF + 66]) != saved[TWEAK_OFF:TWEAK_OFF + 66])
print("tweak now packed66(Q)[64:130]:",
      bytes(buf[TWEAK_OFF:TWEAK_OFF + 66]) == q[64:130])
print("tweak top two bytes are low two bytes of Q.x (Q[64:66]):",
      bytes(buf[TWEAK_OFF:TWEAK_OFF + 2]) == q[64:66])
