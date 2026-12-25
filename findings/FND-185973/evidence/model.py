"""Byte-layout model for FND-185973 (static inspection only; no upstream C compiled)."""
SECNONCE = 317
PUBNONCE = 268
SEC_MAGIC = bytes([0x22, 0x0e, 0xdc, 0x53])
PUB_MAGIC = bytes([0xf5, 0x7a, 0x3d, 0x52])


def saved_secnonce():
    return bytearray(SEC_MAGIC + bytes([0x41]) * 66 + bytes([0x42]) * 66 + bytes([0x43]) * 132
                     + bytes([0x00]) + bytes([0x44]) * 32 + bytes([0x45]) * 16)


def saved_pubnonce():
    return bytearray(PUB_MAGIC + bytes([0x51]) * 132 + bytes([0x52]) * 132)


buf = saved_secnonce()
pn = saved_pubnonce()
assert len(buf) == SECNONCE and len(pn) == PUBNONCE
buf[0:PUBNONCE] = pn[0:PUBNONCE]
print('overlap: secnonce and pubnonce at offset 0 of one 317-byte allocation')
print('  after secnonce_save + pubnonce_save, bytes 0..3:', bytes(buf[0:4]).hex())
print('  expected secnonce magic:', SEC_MAGIC.hex(), '; match:', bytes(buf[0:4]) == SEC_MAGIC)
print('  bytes 268..316 (bound_mode, bound_ctx_hash, MAC) unchanged:', bytes(buf[268:269]).hex(), 'tail length', len(buf[268:]))
s = saved_secnonce()
p = saved_pubnonce()
print('control (disjoint): secnonce magic', bytes(s[0:4]).hex(), 'match:', bytes(s[0:4]) == SEC_MAGIC,
      '; pubnonce magic', bytes(p[0:4]).hex(), 'match:', bytes(p[0:4]) == PUB_MAGIC)
print('secnonce_save writes 317 bytes at session_impl.h:423; pubnonce_save writes 268 bytes at :424')
