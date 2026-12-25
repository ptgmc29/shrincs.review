#!/usr/bin/env python3
"""Byte-layout model for secp521r1_ecdsa_signature_serialize_der when the
size_t *outputlen object overlaps the unsigned char *output buffer.
No upstream C compiled or executed."""
import struct

def be66(v):
    return v.to_bytes(66, "big")

def der_len_len(b):
    # p521_ecdsa_sig_serialize: rp starts at r+1 after stripping one zero.
    while len(b) > 1 and b[0] == 0 and b[1] < 0x80:
        b = b[1:]
    return b

r = be66((1 << 520) + 1)   # < n, top byte 0x01
s = be66((1 << 520) + 2)   # < n, top byte 0x01
rp = der_len_len(b"\x00" + r)
sp = der_len_len(b"\x00" + s)
lenR, lenS = len(rp), len(sp)          # 66 each
seq_len = 2 + lenR + 2 + lenS          # 136
hdr_len = 2 if seq_len < 128 else 3    # 3
total_len = hdr_len + seq_len          # 139
der = bytearray(total_len)
der[0] = 0x30
der[1] = 0x81
der[2] = seq_len & 0xff
der[3] = 0x02
der[4] = lenR
der[5:5 + lenR] = rp
der[5 + lenR] = 0x02
der[6 + lenR] = lenS
der[7 + lenR:7 + lenR + lenS] = sp

CAP = total_len
# overlap: outputlen is a size_t at offset 0 of the same buffer as output
buf = bytearray(total_len)
buf[0:8] = struct.pack("<Q", CAP)      # caller's initial capacity
# p521_ecdsa_sig_serialize L113 check passes, L117 writes *size = total_len
buf[0:8] = struct.pack("<Q", total_len)
buf[0:total_len] = der                 # L118-130 writes DER over the same bytes
read_overlap = struct.unpack("<Q", bytes(buf[0:8]))[0]
print(f"total_len={total_len} lenR={lenR} lenS={lenS} hdr_len={hdr_len}")
print(f"overlap: DER[0:8]={der[0:8].hex()} *outputlen={read_overlap:#018x} vs {total_len}")
print("  -> return 1 with correct DER bytes but a corrupted reported length")

# disjoint control: outputlen is its own 8-byte object
out = bytearray(total_len)
size = bytearray(struct.pack("<Q", CAP))
size[0:8] = struct.pack("<Q", total_len)
out[0:total_len] = der
read_disjoint = struct.unpack("<Q", bytes(size[0:8]))[0]
print(f"disjoint control: *outputlen={read_disjoint} (unchanged)")
