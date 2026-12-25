#!/usr/bin/env python3
"""Static byte-layout model for FND-186940 (no upstream C compiled or run).

Layout taken from p521/src/modules/musig/keyagg_impl.h L18-27 and
p521/src/p521_impl.h L274-276 / p521/src/group_impl.h L863-873.
"""

MAGIC = bytes([0xF4, 0xAD, 0xBB, 0x52])
P = (1 << 521) - 1
FE_BYTES = 66
CACHE_BYTES = 398


def be66(v):
    return int(v).to_bytes(FE_BYTES, "big")


def cache_save(cache, pk_x, pk_y, second_x, pks_hash, tweak):
    out = bytearray(398)
    out[0:4] = MAGIC
    off = 4
    out[off:off + 132] = be66(pk_x) + be66(pk_y); off += 132
    out[off:off + 132] = second_x; off += 132
    out[off:off + 64] = pks_hash; off += 64
    out[off:off + 66] = tweak
    assert off + 66 == CACHE_BYTES
    cache[:] = out


def pubkey_save(x, y):
    # secp521r1_pubkey_save -> p521_ge_to_bytes: BE66(x) || BE66(y)
    return be66(x) + be66(y)


def main():
    print("cache layout: magic[0:4] pk[4:136] second_pk[136:268] pks_hash[268:332] tweak[332:398]")
    # Any valid field element x satisfies 0 <= x <= p-1 < 2^521, so the
    # leading byte of BE66(x) is 0x00 or 0x01.
    for label, x in [("x=0", 0), ("x=p-1", P - 1)]:
        b = be66(x)
        assert b[0] in (0x00, 0x01)
        print(f"{label}: BE66(x)[0]={b[0]:#04x} magic[0]={MAGIC[0]:#04x} differ={b[0] != MAGIC[0]}")

    # Concrete overlap: agg_pk at cache->data+0 (132-byte write at offset 0).
    cache = bytearray(CACHE_BYTES)
    cache_save(cache, P - 1, P - 2, b"\x00" * 66, b"\x11" * 64, b"\x22" * 66)
    print("after cache_save: magic ok =", cache[0:4] == MAGIC)
    agg = bytearray(132)
    agg[:] = pubkey_save(P - 1, P - 2)
    cache[0:132] = agg  # secp521r1_pubkey_save(agg_pk, &cache_i.pk) with agg_pk == cache
    print("after pubkey_save at offset 0:")
    print("  cache[0:4] =", cache[0:4].hex(), "magic =", MAGIC.hex())
    print("  cache_load memcmp(magic) == 0:", cache[0:4] == MAGIC)
    print("  agg_pk bytes intact (equal to BE66(x)||BE66(y)):", cache[0:132] == agg)
    # Disjoint control.
    cache2 = bytearray(CACHE_BYTES)
    cache_save(cache2, P - 1, P - 2, b"\x00" * 66, b"\x11" * 64, b"\x22" * 66)
    agg2 = bytearray(132)
    agg2[:] = pubkey_save(P - 1, P - 2)
    print("disjoint control: magic ok =", cache2[0:4] == MAGIC, "agg ok =", bytes(agg2) == pubkey_save(P - 1, P - 2))


if __name__ == "__main__":
    main()
