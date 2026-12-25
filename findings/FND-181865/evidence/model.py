#!/usr/bin/env python3
"""Byte-layout model for finding FND-181865 (no upstream code run)."""
cache_magic = bytes([0xf4, 0xad, 0xbb, 0x52])
aggnonce_magic = bytes([0xa8, 0xb7, 0xe8, 0x52])
SESSION = 398

# Case 1: session = keyagg_cache (both 398 bytes); memset(session, 0, 398)
cache = bytearray(cache_magic) + bytearray(SESSION - 4)
cache[4] = 0x01
print("cache_alias: len_before", len(cache))
cache[0:SESSION] = b"\x00" * SESSION
print("cache_alias: magic_intact", bytes(cache[:4]) == cache_magic,
      "cache_load_magic_arg_check", bytes(cache[:4]) != cache_magic)

# Case 2: session = aggnonce (268-byte object); memset(session, 0, 398)
AGGNONCE = 268
agg = bytearray(aggnonce_magic) + bytearray(AGGNONCE - 4)
agg[4] = 0x01
print("aggnonce_alias: len_before", len(agg), "memset_bytes", SESSION,
      "bytes_past_object", SESSION - AGGNONCE)
agg[0:AGGNONCE] = b"\x00" * AGGNONCE
print("aggnonce_alias: magic_intact", bytes(agg[:4]) == aggnonce_magic,
      "aggnonce_load_magic_arg_check", bytes(agg[:4]) != aggnonce_magic)
