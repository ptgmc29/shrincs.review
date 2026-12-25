#!/usr/bin/env python3
"""Byte-layout model for finding FND-181949 (no upstream code run)."""
pubnonce_magic = bytes([0xf5, 0x7a, 0x3d, 0x52])
N = 268

# One 268-byte object used as pubnonce[0] and as the aggnonce output.
buf = bytearray(pubnonce_magic) + bytearray(N - 4)
buf[4] = 0x01      # point1 x marker
buf[136] = 0x01    # point2 x marker
print("before: magic_intact", bytes(buf[:4]) == pubnonce_magic, "len", len(buf))
buf[0:N] = b"\x00" * N  # memset(aggnonce, 0, sizeof(*aggnonce))
print("after: magic_intact", bytes(buf[:4]) == pubnonce_magic,
      "pubnonce_load_magic_arg_check", bytes(buf[:4]) != pubnonce_magic,
      "point1_nonzero", any(buf[4:136]), "point2_nonzero", any(buf[136:268]))
