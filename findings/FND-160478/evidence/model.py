#!/usr/bin/env python3
"""Independent byte-range model for secp521r1_musig_nonce_gen overlap (no upstream C run).

secnonce is 317 bytes (p521/include/secp521r1_musig.h:30-38), pubnonce 268 bytes
(lines 40-42); nonce_gen runs memset(secnonce,0,317) at session_impl.h:341 and
memset(pubnonce,0,268) at :343 before reading seckey66 (:358, :380-399).
"""
N = int.from_bytes(
    b''.join(x.to_bytes(8, 'little') for x in [
        0xbb6fb71e91386409, 0x3bb5c9b8899c47ae, 0x7fcc0148f709a5d0,
        0x51868783bf2f966b, 0xfffffffffffffffa, 0xffffffffffffffff,
        0xffffffffffffffff, 0xffffffffffffffff, 0x00000000000001ff]),
    'little')

def sweep(out_size, name):
    print(f'== {name} ({out_size} bytes zeroed); seckey66 at offset k in a 500-byte allocation')
    for k in range(out_size - 66, out_size + 1):
        buf = bytearray([0xA5]) * 500
        # seckey66 = bytes 0x01 || 0x00*64 (a canonical 521-bit key)
        key = bytes([0x01] + [0x11] * 65)
        buf[k:k + 66] = key
        # memset of the output object at offset 0
        buf[0:out_size] = bytes(out_size)
        cleared = 66
        d2 = int.from_bytes(buf[k:k + 66], 'big')
        valid = (d2 != 0 and d2 < N)
        if k in (out_size - 66, out_size - 17, out_size - 1):
            print(f'k={k}: cleared_prefix={min(66, out_size - k)} surviving_bytes={66 - min(66, out_size - k)} '
                  f'd2={d2} changed={d2 != int.from_bytes(key, "big")} accepted={valid}')
    print('partition:')
    print(f'  k <= {out_size - 66}: all 66 secret bytes cleared -> d=0 -> set_b66_seckey returns 0 (fail closed)')
    print(f'  k in {out_size - 65}..{out_size - 1}: 1..65 trailing bytes survive -> 0 < d2 < 2^520 < n -> accepted, returns 1')

sweep(317, 'secnonce')
sweep(268, 'pubnonce')
print('N bits:', N.bit_length())
