# Analytic bounds for p521_scalar_mul's folds (scalar_impl.h L295-321), exact integers.
N = 0x01fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409
NC = 2**521 - N; T = 2**521
H0max = ((N - 1) ** 2) >> 521                      # inputs are scalars < n
m1_ub = (T - 1) + H0max * NC                        # L0 <= 2^521 - 1
H1_ub = m1_ub >> 521
m2_ub = (T - 1) + H1_ub * NC
H0, m1 = ((N-1)**2) >> 521, ((N-1)**2 & (T-1)) + (((N-1)**2) >> 521) * NC
print(f"NC < 2^259: {NC < 2**259}; NC^2 < 2^518: {NC*NC < 2**518}")
print(f"H1 upper bound = NC - {NC - H1_ub}; a = b = n-1 gives H1 = NC - {NC - (m1 >> 521)}")
print(f"H1*NC < 2^518: {H1_ub * NC < 2**518}; m2 <= 2^521 - 1 + H1ub*NC < 2^521 + 2^518: {m2_ub < T + 2**518}; 2^521 + 2^518 < 2n: {T + 2**518 < 2*N}")
print(f"record's claimed max n + 2NC - 1 vs true upper bound: true bound exceeds it by ~2^{(m2_ub - (N + 2*NC - 1)).bit_length() - 1}")
print(f"m2 needs at most {m2_ub.bit_length()} bits, so m2[9] == 0 (L321): {m2_ub < 2**576}")
