#!/usr/bin/env python3
"""Byte-layout model for FND-184598 (static reading only; no upstream C run)."""
MAGIC = bytes([0xf4, 0xad, 0xbb, 0x52])
KEYAGG_CACHE_LEN = 398
PARTIAL_SIG_LEN = 70


def make_cache():
    b = bytearray([0x11] * KEYAGG_CACHE_LEN)
    b[0:4] = MAGIC
    # pk x at 4..69, pk y at 70..135 (nonzero)
    b[70:136] = bytes(range(1, 67))
    # second_pk y at 202..267 (nonzero)
    b[202:268] = bytes(range(1, 67))
    return b


def magic_ok(b):
    return bytes(b[0:4]) == MAGIC


def y_is_zero(b, pk_off=4):
    return all(x == 0 for x in b[pk_off + 66:pk_off + 132])


for off in (0, 70):
    b = make_cache()
    print("offset %d before: magic_ok=%s y_zero=%s" % (off, magic_ok(b), y_is_zero(b)))
    b[off:off + PARTIAL_SIG_LEN] = bytes(PARTIAL_SIG_LEN)  # memset(partial_sig,0,70) at L604
    print("offset %d after : magic_ok=%s y_zero=%s" % (off, magic_ok(b), y_is_zero(b)))

# Control: disjoint 70-byte partial_sig output.
c = make_cache()
out = bytearray(PARTIAL_SIG_LEN)
out[0:PARTIAL_SIG_LEN] = bytes(PARTIAL_SIG_LEN)
print("disjoint control: magic_ok=%s y_zero=%s" % (magic_ok(c), y_is_zero(c)))
