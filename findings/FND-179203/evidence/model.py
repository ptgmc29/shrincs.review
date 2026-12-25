#!/usr/bin/env python3
"""Byte-layout and clear-order model for secp521r1_musig_pubkey_get.

All constants and offsets are taken from the pinned source at
rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258:
  p521/include/secp521r1_musig.h lines 20-22  (secp521r1_musig_keyagg_cache: data[398])
  p521/include/secp521r1.h      lines 89-92  (secp521r1_pubkey: data[132])
  p521/src/modules/musig/keyagg_impl.h lines 18-27 (cache save layout)
  p521/src/modules/musig/keyagg_impl.h lines 165-177 (secp521r1_musig_pubkey_get)

No upstream C code is compiled or executed.
"""

MAGIC = 4
PK = 132
SECOND = 132
PKS_HASH = 64
TWEAK = 66
CACHE = MAGIC + PK + SECOND + PKS_HASH + TWEAK
assert CACHE == 398

OFF_MAGIC = 0
OFF_PK = MAGIC                 # 4
OFF_SECOND = OFF_PK + PK       # 136
OFF_PKS_HASH = OFF_SECOND + SECOND   # 268
OFF_TWEAK = OFF_PKS_HASH + PKS_HASH  # 332
END = OFF_TWEAK + TWEAK              # 398
assert (OFF_MAGIC, OFF_PK, OFF_SECOND, OFF_PKS_HASH, OFF_TWEAK, END) == (0, 4, 136, 268, 332, 398)

PUBKEY = 132
AGG_PK_OFF = OFF_PKS_HASH      # agg_pk = (secp521r1_pubkey *)(cache.data + 268)
assert AGG_PK_OFF == 268

# 1) secp521r1_musig_pubkey_get L169: memset(agg_pk, 0, sizeof(*agg_pk)) clears 132 bytes.
clear_lo, clear_hi = AGG_PK_OFF, AGG_PK_OFF + PUBKEY
assert clear_lo == 268 and clear_hi == 400
print('memset(agg_pk) range: [%d, %d)  len=%d' % (clear_lo, clear_hi, clear_hi - clear_lo))
print('cache object range : [0, %d)' % END)
print('covers pks_hash [%d, %d): %s' % (OFF_PKS_HASH, OFF_TWEAK, clear_lo <= OFF_PKS_HASH and clear_hi >= OFF_TWEAK))
print('covers tweak    [%d, %d): %s' % (OFF_TWEAK, END, clear_lo <= OFF_TWEAK and clear_hi >= END))
print('bytes written past the 398-byte data array: %d  (indices %d..%d)' % (clear_hi - END, END, clear_hi - 1))
print('pk [4,136) and second_pk [136,268) untouched: %s' % (clear_hi <= OFF_SECOND or clear_lo >= OFF_SECOND))
assert clear_hi == END + 2

# 2) After the clear, cache_load (L172) sees pks_hash = 0^64 and tweak = 0^66.
#    scalar_set_b66(0^66) yields overflow 0 (top 7 bits zero, value 0 < n), so the
#    load accepts the cleared cache; pk and second_pk are intact and validated.
tweak_zero = bytes(TWEAK)
hi = ((tweak_zero[0] << 8) | tweak_zero[1]) >> 9
print('reload after clear: tweak overflow hi=%d, value<n: True -> load succeeds' % hi)

# 3) L175: secp521r1_pubkey_save(agg_pk, &cache_i.pk) writes 132 bytes x||y at [268,400).
#    x is bytes 0..65, y bytes 66..131 of pubkey_save output.
def pubkey_save_bytes(x, y):
    assert len(x) == 66 and len(y) == 66
    return x + y

x = bytes([(i * 7 + 3) & 0xFF for i in range(66)])
y = bytes([(i * 11 + 5) & 0xFF for i in range(66)])
pkbytes = pubkey_save_bytes(x, y)
assert len(pkbytes) == 132

pks_hash_after = pkbytes[0:64]          # cache offsets 268..331
tweak_after = pkbytes[64:130]           # cache offsets 332..397
oob_after = pkbytes[130:132]            # cache offsets 398..399 (past the object)
assert len(pks_hash_after) == PKS_HASH and len(tweak_after) == TWEAK and len(oob_after) == 2
print('after save: pks_hash = pk_bytes[0:64]  (64 bytes)')
print('after save: tweak    = pk_bytes[64:130] (66 bytes: x[64],x[65],y[0:64])')
print('after save: bytes %d..%d = pk_bytes[130:132] (y[64],y[65]) written past the cache' % (END, END + 1))
print('pks_hash_after sample:', pks_hash_after[:4].hex(), '...')
print('tweak_after  sample:', tweak_after[:4].hex(), '...')
print('oob_after        :', oob_after.hex())

# 4) A later cache_load of the post-call bytes tests scalar_set_b66 on tweak_after:
#    overflow = (top7bits != 0) | (value >= n); top7bits = tweak_after[0] >> 1.
#    For a random x[64] the overflow flag is zero only when x[64] in {0,1} (~1/128),
#    and otherwise ARG_CHECK(!overflow) rejects the cache. When it does load, pks_hash
#    and tweak are both the pubkey bytes above, not the roster hash and tweak that were
#    saved at L20-26, so derived coefficients/tweak term are wrong.
print('reload after call: overflow = (tweak_after[0] >> 1 != 0) | (value >= n);'
      ' with random x[64], overflow is 0 for %d of 256 byte values' % 2)

# 5) Result returned by secp521r1_musig_pubkey_get is 1 (L176) after the memset and save.
print('return value: 1; output agg_pk holds the cached aggregate key;')
print('the caller cache at [%d,%d) was overwritten and two bytes were written past its end.' % (OFF_PKS_HASH, END))
print('MODEL OK')
