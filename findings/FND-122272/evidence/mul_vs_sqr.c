/* mul_inner(a, a) vs sqr_inner(a) on the attaining inputs (TASK-109526). */
#include "secp521r1.c"
#include <stdio.h>
int main(void) {
    int m, i, k = 0; unsigned long long x; uint64_t a[9], rs[9], rm[9];
    while (scanf("%d", &m) == 1 && k < 6) {
        for (i = 0; i < 9; i++) { if (scanf("%llu", &x) != 1) return 2; a[i] = x; }
        p521_fe_sqr_inner(rs, a); p521_fe_mul_inner(rm, a, a);
        printf("m=%d mul==sqr: %d r1=2^58%+lld\n", m, memcmp(rs, rm, sizeof rs) == 0, (long long)(rm[1] - (1ULL << 58)));
        k++;
        if (k % 2 == 0) { int skip; for (skip = 0; skip < 2000; skip++) { for (i = 0; i < 10; i++) if (scanf("%llu", &x) != 1) break; } }
    }
    return 0;
}
