#!/usr/bin/env python3
"""Byte-layout model for finding FND-181686 (no upstream code run)."""
magic = bytes([0xeb, 0xfb, 0x1a, 0x52])

def fresh():
    d = bytearray(magic) + bytearray(66)
    d[4] = 0x01  # first scalar byte in a well-formed partial sig
    d[69] = 0x02  # last scalar byte
    return d

d = fresh()
d[0:66] = b"\x00" * 66  # out66 = sig->data; memset(out66, 0, 66)
print("offset0_magic_intact", bytes(d[:4]) == magic,
      "offset0_magic_arg_check", bytes(d[:4]) != magic,
      "offset0_trailing_bytes", bytes(d[66:70]))

d2 = fresh()
d2[4:70] = b"\x00" * 66  # out66 = sig->data + 4 (the accepted preserving overlap)
print("offset4_magic_intact", bytes(d2[:4]) == magic,
      "offset4_scalar_zero", all(b == 0 for b in d2[4:70]))

for off in (1, 2, 3):
    d3 = fresh()
    d3[off:off + 66] = b"\x00" * 66
    print("offset%d_magic_intact" % off, bytes(d3[:4]) == magic)
