#include <stdio.h>
#include <stdint.h>
#include <string.h>
#define ECMULT_WINDOW_SIZE 17
#include "p521/src/secp521r1.c"

/* Build a tiny in-memory odd-multiples table for G (only needs 2^(17-2) = 32768 entries -> 4.3 MB heap)
 * OR verify exact wNAF digit truncation at WINDOW_G = 17 (digits in [-65535, +65535]) when assigned to
 * a 16-bit signed int (permitted by src/assumptions.h:27: STATIC_ASSERT(UINT_MAX <= UINT32_MAX)). */
int main(void) {
    /* Verify p521_wnaf_g_t is int32_t when WINDOW_G == 17 */
    printf("WINDOW_G=%d sizeof(p521_wnaf_g_t)=%zu P521_WNAF_G_MAX_W=%d\n",
           WINDOW_G, sizeof(p521_wnaf_g_t), P521_WNAF_G_MAX_W);

    /* Construct scalar s = 0x8001 = 32769 (smallest odd digit exceeding INT16_MAX = 32767) */
    p521_scalar sc, w0, w1;
    p521_scalar_set_int(&sc, 32769U);

    /* Full wNAF (p521_ecmult path) and split-G wNAF (p521_ecmult + p521_ecmult_verify_antipa path) */
    p521_wnaf_g_t wnaf_full[P521_WNAF_LEN];
    p521_wnaf_g_t wnaf_w0[P521_WNAF_HALF_LEN];
    p521_wnaf_g_t wnaf_w1[P521_WNAF_HALF_LEN];
    int bits_full = p521_ecmult_wnaf_g(wnaf_full, P521_WNAF_LEN, &sc, WINDOW_G);
    p521_scalar_split_g(&w0, &w1, &sc);
    int bits_w0 = p521_ecmult_wnaf_g(wnaf_w0, P521_WNAF_HALF_LEN, &w0, WINDOW_G);
    int bits_w1 = p521_ecmult_wnaf_g(wnaf_w1, P521_WNAF_HALF_LEN, &w1, WINDOW_G);

    int32_t d_full = wnaf_full[0];
    int32_t d_w0 = wnaf_w0[0];
    int16_t n16_full = (int16_t)d_full; /* Two's-complement narrowing on 16-bit int host */
    int16_t n16_w0 = (int16_t)d_w0;

    printf("Scalar s=32769: bits_full=%d wnaf_full[0]=%d -> 16-bit int n=%d\n", bits_full, (int)d_full, (int)n16_full);
    printf("Split-G w0=32769: bits_w0=%d bits_w1=%d wnaf_w0[0]=%d -> 16-bit int n=%d\n",
           bits_w0, bits_w1, (int)d_w0, (int)n16_w0);
    printf("Table index (exact int32_t): (%d - 1) >> 1 = %d (positive sign)\n", (int)d_w0, (int)((d_w0 - 1) >> 1));
    printf("Table index (16-bit int n):  (-(%d) - 1) >> 1 = %d (NEGATED sign!)\n", (int)n16_w0, (int)((-(int)n16_w0 - 1) >> 1));

    /* Compute actual P-521 curve point difference: exact 32769*G vs truncated (-32767)*G */
    p521_gej p_exact, p_trunc, diff;
    p521_scalar sc_exact, sc_trunc;
    p521_scalar_set_int(&sc_exact, 32769U);
    p521_scalar_set_int(&sc_trunc, 32767U);
    p521_scalar_negate(&sc_trunc, &sc_trunc);
    p521_ecmult_const(&p_exact, &p521_ge_const_g, &sc_exact);
    p521_ecmult_const(&p_trunc, &p521_ge_const_g, &sc_trunc);
    p521_gej_neg(&diff, &p_trunc);
    p521_gej_add_var(&diff, &diff, &p_exact, NULL);
    printf("Exact 32769*G equals truncated (-32767)*G? %d (diff is infinity=%d, delta=65536*G)\n",
           p521_gej_eq_var(&p_exact, &p_trunc), p521_gej_is_infinity(&diff));

    /* Count how many non-zero wNAF digits exceed 16-bit signed int range on a realistic 521-bit Schnorr verification scalar */
    unsigned char s_bytes[66];
    for (int i = 0; i < 66; i++) s_bytes[i] = (unsigned char)(0x5A ^ (i * 17));
    s_bytes[0] &= 1;
    int ov = 0;
    p521_scalar rand_w, rw0, rw1;
    p521_scalar_set_b66(&rand_w, s_bytes, &ov);
    p521_scalar_split_g(&rw0, &rw1, &rand_w);
    int b0 = p521_ecmult_wnaf_g(wnaf_w0, P521_WNAF_HALF_LEN, &rw0, WINDOW_G);
    int b1 = p521_ecmult_wnaf_g(wnaf_w1, P521_WNAF_HALF_LEN, &rw1, WINDOW_G);
    int total_nz = 0, trunc_cnt = 0;
    for (int i = 0; i < b0; i++) {
        if (wnaf_w0[i] != 0) {
            total_nz++;
            if (wnaf_w0[i] > 32767 || wnaf_w0[i] < -32767) trunc_cnt++;
        }
    }
    for (int i = 0; i < b1; i++) {
        if (wnaf_w1[i] != 0) {
            total_nz++;
            if (wnaf_w1[i] > 32767 || wnaf_w1[i] < -32767) trunc_cnt++;
        }
    }
    printf("Realistic 521-bit scalar (WINDOW_G=17): %d / %d non-zero split-G wNAF digits exceed [-32767, 32767] and silently truncate!\n",
           trunc_cnt, total_nz);
    return 0;
}
