"""Byte-layout model for FND-185788 (static inspection only; no upstream C compiled)."""
CACHE = 398
SECNONCE = 317
PUBNONCE = 268
MAGIC = bytes([0xf4, 0xad, 0xbb, 0x52])


def make_cache():
    # magic, pk (132), second_pk (132), pks_hash (64), tweak (66)
    return bytearray(MAGIC + bytes([0x11]) * 132 + bytes([0x22]) * 132 + bytes([0x33]) * 64 + bytes([0x01]) * 66)


def clear_output(buf, size):
    b = bytearray(buf)
    b[0:size] = b'\x00' * size
    return b


for label, size in [('secnonce', SECNONCE), ('pubnonce', PUBNONCE)]:
    c = make_cache()
    after = clear_output(c, size)
    print(f'{label} at cache offset 0: clears cache bytes 0..{size - 1}')
    print(f'  magic after clear: {bytes(after[0:4]).hex()}; expected {MAGIC.hex()}; match: {bytes(after[0:4]) == MAGIC}')

c = make_cache()
print('control (disjoint): magic', bytes(c[0:4]).hex(), 'match:', bytes(c[0:4]) == MAGIC,
      'pk.y nonzero:', any(v != 0 for v in c[4 + 66:4 + 132]))
print('cache size', CACHE, '; secnonce clear covers bytes 0..316; pubnonce clear covers bytes 0..267')
print('keyagg_cache_load checks magic at keyagg_impl.h:33 through ARG_CHECK(0)')
