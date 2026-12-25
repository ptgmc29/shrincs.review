#!/usr/bin/env python3
"""Byte-layout model for FND-184507 (static reading only; no upstream C run)."""
PUBKEY_LEN = 132
KEYAGG_CACHE_LEN = 398


def y_is_zero(buf, offset=0):
    # secp521r1_pubkey_load reads y from data[66..131].
    return all(b == 0 for b in buf[offset + 66:offset + PUBKEY_LEN])


def show(name, buf, pubkey_off):
    print("%s: y all-zero after clear = %s" % (name, y_is_zero(buf, pubkey_off)))


# Scenario A: one 132-byte buffer is both pubkeys[0] and agg_pk.
a = bytearray([0x01] * PUBKEY_LEN)
a[66:132] = bytes(range(1, 67))  # nonzero y
print("A before: y all-zero =", y_is_zero(a, 0))
a[0:PUBKEY_LEN] = bytes(PUBKEY_LEN)   # memset(agg_pk, 0, 132) at keyagg_impl.h:107
show("A after memset(agg_pk,0,132)", a, 0)

# Scenario B: 398-byte keyagg_cache buffer holds pubkeys[0] at offset 0.
b = bytearray([0x02] * KEYAGG_CACHE_LEN)
b[66:132] = bytes(range(1, 67))
print("B before: y all-zero =", y_is_zero(b, 0))
b[0:KEYAGG_CACHE_LEN] = bytes(KEYAGG_CACHE_LEN)  # memset(keyagg_cache, 0, 398) at :108
show("B after memset(keyagg_cache,0,398)", b, 0)

# Scenario C: 398-byte keyagg_cache buffer holds pubkeys[0] at offset 132.
c = bytearray([0x03] * KEYAGG_CACHE_LEN)
c[132 + 66:132 + 132] = bytes(range(1, 67))
print("C before: y all-zero =", y_is_zero(c, 132))
c[0:KEYAGG_CACHE_LEN] = bytes(KEYAGG_CACHE_LEN)
show("C after memset(keyagg_cache,0,398)", c, 132)

# Scenario D (control): disjoint outputs; pubkeys[0] untouched.
d = bytearray([0x04] * PUBKEY_LEN)
d[66:132] = bytes(range(1, 67))
out = bytearray(KEYAGG_CACHE_LEN)
out[0:KEYAGG_CACHE_LEN] = bytes(KEYAGG_CACHE_LEN)
show("D disjoint control", d, 0)
