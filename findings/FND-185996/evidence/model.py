"""Byte-layout model for FND-185996 (static inspection only; no upstream C compiled)."""
AGGNONCE = 268
PTRS = 8  # n_pubnonces = 1 on a 64-bit platform


def make_ptr_array():
    return bytearray(bytes([0x31] * 8))


arr = make_ptr_array()
after = bytearray(arr)
after[0:AGGNONCE] = b'\x00' * AGGNONCE
print('aggnonce at offset 0 over a one-entry pubnonces pointer array (8 bytes): clear length', AGGNONCE)
print('  pubnonces[0] bytes after clear:', bytes(after[0:8]).hex(), '; all zero:', not any(after[0:8]))
print('  the clear extends to', AGGNONCE, 'bytes, so the caller allocation must be at least that large')
print('control (disjoint): pubnonces[0] nonzero:', any(arr[0:8]))
print('ARG_CHECK(pubnonces[0] != NULL) at session_impl.h:503 reads the slot after the clear')
