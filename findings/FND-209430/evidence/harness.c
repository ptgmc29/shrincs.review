/* Runs the pinned p521_scalar_inverse (modinv32) and p521_scalar_mul (p521_mul64)
 * of libsecp521r1 5576d1da, built with -DUSE_FORCE_WIDEMUL_INT64 as on 32-bit
 * Xtensa, with every int64 product routed through the LX106 libgcc helper model
 * (xt_helpers.h). Prints per-call helper instruction counts per secret input. */
#include "secp521r1.c"
#include <stdio.h>
unsigned long long xt_calls, xt_insns, xt_carries;
static uint64_t s = 0x243f6a8885a308d3ULL;
static uint64_t rnd(void) { s ^= s << 13; s ^= s >> 7; s ^= s << 17; return s; }
static void rnd_scalar(p521_scalar *k) {
    unsigned char b[66]; int i, of;
    do { for (i = 0; i < 66; i++) b[i] = (unsigned char)rnd(); b[0] &= 1;
         p521_scalar_set_b66(k, b, &of); } while (of || p521_scalar_is_zero(k));
}
int main(int argc, char **argv) {
    int n = argc > 1 ? atoi(argv[1]) : 200, i, bad = 0;
    unsigned long long imin = ~0ULL, imax = 0, cmin = ~0ULL, cmax = 0, calls0 = 0;
    unsigned long long mmin = ~0ULL, mmax = 0, mcalls = 0;
    p521_scalar one; p521_scalar_set_int(&one, 1);
    for (i = 0; i < n; i++) {
        p521_scalar k, ki, t, d, e;
        rnd_scalar(&k);
        xt_calls = xt_insns = xt_carries = 0;
        p521_scalar_inverse(&ki, &k);
        if (i == 0) calls0 = xt_calls;
        if (xt_calls != calls0) bad++;
        if (xt_insns < imin) imin = xt_insns; if (xt_insns > imax) imax = xt_insns;
        if (xt_carries < cmin) cmin = xt_carries; if (xt_carries > cmax) cmax = xt_carries;
        if (i < 5) printf("inverse k#%d: helper calls %llu, helper insns %llu, carries %llu\n", i, xt_calls, xt_insns, xt_carries);
        p521_scalar_mul(&t, &k, &ki);           /* check k * k^-1 == 1 */
        if (!p521_scalar_eq(&t, &one)) bad++;
        rnd_scalar(&d); rnd_scalar(&e);
        xt_calls = xt_insns = xt_carries = 0;
        p521_scalar_mul(&t, &d, &e);
        mcalls = xt_calls;
        if (xt_insns < mmin) mmin = xt_insns; if (xt_insns > mmax) mmax = xt_insns;
    }
    printf("p521_scalar_inverse over %d random scalars: %llu __umulsidi3 calls each; helper insns %llu..%llu (spread %llu); carries %llu..%llu\n",
           n, calls0, imin, imax, imax - imin, cmin, cmax);
    printf("p521_scalar_mul over %d random pairs: %llu __umulsidi3 calls each; helper insns %llu..%llu (spread %llu)\n",
           n, mcalls, mmin, mmax, mmax - mmin);
    printf("inverse checks failed: %d\n", bad);
    return bad != 0;
}
