#!/usr/bin/env python3
"""Independent byte-layout model for secp521r1_musig_nonce_agg pointer overlap.

No upstream C code or contributor harness is compiled or run.  Follows
p521/src/modules/musig/session_impl.h at commit
5576d1da62415864b2046e0e208ad63f89d95258:
  L486-516 secp521r1_musig_nonce_agg
  L494 memset(aggnonce, 0, sizeof(*aggnonce))  (268 bytes)
  L501-505 loop reading pubnonces[i] and p521_musig_pubnonce_load
  L126-132 p521_musig_pubnonce_save (magic 0xf57a3d52)
and the public types in p521/include/secp521r1_musig.h L40-46.
"""
AGGNONCE_BYTES = 268
MAGIC = bytes([0xf5, 0x7a, 0x3d, 0x52])

def main():
    # 64-bit little-endian caller workspace: aggnonce at 0, pubnonces[0] at 264
    buf = bytearray(272)
    original = 0x00007f0000000100
    buf[264:272] = original.to_bytes(8, 'little')
    print('pointer before clear: 0x%016x' % int.from_bytes(buf[264:272], 'little'))
    # L494 memset(aggnonce, 0, 268) clears bytes 0..267
    buf[0:AGGNONCE_BYTES] = bytes(AGGNONCE_BYTES)
    after = int.from_bytes(buf[264:272], 'little')
    print('pointer after clear:  0x%016x' % after)
    print('pointer changed:', after != original, ' still non-NULL:', after != 0)
    # At the unintended address a previously produced valid pubnonce object
    # (magic 0xf57a3d52 + two finite point encodings) is assumed to live;
    # p521_musig_pubnonce_load checks the magic at L136 first.
    target = MAGIC + bytes([0x11]) * 132 + bytes([0x22]) * 132
    print('target object length:', len(target), 'magic ok:', target[0:4] == MAGIC)
    print('L503-504 would read 268 bytes at 0x%016x' % after)
    # Output layout on success: p521_musig_aggnonce_save writes magic + 2*132.
    out = bytes([0xa8, 0xb7, 0xe8, 0x52]) + target[4:268]
    print('saved aggnonce length:', len(out), 'points equal unintended target points:', out[4:268] == target[4:268])

if __name__ == '__main__':
    main()
