#!/usr/bin/env python3
"""Byte-layout model for finding FND-181754 (no upstream code run)."""
magic = bytes([0xf4, 0xad, 0xbb, 0x52])

def fresh_cache():
    d = bytearray(magic) + bytearray(398 - 4)
    d[4] = 0x01          # pk.x non-zero marker
    d[70] = 0x01         # pk.y non-zero marker
    d[136] = 0x01        # second_pk.x marker
    d[202] = 0x01        # second_pk.y marker
    d[268] = 0x07        # pks_hash marker
    d[332] = 0x03        # tweak marker
    d[397] = 0x05
    return d

def clear(d, off):
    d[off:off + 132] = b"\x00" * 132  # memset(output, 0, sizeof(secp521r1_pubkey))

for off in (0, 1, 4, 5, 136, 268):
    d = fresh_cache()
    clear(d, off)
    pk_y_zero = all(b == 0 for b in d[70:136])
    sec_y_zero = all(b == 0 for b in d[202:268])
    print("offset", off,
          "magic_intact", bytes(d[:4]) == magic,
          "pk_y_zero", pk_y_zero,
          "second_pk_y_zero", sec_y_zero,
          "load_magic_arg_check", bytes(d[:4]) != magic,
          "load_point_arg_check", pk_y_zero or sec_y_zero,
          "load_succeeds_like_268", bytes(d[:4]) == magic and not pk_y_zero and not sec_y_zero)
