# Exact python model of p521_fe_sqr_inner (secp521r1_field_mul.h L265-335, INT128_STRUCT; native L123-155 is the same math).
M = 2**58 - 1; MTOP = 2**57 - 1; W64 = 2**64 - 1; W128 = 2**128 - 1
def sqr(a):
    a0, a1, a2, a3, a4, a5, a6, a7, a8 = a
    d = lambda x: (x << 1) & W64
    q = lambda x: (x << 2) & W64
    d0, d1, d2, d3, d5, d6, d7, d8 = d(a0), d(a1), d(a2), d(a3), d(a5), d(a6), d(a7), d(a8)
    q1, q2, q3, q4, q5, q6, q7 = q(a1), q(a2), q(a3), q(a4), q(a5), q(a6), q(a7)
    rows = [
        [(a0, a0), (q1, a8), (q2, a7), (q3, a6), (q4, a5)],
        [(d0, a1), (q2, a8), (q3, a7), (q4, a6), (d5, a5)],
        [(d0, a2), (a1, a1), (q3, a8), (q4, a7), (q5, a6)],
        [(d0, a3), (d1, a2), (q4, a8), (q5, a7), (d6, a6)],
        [(d0, a4), (d1, a3), (a2, a2), (q5, a8), (q6, a7)],
        [(d0, a5), (d1, a4), (d2, a3), (q6, a8), (d7, a7)],
        [(d0, a6), (d1, a5), (d2, a4), (a3, a3), (q7, a8)],
        [(d0, a7), (d1, a6), (d2, a5), (d3, a4), (d8, a8)],
        [(d0, a8), (d1, a7), (d2, a6), (d3, a5), (a4, a4)],
    ]
    c = 0; t = []
    for k, row in enumerate(rows):
        for x, y in row: c = (c + x * y) & W128
        if k < 8: t.append(c & M); c >>= 58
        else: t.append(c & MTOP); c >>= 57
    c8 = c
    c = (c + t[0]) & W128; t[0] = c & M; carry = c >> 58
    t[1] = (t[1] + carry) & W64
    return t, carry, c8
