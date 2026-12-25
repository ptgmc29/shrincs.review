"""Byte-layout model for FND-185825 (static inspection only; no upstream C compiled)."""
PTRS = 16       # n_pubkeys = 2 on a 64-bit platform (2 * 8 bytes)
AGG_PK = 132
CACHE = 398


def make_ptr_array():
    # Two nonzero pointer-sized slots (placeholder values).
    return bytearray(bytes([0x10] * 8) + bytes([0x20] * 8))


def clear(buf, size):
    b = bytearray(buf)
    b[0:size] = b'\x00' * size
    return b


for label, size in [('agg_pk', AGG_PK), ('keyagg_cache', CACHE)]:
    arr = make_ptr_array()
    after = clear(arr, size)
    print(f'{label} at offset 0 over the pubkeys pointer array ({PTRS} bytes): clear length {size}')
    print(f'  pubkeys[0] bytes after clear: {bytes(after[0:8]).hex()}; all zero: {not any(after[0:8])}')
    print(f'  pubkeys[1] bytes after clear: {bytes(after[8:16]).hex()}; all zero: {not any(after[8:16])}')

arr = make_ptr_array()
print('control (disjoint): pubkeys[0] nonzero:', any(arr[0:8]), '; pubkeys[1] nonzero:', any(arr[8:16]))
print('arg check at keyagg_impl.h:122 reads pubkeys[0] after the clear')
