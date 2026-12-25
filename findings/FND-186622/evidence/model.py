#!/usr/bin/env python3
"""Byte-layout model for secp521r1_musig_partial_sig_agg clear over the
partial_sigs pointer array at offset 0. No upstream C compiled or executed."""
import struct

POINTER = 0x00007f0000000100  # separate valid 70-byte partial_sig object
CLEAR_LEN = 132               # memset(sig132, 0, 132) at session_impl.h:726
SLOT = 8                      # 64-bit little-endian pointer

def ptr_bytes(p):
    return bytearray(struct.pack('<Q', p))

def run(overlap):
    if overlap:
        # sig132 and partial_sigs[0] at the same address (offset 0)
        workspace = bytearray(CLEAR_LEN)
        workspace[0:SLOT] = ptr_bytes(POINTER)
        # sig132 clear covers bytes 0..131, including the pointer slot
        workspace[0:CLEAR_LEN] = bytes(CLEAR_LEN)
        slot = bytes(workspace[0:SLOT])
    else:
        # disjoint control: pointer slot in its own 8-byte allocation
        slot = bytes(ptr_bytes(POINTER))
    value = struct.unpack('<Q', slot)[0]
    return value, value != 0

for overlap in (True, False):
    value, nonnull = run(overlap)
    label = "overlap at offset 0" if overlap else "disjoint control"
    print(f"{label}: slot={value:#018x} ARG_CHECK(partial_sigs[0] != NULL)={'pass' if nonnull else 'fail'}")
    if not nonnull:
        print("  -> illegal_callback called; default callback aborts, returning callback returns 0")
