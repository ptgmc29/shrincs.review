#!/usr/bin/env python3
"""Byte-layout model for secp521r1_ecdsa_recoverable_signature_serialize_compact
when the int *recid object overlaps the unsigned char *output132 buffer.
No upstream C compiled or executed."""
import struct

def be66(v):
    return v.to_bytes(66, "big")

r = be66((1 << 520) + 0x01020304)  # < n
s = be66((1 << 520) + 5)           # < n

# overlap: recid is an int at offset 0 of the same 132-byte output buffer
buf = bytearray(132)
buf[0:4] = struct.pack("<i", 2)    # sig->data[132] = 2 written through *recid
buf[0:66] = r                      # p521_scalar_get_b66(output132, &r)
buf[66:132] = s
read_overlap = struct.unpack("<i", bytes(buf[0:4]))[0]
print("r bytes[0:4]=", r[0:4].hex())
print(f"overlap: *recid={read_overlap} (#x{read_overlap & 0xffffffff:08x}) instead of 2")

# disjoint control: recid is its own 4-byte int object
out = bytearray(132)
recid = bytearray(struct.pack("<i", 2))
out[0:66] = r
out[66:132] = s
read_disjoint = struct.unpack("<i", bytes(recid[0:4]))[0]
print(f"disjoint control: *recid={read_disjoint} (unchanged)")
