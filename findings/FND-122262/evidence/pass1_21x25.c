/* TASK-099006: 21x25 normalize_weak pass 1 at magnitude 32 (libsecp521r1 5576d1da, -DUSE_FORCE_WIDEMUL_INT64). */
#include "secp521r1.c"
#include <stdio.h>
int main(void) {
    p521_fe w, a, v; int i;
    for (i = 0; i < 20; i++) w.n[i] = 64 * P521_FE_M;
    w.n[20] = P521_FE_TOPM;
#ifdef VERIFY
    w.magnitude = 32; w.normalized = 0;
#endif
    a = w; v = w;
    p521_fe_normalize_weak(&w); p521_fe_normalize(&a); p521_fe_normalize_var(&v);
    printf("21x25 extreme (n[0..19]=64M, n[20]=TOPM): t[20] after pass 1 = 2^21 + %ld; (t[20] >> 22) == 0: %d; normalize == normalize_var: %d\n",
           (long)w.n[20] - (1L << 21), (w.n[20] >> 22) == 0, memcmp(a.n, v.n, sizeof a.n) == 0);
    return 0;
}
