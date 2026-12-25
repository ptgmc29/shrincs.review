#include <stdio.h>
#include <string.h>
#include "secp521r1.c"  /* compile with -I$L/src */
extern unsigned long g_muldi3_calls, g_carry_taken;
static unsigned long long st = 0x9e3779b97f4a7c15ULL;
static unsigned char rb(void){ st ^= st << 13; st ^= st >> 7; st ^= st << 17; return (unsigned char)(st >> 24); }
int main(int argc, char **argv) {
    int n = argc > 1 ? atoi(argv[1]) : 40, i, j, bad = 0;
    unsigned long mn=~0UL,mx=0,cmin=~0UL,cmax=0; 
    p521_scalar one; p521_scalar_set_int(&one, 1);
    printf("# p521_scalar_inverse (ECDSA k^-1, const-time SafeGCD p521_modinv32): per-secret __muldi3 calls and carry-branch fall-throughs\n");
    for (i = 0; i < n; i++) {
        unsigned char b[66]; p521_scalar k, r, t; int of;
        for (j = 0; j < 66; j++) b[j] = rb(); b[0] &= 1;
        if (i == 0) { memset(b, 0, 66); b[65] = 1; }          /* k = 1 */
        if (i == 1) { memset(b, 0, 66); b[65] = 2; }          /* k = 2 */
        p521_scalar_set_b66(&k, b, &of);
        if (p521_scalar_is_zero(&k)) continue;
        g_muldi3_calls = g_carry_taken = 0;
        p521_scalar_inverse(&r, &k);
        if (g_carry_taken<cmin)cmin=g_carry_taken; if(g_carry_taken>cmax)cmax=g_carry_taken;
        if (g_muldi3_calls<mn)mn=g_muldi3_calls; if(g_muldi3_calls>mx)mx=g_muldi3_calls;
        printf("inv k#%02d k[top]=%02x%02x%02x calls=%lu carry=%lu", i, b[0], b[1], b[2], g_muldi3_calls, g_carry_taken);
        g_muldi3_calls = g_carry_taken = 0;
        p521_scalar_mul(&t, &r, &k);
        printf("  | scalar_mul(k^-1,k): calls=%lu carry=%lu ok=%d\n", g_muldi3_calls, g_carry_taken, p521_scalar_eq(&t, &one));
        if (!p521_scalar_eq(&t, &one)) bad++;
    }
    printf("SUMMARY scalar_inverse: calls min=%lu max=%lu, carry fall-throughs min=%lu max=%lu, wrong results=%d\n", mn, mx, cmin, cmax, bad);
    mn=~0UL;mx=0;cmin=~0UL;cmax=0;
    for (i = 0; i < n; i++) {
        unsigned char b[66]; p521_fe a, r, t;
        for (j = 0; j < 66; j++) b[j] = rb(); b[0] &= 1;
        if (!p521_fe_set_bytes_limit(&a, b)) continue;
        if (p521_fe_normalizes_to_zero(&a)) continue;
        g_muldi3_calls = g_carry_taken = 0;
        p521_fe_inv(&r, &a);
        if (g_carry_taken<cmin)cmin=g_carry_taken; if(g_carry_taken>cmax)cmax=g_carry_taken;
        if (g_muldi3_calls<mn)mn=g_muldi3_calls; if(g_muldi3_calls>mx)mx=g_muldi3_calls;
        p521_fe_mul(&t, &r, &a); p521_fe_normalize(&t);
    }
    printf("SUMMARY fe_inv: calls min=%lu max=%lu, carry fall-throughs min=%lu max=%lu\n", mn, mx, cmin, cmax);
    return 0;
}
