#!/usr/bin/env python3
"""Clean-room Python model of p521_fe_impl_cmov under partial overlap.

Transcribed from rbitcoin-org/libsecp521r1 commit
5576d1da62415864b2046e0e208ad63f89d95258:
  p521/src/field_21x25_impl.h L262-272 (21 limbs, uint32)
  p521/src/field_9x58_impl.h  L339-349 (9 limbs, uint64)
The model runs the loop on a flat word array: r->n[i] is mem[r_off + i] and
a->n[i] is mem[a_off + i], so a_off < r_off represents a source object that
starts one or more limbs before the destination. No upstream C is compiled
or executed.
"""
P = (1 << 521) - 1
GX = 0x00c6858e06b70404e9cd9e3ecb662395b4429c648139053fb521f828af606b4d3dbaa14b5e77efe75928fe1dc127a2ffa8de3348b3c1856a429bf97e7e31c2e5bd66
CASES = [('1', 1), ('2^520', 1 << 520), ('p-2', P - 2), ('Gx', GX)]

M25 = 0x1ffffff
TOP21 = 0x1fffff
M58 = 0x03ffffffffffffff
TOP57 = 0x01ffffffffffffff

def limbs21(x):
    return [(x >> (25 * i)) & M25 for i in range(20)] + [(x >> 500) & TOP21]

def val21(l):
    return sum(a << (25 * i) for i, a in enumerate(l))

def limbs9(x):
    return [(x >> (58 * i)) & M58 for i in range(8)] + [(x >> 464) & TOP57]

def val9(l):
    return sum(a << (58 * i) for i, a in enumerate(l))

def cmov_overlap(a_limbs, r_limbs, n, a_off, r_off, mask):
    # mem has a spare guard region; r and a are views into it.
    pad = 40
    mem = [0] * (pad * 2 + max(n, 1) * 4)
    for i in range(n):
        mem[pad + r_off + i] = r_limbs[i]
    for i in range(n):
        mem[pad + a_off + i] = a_limbs[i]
    mask0 = mask ^ ((1 << (32 if n == 21 else 64)) - 1)
    mask1 = mask
    # C code: r->n[i] = (r->n[i] & mask0) | (a->n[i] & mask1);
    for i in range(n):
        mem[pad + r_off + i] = (mem[pad + r_off + i] & mask0) | (mem[pad + a_off + i] & mask1)
    return mem[pad + r_off:pad + r_off + n]

def run(name, limbs_fn, val_fn, n, width):
    full = (1 << width) - 1
    print('backend %s (N=%d, %d-bit limbs)' % (name, n, width))
    for label, x in CASES:
        a = limbs_fn(x)
        r = limbs_fn(0)
        res = []
        for d in (0, -1, -2, -3, 1):
            got = cmov_overlap(a, r, n, d, 0, full)
            res.append('a_off=%+d:%s' % (d, 'same' if got == a else 'DIFF'))
        print('  %-6s %s' % (label, ' '.join(res)))

print('p521_fe_impl_cmov, flag = 1 (select a), r is a zeroed field object')
run('21x25', limbs21, val21, 21, 32)
run('9x58', limbs9, val9, 9, 64)

# Concrete output for the excerpt's case: a one limb before r, Gx on 9x58
a = limbs9(GX)
r = limbs9(0)
got = cmov_overlap(a, r, 9, -1, 0, (1 << 64) - 1)
print('\n9x58 Gx, a one limb before r (a_off = -1), flag 1:')
print('  expected 0x%0115x' % GX)
print('  got      0x%0115x' % val9(got))
print('  equal:', val9(got) == GX)

# 21x25 concrete: 2^520, a one limb before r
a = limbs21(1 << 520)
r = limbs21(0)
got = cmov_overlap(a, r, 21, -1, 0, (1 << 32) - 1)
print('\n21x25 2^520, a one limb before r (a_off = -1), flag 1:')
print('  expected 0x%0130x' % (1 << 520))
print('  got      0x%0130x' % val21(got))
print('  equal:', val21(got) == (1 << 520))
