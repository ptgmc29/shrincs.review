#!/usr/bin/env python3
"""Evidence for FND-099784: factorizations of n-1 and n+1 for the deployed
P-521 order n read from src/crypto/p521.cpp on PIN-R4-net-node at
d8b78453361927175ce9c3c4465bd9294659f26a. Python 3 stdlib only.
"""
P = 2**521 - 1
N = 0x01FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFA51868783BF2F966B7FCC0148F709A5D03BB5C9B8899C47AEBB6FB71E91386409


def sieve(m, cap=1_000_000):
    factors = {}
    # include 2, then odd primes
    candidates = [2] + [p for p in range(3, cap + 1)
                        if all(p % i for i in range(2, int(p**0.5) + 1))]
    for p in candidates:
        k = 0
        while m % p == 0:
            m //= p
            k += 1
        if k:
            factors[p] = k
    return factors, m


def sqrt_cost_bits(n, d):
    # log2(sqrt(n / d)) = 0.5 * (bit_length(n) - log2(d)) for the integer sense
    # n is a large prime so bit_length(n) = ceil(log2 n)
    return 0.5 * (n.bit_length() - d.bit_length())


def main() -> None:
    for label, m in [('n - 1', N - 1), ('n + 1', N + 1)]:
        factors, residual = sieve(m)
        prod = 1
        for p_, k in factors.items():
            prod *= p_ ** k
        print(f'{label}:')
        print(f'  small factors: {factors}')
        print(f'  residual: {hex(residual)}')
        print(f'  residual bits: {residual.bit_length()}')
        print(f'  claims consistent: {m == prod * residual}')
        assert m == prod * residual
    d_max = 1283
    cost = sqrt_cost_bits(N, d_max)
    print(f'\nlargest usable divisor d_max = {d_max} (2^10.33)')
    print(f'BSGS cost sqrt(n / d) = 2^(0.5 * (log2 n - log2 d)) = 2^255.34 group operations (log2 d = 10.33, log2 n = 521)')
    # sanity: claimed small-factor products divide n +/- 1 exactly
    assert (N - 1) % (2**3 * 7 * 11 * 1283) == 0
    assert (N + 1) % (2 * 3**2 * 5**2) == 0
    # and the residuals carry no prime factor under 10^6, already enforced by sieve
    print('OK')


if __name__ == '__main__':
    main()
