/* Model run: libsecp521r1 @5576d1da built for rv32ia (no M), where every 64-bit product is a __muldi3 libcall
   and every 32-bit product a __mulsi3 libcall, as on CRIS < v10. model_helpers.c computes the exact
   CRIS v8 helper-instruction cost of each call (cris_cost.c, checked against cris_sim.py). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef struct { unsigned long long w[64]; } p521_scalar, p521_fe;   /* opaque storage; all calls go through libwrap.c */
void w_scalar_set_b66(p521_scalar *, const unsigned char *, int *); int w_scalar_is_zero(const p521_scalar *);
void w_scalar_inverse(p521_scalar *, const p521_scalar *); void w_scalar_mul(p521_scalar *, const p521_scalar *, const p521_scalar *);
int w_scalar_is_one(const p521_scalar *); int w_fe_set(p521_fe *, const unsigned char *);
void w_fe_inv(p521_fe *, const p521_fe *); void w_fe_mul(p521_fe *, const p521_fe *, const p521_fe *); int w_fe_is_one(const p521_fe *);
void m_reset(void); unsigned long long m_cost(void); unsigned long m_dcalls(void), m_scalls(void), m_short(void);
static unsigned long long st = 0x9e3779b97f4a7c15ULL;
static unsigned char rb(void){ st ^= st << 13; st ^= st >> 7; st ^= st << 17; return (unsigned char)(st >> 24); }
static unsigned long long seen[4096]; static int nseen;
static void see(unsigned long long c){ int s; for (s = 0; s < nseen && seen[s] != c; s++); if (s == nseen && nseen < 4096) seen[nseen++] = c; }
int main(int argc, char **argv) {
    int n = argc > 1 ? atoi(argv[1]) : 40, i, j, bad = 0;
    unsigned long long cmin, cmax, c; unsigned long smn, smx, dmn, dmx, s;
    printf("# CRIS v8 helper instructions (umulsidi3.S + mulsi3.S paths) per secret, model build\n");
    cmin = ~0ULL; cmax = 0; smn = dmn = ~0UL; smx = dmx = 0; nseen = 0;
    for (i = 0; i < n; i++) {
        unsigned char b[66]; p521_scalar k, r, t; int of;
        for (j = 0; j < 66; j++) b[j] = rb(); b[0] &= 1;
        if (i == 0) { memset(b, 0, 66); b[65] = 1; }
        if (i == 1) { memset(b, 0, 66); b[65] = 2; }
        w_scalar_set_b66(&k, b, &of);
        if (w_scalar_is_zero(&k)) continue;
        m_reset(); w_scalar_inverse(&r, &k); c = m_cost(); s = m_short();
        if (c < cmin) cmin = c; if (c > cmax) cmax = c; if (s < smn) smn = s; if (s > smx) smx = s;
        if (m_dcalls() < dmn) dmn = m_dcalls(); if (m_dcalls() > dmx) dmx = m_dcalls(); see(c);
        printf("inv k#%03d k[top]=%02x%02x%02x muldi3=%lu mulsi3=%lu short-umulsidi3=%lu helper-insns=%llu", i, b[0], b[1], b[2], m_dcalls(), m_scalls(), s, c);
        m_reset(); w_scalar_mul(&t, &r, &k);
        printf(" | scalar_mul(k^-1,k): muldi3=%lu helper-insns=%llu ok=%d\n", m_dcalls(), m_cost(), w_scalar_is_one(&t));
        if (!w_scalar_is_one(&t)) bad++;
    }
    printf("SUMMARY scalar_inverse: __muldi3 calls %lu..%lu, short __umulsidi3 paths %lu..%lu, helper insns %llu..%llu (%d distinct of %d), wrong results=%d\n", dmn, dmx, smn, smx, cmin, cmax, nseen, n, bad);
    cmin = ~0ULL; cmax = 0; smn = ~0UL; smx = 0; nseen = 0; bad = 0;
    for (i = 0; i < n; i++) {
        unsigned char b[66]; p521_fe a, r, t;
        for (j = 0; j < 66; j++) b[j] = rb(); b[0] &= 1;
        if (!w_fe_set(&a, b)) continue;
        m_reset(); w_fe_inv(&r, &a); c = m_cost(); s = m_short();
        if (c < cmin) cmin = c; if (c > cmax) cmax = c; if (s < smn) smn = s; if (s > smx) smx = s; see(c);
        w_fe_mul(&t, &r, &a); if (!w_fe_is_one(&t)) bad++;
    }
    printf("SUMMARY fe_inv: short __umulsidi3 paths %lu..%lu, helper insns %llu..%llu (%d distinct), wrong results=%d\n", smn, smx, cmin, cmax, nseen, bad);
    cmin = ~0ULL; cmax = 0; smn = ~0UL; smx = 0; nseen = 0;
    for (i = 0; i < n; i++) {
        unsigned char b[66], b2[66]; p521_fe a, a2, r;
        for (j = 0; j < 66; j++) { b[j] = rb(); b2[j] = rb(); } b[0] &= 1; b2[0] &= 1;
        if (!w_fe_set(&a, b) || !w_fe_set(&a2, b2)) continue;
        m_reset(); w_fe_mul(&r, &a, &a2); c = m_cost(); s = m_short();
        if (c < cmin) cmin = c; if (c > cmax) cmax = c; if (s < smn) smn = s; if (s > smx) smx = s; see(c);
    }
    printf("SUMMARY fe_mul: __muldi3 calls %lu, short __umulsidi3 paths %lu..%lu, helper insns %llu..%llu (%d distinct)\n", m_dcalls(), smn, smx, cmin, cmax, nseen);
    return 0;
}
