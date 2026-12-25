/* perm_only.c - does p521_keccak_f1600 by itself leave lanes of its result in unused stack?
 * The state lives in static memory, so any copy found on the stack was put there by the
 * compiled permutation. Written for this record; includes the pinned library source. */
#include "secp521r1.c"
#include <stdio.h>
#define REGION (64 * 1024)
static unsigned char snap[REGION];
static volatile unsigned char *volatile sink;
static uint64_t state[25], before[25];
static void __attribute__((noinline)) poison(void) { volatile unsigned char b[REGION]; size_t i; for (i = 0; i < REGION; i++) b[i] = 0xAA; sink = b; }
static void __attribute__((noinline)) capture(void) { volatile unsigned char b[REGION]; size_t i; sink = b; for (i = 0; i < REGION; i++) snap[i] = b[i]; }
static void __attribute__((noinline)) run(void) { p521_keccak_f1600(state); }
static int find64(uint64_t v) { size_t i; for (i = 0; i + 8 <= REGION; i++) if (memcmp(snap + i, &v, 8) == 0) return 1; return 0; }
int main(void) {
    int i, n_out = 0, n_in = 0; size_t t = 0, j;
    for (i = 0; i < 25; i++) state[i] = before[i] = 0x0123456789abcdefULL * (uint64_t)(2 * i + 3) ^ ((uint64_t)i << 56);
    poison(); run(); capture();
    for (j = 0; j < REGION; j++) t += snap[j] != 0xAA;
    printf("stack bytes written by p521_keccak_f1600: %lu\n", (unsigned long)t);
    printf("lanes of the result left on the stack:");
    for (i = 0; i < 25; i++) if (find64(state[i])) { printf(" %d", i); n_out++; }
    printf("  (%d of 25)\nlanes of the input left on the stack:", n_out);
    for (i = 0; i < 25; i++) if (find64(before[i])) { printf(" %d", i); n_in++; }
    printf("  (%d of 25)\n", n_in);
    return 0;
}
