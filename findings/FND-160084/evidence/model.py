# Independent byte-range and scalar-bound model for a shifted overlap between
# the output ell132 and the input seckey66 of secp521r1_ellsq_create.
# Standard library only; mirrors the C order at the pinned commit:
#   memset(ell132, 0, 132) (main_impl.h:326)
#   then helper decodes seckey66 (p521_impl.h:603)
#   then the 66-byte seckey66 is framed into SHAKE256 (main_impl.h:339)
N_LIMBS = [0xbb6fb71e91386409, 0x3bb5c9b8899c47ae, 0x7fcc0148f709a5d0,
           0x51868783bf2f966b, 0xfffffffffffffffa, 0xffffffffffffffff,
           0xffffffffffffffff, 0xffffffffffffffff, 0x00000000000001ff]
n = sum(v << (64 * i) for i, v in enumerate(N_LIMBS))


def valid(d):
    return 0 < d < n


# A 66-byte big-endian secret with top byte 0x01 and nonzero low bytes.
d = int.from_bytes(bytes([0x01]) + bytes(range(1, 66)), 'big')
assert valid(d)
b = d.to_bytes(66, 'big')

print('P521_SC_N bit length:', n.bit_length())
print('original d valid:', valid(d), ' hex head:', b[:4].hex(), ' hex tail:', b[-4:].hex())

# ell132 occupies allocation bytes 0..131; seckey66 starts at offset k.
rows = []
for k in range(0, 132):
    buf = bytearray(200)
    buf[k:k + 66] = b
    for i in range(132):
        buf[i] = 0                      # memset(ell132, 0, 132)
    sec_after = bytes(buf[k:k + 66])
    d2 = int.from_bytes(sec_after, 'big')
    rows.append((k, len(sec_after.rstrip(b'\x00')), d2, valid(d2), d2 != d))

fail_open = [k for k, _l, _d2, ok, changed in rows if ok and changed]
print('offsets 0..66 fail closed (zero scalar):', all(not r[3] for r in rows[:67]))
print('fail-open offsets returning 1 with a changed valid key:', fail_open[0], '..', fail_open[-1],
      'count', len(fail_open))
for k in (67, 100, 131):
    _k, low, d2, ok, changed = rows[k]
    print('k=%d: surviving low bytes=%d valid=%s changed=%s altered d head=%s' % (
        k, 66 - (132 - k), ok, changed, d2.to_bytes(66, 'big')[:4].hex()))
# Offset 100 detail asserted in the finding text.
_k, _low, d2_100, ok100, changed100 = rows[100]
print('k=100 altered scalar valid and below 2^272:',
      ok100 and d2_100 < (1 << 272) and changed100)
assert ok100 and changed100 and d2_100 < (1 << 272)
assert all(rows[k][3] and rows[k][4] for k in range(67, 132))
assert all(not rows[k][3] for k in range(0, 67))
