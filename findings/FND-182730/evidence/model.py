#!/usr/bin/env python3
"""Byte-layout model for finding FND-182730 (no upstream code run).

secp521r1_musig_nonce_gen_counter: memset(secnonce, 0, 317) at
session_impl.h:454 and memset(pubnonce, 0, 268) at :456 run before the
keyagg_cache is passed to secp521r1_musig_nonce_gen at :477.  A keyagg_cache
is 398 bytes with magic 0xf4adbb52 at data[0..3] (keyagg_impl.h:18,33).
pubnonce is 268 bytes; secnonce is 317 bytes.
"""
CACHE_MAGIC = bytes([0xf4, 0xad, 0xbb, 0x52])
CACHE = 398
PUBNONCE = 268
SECNONCE = 317


def magic_intact(buf):
    return bytes(buf[0:4]) == CACHE_MAGIC


for name, out_len in (("pubnonce", PUBNONCE), ("secnonce", SECNONCE)):
    cache = bytearray(CACHE_MAGIC) + bytearray(CACHE - 4)
    cache[4] = 0x01
    before = magic_intact(cache)
    # memset(out, 0, out_len) at L454/L456 with out overlapping cache at offset 0
    cache[0:out_len] = b"\x00" * out_len
    after = magic_intact(cache)
    print(name, "memset_bytes", out_len,
          "magic_intact_before", before,
          "cache_magic_intact_after", after,
          "keyagg_cache_load_arg_check_0", not after)
print("=> keyagg_impl.h:33 ARG_CHECK(memcmp(ptr, magic, 4) == 0) fails")
