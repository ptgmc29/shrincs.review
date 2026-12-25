#!/usr/bin/env python3
"""Byte-layout model for finding FND-179926 (no upstream code run)."""

def blank_nonce(magic):
    return bytearray(magic) + bytearray(132 * 2)

def is_zero_point(slot):
    return all(b == 0 for b in slot) and all(b == 0 for b in slot[66:])

for name, magic in (("pubnonce", bytes([0xf5, 0x7a, 0x3d, 0x52])),
                    ("aggnonce", bytes([0xa8, 0xb7, 0xe8, 0x52]))):
    data = blank_nonce(magic)
    # two valid non-zero point slots (first byte 0x01 sets x=1; rest dummy)
    data[4] = 0x01
    data[136] = 0x01
    saved = bytes(data[:4])
    # out132 = nonce->data + 4; memset(out132, 0, 132)
    data[4:136] = b"\x00" * 132
    magic_survives = bytes(data[:4]) == saved == magic
    slot0 = data[4:136]
    zero_y = all(b == 0 for b in slot0[66:136])
    zero_xy = is_zero_point(slot0)
    inf_encoding = bytes([0x40]) + b"\x00" * 131
    aggnonce_slot_is_inf = bytes(slot0) == inf_encoding
    print(name, "magic_survives", magic_survives,
          "slot0_xy_zero", zero_xy, "slot0_y_zero", zero_y,
          "slot0_is_inf_encoding", aggnonce_slot_is_inf,
          "loader_arg_check_path", zero_y or bytes(slot0) == magic)
    # magic-clearing offset 0
    d2 = bytearray(saved + bytearray(132 * 2))
    d2[0:132] = b"\x00" * 132
    print(name, "offset0_magic_intact", bytes(d2[:4]) == magic,
          "offset0_magic_arg_check", bytes(d2[:4]) != magic)
