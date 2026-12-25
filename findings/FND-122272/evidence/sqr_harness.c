/* TASK-109526: run the pinned p521_fe_sqr_inner on inputs from search.py; print all 9 output limbs. */
#include "secp521r1.c"
#include <stdio.h>
int main(void) {
    int m, i; unsigned long long x; uint64_t a[9], r[9];
    while (scanf("%d", &m) == 1) {
        for (i = 0; i < 9; i++) { if (scanf("%llu", &x) != 1) return 2; a[i] = x; }
        p521_fe_sqr_inner(r, a);
        printf("%d", m); for (i = 0; i < 9; i++) printf(" %llu", (unsigned long long)r[i]); printf("\n");
    }
    return 0;
}
