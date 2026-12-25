/* TASK-086114: pass 1 of the 9x58 normalize/normalize_var/normalize_weak at magnitude 32 (libsecp521r1 5576d1da).
 * normalize_weak runs the identical pass (field_9x58_impl.h L87-97 == L108-117 == L49-58) and stores t8 unmasked,
 * so its n[8] is the post-pass-1 top limb. Prints extremes; dumps inputs and normalized outputs for a python check. */
#include "secp521r1.c"
#include <stdio.h>
static unsigned long long s = 0x086114ULL;
static uint64_t rnd(void) { s ^= s << 13; s ^= s >> 7; s ^= s << 17; return s; }
static uint64_t below(uint64_t lim) { return lim == UINT64_MAX ? rnd() : rnd() % (lim + 1); }
static void mk(p521_fe *f, const uint64_t *d) { int i; for (i = 0; i < 9; i++) f->n[i] = d[i];
#ifdef VERIFY
    f->magnitude = 32; f->normalized = 0;
#endif
}
static uint64_t maxt8 = 0, maxc8 = 0; static long bad = 0;
static void run(const uint64_t *d, FILE *dump) {
    p521_fe w, a, b; int i; mk(&w, d); mk(&a, d); mk(&b, d);
    p521_fe_normalize_weak(&w); p521_fe_normalize(&a); p521_fe_normalize_var(&b);
    if (w.n[8] > maxt8) maxt8 = w.n[8];
    { uint64_t c8 = w.n[8] - (d[8] & P521_FE_TOPM); if (c8 > maxc8) maxc8 = c8; }   /* carry into t8 from t7 */
    for (i = 0; i < 9; i++) bad += a.n[i] != b.n[i];
    if (dump) { for (i = 0; i < 9; i++) fprintf(dump, "%llu ", (unsigned long long)d[i]); for (i = 0; i < 9; i++) fprintf(dump, "%llu ", (unsigned long long)a.n[i]); fprintf(dump, "\n"); }
}
int main(void) {
    const uint64_t M = P521_FE_M, TOPM = P521_FE_TOPM;
    uint64_t d[9]; int i, k; FILE *dump = fopen("dump.txt", "w");
    /* extreme A: lower limbs at 64M, top at TOPM (x = 0): the maximal carry chain into t8 */
    for (i = 0; i < 8; i++) d[i] = 64 * M; d[8] = TOPM; run(d, dump);
    { p521_fe w; mk(&w, d); p521_fe_normalize_weak(&w); printf("extreme A (n[0..7]=64M, n[8]=TOPM): t8 after pass 1 = 2^57 + %llu\n", (unsigned long long)(w.n[8] - (1ULL << 57))); }
    /* extreme B: everything at the magnitude-32 limit (x = 63, t0 = 64M + 63 = 2^64 - 1, no wrap) */
    for (i = 0; i < 8; i++) d[i] = 64 * M; d[8] = 64 * TOPM; run(d, dump);
    printf("extreme B: 64M + 63 == 2^64 - 1: %d\n", 64 * M + 63 == UINT64_MAX);
    /* random magnitude-32 inputs, biased toward the limits */
    for (k = 0; k < 1000000; k++) {
        for (i = 0; i < 8; i++) d[i] = (rnd() & 1) ? 64 * M - (rnd() & 0xff) : below(64 * M);
        d[8] = (rnd() & 3) ? below(64 * TOPM) : TOPM - (rnd() & 0xff);
        run(d, (k % 997 == 0) ? dump : NULL);
    }
    fclose(dump);
    printf("max t8 after pass 1 = 2^57 + %lld (bound 2^58 - 1 holds: %d); max carry from t7 into t8 = %llu; normalize vs normalize_var limb mismatches = %ld\n",
           (long long)(maxt8 - (1ULL << 57)), (maxt8 >> 58) == 0, (unsigned long long)maxc8, bad);
    return (maxt8 >> 58) != 0 || bad != 0;
}
