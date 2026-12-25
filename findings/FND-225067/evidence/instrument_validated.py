#!/usr/bin/env python3
"""Rewrite the 32x32->64 products of the pinned sources into model calls (instrumented copy only).
Sites: 0 = 21x25 field kernels, 1 = p521_mul64 (32-bit branch), 2 = modinv32 secret*secret,
3 = modinv32 modulus-limb products, 4 = modinv32 32-bit modulus_inv30 products."""
import re, sys
root = sys.argv[1]
def edit(path, lo, hi, subs, expect):
    lines = open(path).read().split('\n'); n = 0
    for i in range(lo - 1, hi):
        for pat, rep in subs:
            new, k = re.subn(pat, rep, lines[i]); n += k; lines[i] = new
    assert n == expect, (path, n, expect)
    open(path, 'w').write('\n'.join(lines)); print(path, 'products rewritten:', n)
edit(root + '/p521/src/curves/secp521r1_field_mul.h', 6, 83,
     [(r'\(uint64_t\)(a\[[^\]]+\]) \* ([ab]\[[^\]]+\])', r'M_U(0, \1, \2)')], 8)
edit(root + '/p521/src/scalar_impl.h', 118, 121,
     [(r'\(uint64_t\)(a[01]) \* (b[01])', r'M_U(1, \1, \2)')], 4)
edit(root + '/p521/src/modinv32_impl.h', 306, 326,
     [(r'\(int64_t\)([uvqr]) \* ([de]i)', r'M_S(2, \1, \2)'),
      (r'\(int64_t\)(modinfo->modulus\.v\[(?:0|i)\]) \* (m[de])', r'M_S(3, \1, \2)'),
      (r'(modinfo->modulus_inv30) \* (\(uint32_t\)c[de])', r'M_32(4, \1, \2)')], 14)
edit(root + '/p521/src/modinv32_impl.h', 368, 394,
     [(r'\(int64_t\)([uvqr]) \* ([fg]i)', r'M_S(2, \1, \2)')], 8)
