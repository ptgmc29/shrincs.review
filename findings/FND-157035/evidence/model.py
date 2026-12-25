#!/usr/bin/env python3
"""Clean-room Python model of the pinned libsecp521r1 storage converters.

Transcribed block by block from rbitcoin-org/libsecp521r1 commit
5576d1da62415864b2046e0e208ad63f89d95258:
  p521/src/field_21x25_impl.h L274-292 (to_storage), L294-310 (from_storage)
  p521/src/field_9x58_impl.h  L220-230 (unpack_words), L232-242 (pack_words)
  p521/src/field_9x58_impl.h  L351-357 (implementations)
No upstream C is compiled or executed; the models mirror the reads/writes on a
flat word array so an overlapping source and destination can be simulated.
"""
P = (1 << 521) - 1

# ------------------------------------------------------------------ 21x25
M25 = 0x1ffffff
TOP21 = 0x1fffff

def to_storage_21_disjoint(limbs):
    r = [0] * 17
    acc = 0; bits = 0; w = 0
    for i in range(20):
        acc |= (limbs[i] & 0xffffffff) << bits
        bits += 25
        if bits >= 32:
            r[w] = acc & 0xffffffff; w += 1
            acc >>= 32; bits -= 32
    acc |= (limbs[20] & 0xffffffff) << bits
    bits += 21
    while w < 17:
        r[w] = acc & 0xffffffff; w += 1
        acc >>= 32
    return r

def from_storage_21_disjoint(storage):
    r = [0] * 21
    acc = 0; bits = 0; w = 0
    for i in range(20):
        if bits < 25:
            acc |= (storage[w] & 0xffffffff) << bits; w += 1
            bits += 32
        r[i] = acc & M25
        acc >>= 25; bits -= 25
    if w < 17:
        acc |= (storage[w] & 0xffffffff) << bits; w += 1
    r[20] = acc & TOP21
    return r

def to_storage_21_overlap(limbs, r_off):
    # mem[0..20] starts as the 21 field limbs; r->n points at mem[r_off]
    mem = list(limbs) + [0] * 48
    acc = 0; bits = 0; w = 0
    for i in range(20):
        acc |= (mem[i] & 0xffffffff) << bits
        bits += 25
        if bits >= 32:
            mem[r_off + w] = acc & 0xffffffff; w += 1
            acc >>= 32; bits -= 32
    acc |= (mem[20] & 0xffffffff) << bits
    bits += 21
    while w < 17:
        mem[r_off + w] = acc & 0xffffffff; w += 1
        acc >>= 32
    return mem[r_off:r_off + 17]

def from_storage_21_overlap(storage, a_off):
    # mem[0..20] is the destination field; a->n points at mem[a_off]
    mem = [0] * 48
    mem[a_off:a_off + 17] = list(storage)
    acc = 0; bits = 0; w = 0
    for i in range(20):
        if bits < 25:
            acc |= (mem[a_off + w] & 0xffffffff) << bits; w += 1
            bits += 32
        mem[i] = acc & M25
        acc >>= 25; bits -= 25
    if w < 17:
        acc |= (mem[a_off + w] & 0xffffffff) << bits; w += 1
    mem[20] = acc & TOP21
    return mem[0:21]

def val_to_limbs21(x):
    return [(x >> (25 * i)) & M25 for i in range(20)] + [(x >> 500) & TOP21]

def limbs21_to_val(l):
    v = 0
    for i, a in enumerate(l):
        v |= a << (25 * i)
    return v

# ------------------------------------------------------------------ 9x58
M58 = 0x03ffffffffffffff
TOP57 = 0x01ffffffffffffff
M64 = (1 << 64) - 1

def pack9_disjoint(d):
    return [
        (d[0] | (d[1] << 58)) & M64,
        ((d[1] >> 6) | (d[2] << 52)) & M64,
        ((d[2] >> 12) | (d[3] << 46)) & M64,
        ((d[3] >> 18) | (d[4] << 40)) & M64,
        ((d[4] >> 24) | (d[5] << 34)) & M64,
        ((d[5] >> 30) | (d[6] << 28)) & M64,
        ((d[6] >> 36) | (d[7] << 22)) & M64,
        ((d[7] >> 42) | (d[8] << 16)) & M64,
        (d[8] >> 48) & M64,
    ]

def unpack9_disjoint(w):
    return [
        w[0] & M58,
        ((w[0] >> 58) | (w[1] << 6)) & M58,
        ((w[1] >> 52) | (w[2] << 12)) & M58,
        ((w[2] >> 46) | (w[3] << 18)) & M58,
        ((w[3] >> 40) | (w[4] << 24)) & M58,
        ((w[4] >> 34) | (w[5] << 30)) & M58,
        ((w[5] >> 28) | (w[6] << 36)) & M58,
        ((w[6] >> 22) | (w[7] << 42)) & M58,
        ((w[7] >> 16) | ((w[8] & 0x1ff) << 48)) & TOP57,
    ]

def pack9_overlap(d, r_off):
    # p521_fe_pack_words: eight paired expressions then w[8] = d[8] >> 48.
    mem = list(d) + [0] * 16
    mem[r_off + 0] = (mem[0] | (mem[1] << 58)) & M64
    mem[r_off + 1] = ((mem[1] >> 6) | (mem[2] << 52)) & M64
    mem[r_off + 2] = ((mem[2] >> 12) | (mem[3] << 46)) & M64
    mem[r_off + 3] = ((mem[3] >> 18) | (mem[4] << 40)) & M64
    mem[r_off + 4] = ((mem[4] >> 24) | (mem[5] << 34)) & M64
    mem[r_off + 5] = ((mem[5] >> 30) | (mem[6] << 28)) & M64
    mem[r_off + 6] = ((mem[6] >> 36) | (mem[7] << 22)) & M64
    mem[r_off + 7] = ((mem[7] >> 42) | (mem[8] << 16)) & M64
    mem[r_off + 8] = (mem[8] >> 48) & M64
    return mem[r_off:r_off + 9]

def unpack9_overlap(w, a_off):
    # p521_fe_unpack_words: d[0] reads w[0]; each d[k] reads w[k-1] and w[k].
    mem = [0] * 16
    mem[a_off:a_off + 9] = list(w)
    L = [0] * 9
    L[0] = mem[a_off + 0] & M58
    mem[0] = L[0]
    L[1] = ((mem[a_off + 0] >> 58) | (mem[a_off + 1] << 6)) & M58; mem[1] = L[1]
    L[2] = ((mem[a_off + 1] >> 52) | (mem[a_off + 2] << 12)) & M58; mem[2] = L[2]
    L[3] = ((mem[a_off + 2] >> 46) | (mem[a_off + 3] << 18)) & M58; mem[3] = L[3]
    L[4] = ((mem[a_off + 3] >> 40) | (mem[a_off + 4] << 24)) & M58; mem[4] = L[4]
    L[5] = ((mem[a_off + 4] >> 34) | (mem[a_off + 5] << 30)) & M58; mem[5] = L[5]
    L[6] = ((mem[a_off + 5] >> 28) | (mem[a_off + 6] << 36)) & M58; mem[6] = L[6]
    L[7] = ((mem[a_off + 6] >> 22) | (mem[a_off + 7] << 42)) & M58; mem[7] = L[7]
    L[8] = ((mem[a_off + 7] >> 16) | ((mem[a_off + 8] & 0x1ff) << 48)) & TOP57
    mem[8] = L[8]
    return mem[0:9]

def val_to_limbs9(x):
    return [(x >> (58 * i)) & M58 for i in range(8)] + [(x >> 464) & TOP57]

def limbs9_to_val(l):
    v = 0
    for i, a in enumerate(l):
        v |= a << (58 * i)
    return v

# ------------------------------------------------------------------ checks
GX = 0x00c6858e06b70404e9cd9e3ecb662395b4429c648139053fb521f828af606b4d3dbaa14b5e77efe75928fe1dc127a2ffa8de3348b3c1856a429bf97e7e31c2e5bd66
CASES = [('1', 1), ('2^520', 1 << 520), ('p-2', P - 2), ('Gx', GX)]

print('round-trip check (disjoint):')
for name, x in CASES:
    l21 = val_to_limbs21(x)
    assert limbs21_to_val(from_storage_21_disjoint(to_storage_21_disjoint(l21))) == x
    l9 = val_to_limbs9(x)
    assert limbs9_to_val(unpack9_disjoint(pack9_disjoint(l9))) == x
    print('  %s ok' % name)

print('\n21x25 p521_fe_to_storage, destination r at a+4*d words:')
for name, x in CASES:
    limbs = val_to_limbs21(x)
    want = to_storage_21_disjoint(limbs)
    res = []
    for d in (0, 1, 2, 3):
        got = to_storage_21_overlap(limbs, d)
        res.append('d=%d:%s' % (d, 'same' if got == want else 'DIFF'))
    print('  %-6s %s' % (name, ' '.join(res)))

print('\n21x25 p521_fe_from_storage, source a at r+4*d words:')
for name, x in CASES:
    limbs = val_to_limbs21(x)
    st = to_storage_21_disjoint(limbs)
    res = []
    for d in (0, 1, 2, 17):
        got = limbs21_to_val(from_storage_21_overlap(st, d))
        res.append('d=%d:%s' % (d, 'same' if got == x else 'DIFF'))
    print('  %-6s %s' % (name, ' '.join(res)))

print('\n9x58 p521_fe_to_storage / from_storage at exact same address (d=0):')
for name, x in CASES:
    limbs = val_to_limbs9(x)
    want = pack9_disjoint(limbs)
    pg = pack9_overlap(limbs, 0)
    st = want
    ug = unpack9_overlap(st, 0)
    print('  %-6s pack:%s unpack:%s' % (name, 'same' if pg == want else 'DIFF',
                                       'same' if limbs9_to_val(ug) == x else 'DIFF'))
