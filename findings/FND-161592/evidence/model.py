#!/usr/bin/env python3
"""Independent model of the pinned bcgit/bc-java WNafUtil.java lines 58-99, 101-165,
228-254 and 268-328 under Java java.math.BigInteger two's-complement semantics.

Only the algorithm shape of the pinned Java text is mirrored; no upstream code is
compiled, imported or executed. Java primitive semantics used:
  bitLength(n)  = 0 for n == 0; n.bit_length() for n > 0; (-n - 1).bit_length() for n < 0
  testBit(n, i) = ((n >> i) & 1) != 0   (Python >> is arithmetic, as Java shiftRight)
  intValue(n)   = low 32 bits of n, signed
  xor           = Python ^ on signed ints (matches BigInteger two's complement xor)
"""


def bit_length(n):
    return n.bit_length() if n >= 0 else (-n - 1).bit_length()


def test_bit(n, i):
    return ((n >> i) & 1) != 0


def int_value(n):
    v = n & 0xFFFFFFFF
    return v - (1 << 32) if v >= (1 << 31) else v


def generate_naf(k):
    """WNafUtil.generateNaf, WNafUtil.java L228-254."""
    if k == 0:
        return []
    _3k = (k << 1) + k
    digits = bit_length(_3k) - 1
    naf = [0] * digits
    diff = _3k ^ k
    i = 1
    while i < digits:
        if test_bit(diff, i):
            naf[i - 1] = -1 if test_bit(k, i) else 1
            i += 1
        i += 1
    naf[digits - 1] = 1
    return naf


def generate_compact_naf(k):
    """WNafUtil.generateCompactNaf, WNafUtil.java L58-99."""
    if (bit_length(k) >> 16) != 0:
        raise ValueError("'k' must have bitlength < 2^16")
    if k == 0:
        return []
    _3k = (k << 1) + k
    bits = bit_length(_3k)
    naf = [0] * (bits >> 1)
    diff = _3k ^ k
    highBit, length, zeroes = bits - 1, 0, 0
    i = 1
    while i < highBit:
        if not test_bit(diff, i):
            zeroes += 1
            i += 1
            continue
        digit = -1 if test_bit(k, i) else 1
        naf[length] = (digit << 16) | zeroes
        length += 1
        zeroes = 1
        i += 2
    naf[length] = (1 << 16) | zeroes
    length += 1
    return naf[:length]


def generate_window_naf(width, k):
    """WNafUtil.generateWindowNaf, WNafUtil.java L268-328."""
    if width == 2:
        return generate_naf(k)
    if width < 2 or width > 8:
        raise ValueError("'width' must be in the range [2, 8]")
    if k == 0:
        return []
    wnaf = [0] * (bit_length(k) + 1)
    pow2 = 1 << width
    mask = pow2 - 1
    sign = pow2 >> 1
    carry = False
    length = 0
    pos = 0
    while pos <= bit_length(k):
        if test_bit(k, pos) == carry:
            pos += 1
            continue
        k = k >> pos
        digit = int_value(k) & mask
        if carry:
            digit += 1
        carry = (digit & sign) != 0
        if carry:
            digit -= pow2
        length += (pos - 1) if length > 0 else pos
        wnaf[length] = digit
        length += 1
        pos = width
    return wnaf[:length]


def generate_compact_window_naf(width, k):
    """WNafUtil.generateCompactWindowNaf, WNafUtil.java L101-165."""
    if width == 2:
        return generate_compact_naf(k)
    if width < 2 or width > 16:
        raise ValueError("'width' must be in the range [2, 16]")
    if (bit_length(k) >> 16) != 0:
        raise ValueError("'k' must have bitlength < 2^16")
    if k == 0:
        return []
    wnaf = [0] * (bit_length(k) // width + 1)
    pow2 = 1 << width
    mask = pow2 - 1
    sign = pow2 >> 1
    carry = False
    length = 0
    pos = 0
    while pos <= bit_length(k):
        if test_bit(k, pos) == carry:
            pos += 1
            continue
        k = k >> pos
        digit = int_value(k) & mask
        if carry:
            digit += 1
        carry = (digit & sign) != 0
        if carry:
            digit -= pow2
        zeroes = pos - 1 if length > 0 else pos
        wnaf[length] = (digit << 16) | zeroes
        length += 1
        pos = width
    return wnaf[:length]


def naf_value(digits):
    """k = sum_i digits[i] * 2^i, the contract stated in the generateWindowNaf Javadoc."""
    return sum(d * (1 << i) for i, d in enumerate(digits))


def compact_value(wnaf):
    """Decode as WNafL2RMultiplier.multiplyPositive (WNafL2RMultiplier.java L22-85) does:
    top digit, R = digit * P * 2^zeroes; then R = (2R + digit*P) * 2^zeroes."""
    i = len(wnaf)
    val = 0
    if i > 1:
        i -= 1
        wi = wnaf[i]
        digit, zeroes = wi >> 16, wi & 0xFFFF
        val = digit * (1 << zeroes)
    while i > 0:
        i -= 1
        wi = wnaf[i]
        digit, zeroes = wi >> 16, wi & 0xFFFF
        val = (2 * val + digit) * (1 << zeroes)
    return val


def fmt_compact(w):
    return [((x >> 16), (x & 0xFFFF)) for x in w]


if __name__ == '__main__':
    print('## Controls and negative inputs (decode per Java text)')
    for k in (1, 2, 3, 5, 6, 10, -1, -2, -3, -5, -6, -10):
        n = generate_naf(k)
        c = generate_compact_naf(k)
        w3 = generate_window_naf(3, k)
        w2 = generate_window_naf(2, k)
        print('k=%4d  generateNaf=%-16s value=%-5s  generateCompactNaf digits=%-22s value=%-5s  '
              'generateWindowNaf(3)=%-12s value=%-5s  (2)=%s' %
              (k, n, naf_value(n), fmt_compact(c), compact_value(c), w3, naf_value(w3), w2))

    print()
    print('## Exhaustive small-range check: number of inputs where decoded value != k')
    R = 512
    bad_naf = sum(1 for k in range(-R, 0) if naf_value(generate_naf(k)) != k)
    bad_cnaf = sum(1 for k in range(-R, 0) if compact_value(generate_compact_naf(k)) != k)
    tot = R
    print('negative k in [-%d,-1]: generateNaf wrong %d/%d, generateCompactNaf wrong %d/%d' %
          (R, bad_naf, tot, bad_cnaf, tot))
    pos_bad_naf = sum(1 for k in range(1, R + 1) if naf_value(generate_naf(k)) != k)
    pos_bad_cnaf = sum(1 for k in range(1, R + 1) if compact_value(generate_compact_naf(k)) != k)
    print('positive k in [1,%d]: generateNaf wrong %d/%d, generateCompactNaf wrong %d/%d' %
          (R, pos_bad_naf, tot, pos_bad_cnaf, tot))
    for w in range(3, 9):
        bw = sum(1 for k in range(-R, 0) if naf_value(generate_window_naf(w, k)) != k)
        print('negative k in [-%d,-1]: generateWindowNaf width %d wrong %d/%d' % (R, w, bw, tot))
    for w in range(3, 17):
        bw = sum(1 for k in range(-R, 0) if compact_value(generate_compact_window_naf(w, k)) != k)
        print('negative k in [-%d,-1]: generateCompactWindowNaf width %d wrong %d/%d' % (R, w, bw, tot))
    bw = sum(1 for k in range(-R, 0) if compact_value(generate_compact_window_naf(2, k)) != k)
    print('negative k in [-%d,-1]: generateCompactWindowNaf width 2 wrong %d/%d (delegates to generateCompactNaf)' % (R, bw, tot))
    bw = sum(1 for k in range(-R, 0) if naf_value(generate_window_naf(2, k)) != k)
    print('negative k in [-%d,-1]: generateWindowNaf width 2 wrong %d/%d (delegates to generateNaf)' % (R, bw, tot))

    print()
    print('## Exceptions/array-growth over negative inputs')
    exc = 0
    tests = list(range(-4096, 0)) + [-(1 << b) for b in (16, 32, 64, 128, 256, 520, 521)] + \
            [-((1 << b) - 1) for b in (16, 32, 64, 128, 256, 520, 521)]
    for k in tests:
        for fn in (generate_compact_naf, generate_window_naf, generate_compact_window_naf):
            try:
                if fn is generate_window_naf:
                    for w in (2, 3, 8):
                        fn(w, k)
                elif fn is generate_compact_window_naf:
                    if bit_length(k) < (1 << 16):
                        for w in (2, 3, 16):
                            fn(w, k)
                else:
                    fn(k)
            except Exception:
                exc += 1
    print('%d negative inputs tested (small range plus powers of two and all-ones 16..521 bits); '
          'ValueError/IndexError raised on %d calls (0 expected apart from the documented width/bitlength guards)' % (len(tests), exc))
