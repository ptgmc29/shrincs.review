/* Same probe against the library archive as the project's own Makefile builds it:
 *   make -C p521 B=<dir> CFLAGS=-O3 <dir>/libsecp521r1.a
 *   gcc -O2 -w -DECMULT_WINDOW_SIZE=13 -I$D/include -I$D/src -I$D/../src comb_residue_lib.c <dir>/libsecp521r1.a -o poc_lib && ./poc_lib
 * Only public functions are called. The internal headers are included for the type and extern declaration of the
 * comb table (a data symbol of the archive); no library code is compiled into this file. */
#include <stdio.h>
#include <string.h>
#include "secp521r1.h"
#include "secp521r1_extrakeys.h"
#include "util.h"
#include "group.h"
#include "ecmult_gen.h"
#include "precomputed_ecmult_gen.h"

#define DEPTH (192 * 1024)
static unsigned char g_copy[DEPTH];
static void opaque(void *p) { __asm__ __volatile__("" : : "r"(p) : "memory"); }
__attribute__((noinline)) static void poison(void) { volatile unsigned char buf[DEPTH]; size_t i; for (i = 0; i < DEPTH; i++) buf[i] = 0xA5; opaque((void *)buf); }
__attribute__((noinline)) static void capture(void) { unsigned char buf[DEPTH]; opaque(buf); memcpy(g_copy, buf, DEPTH); opaque(g_copy); }

int main(void) {
    secp521r1_context *ctx = secp521r1_context_create(SECP521R1_CONTEXT_NONE);
    static unsigned char sk66[66]; static secp521r1_pubkey pub; static secp521r1_keypair kp;
    int kv, i, r, bl, ix, which; size_t off;
    for (kv = 0; kv < 4; kv++) {
        for (i = 0; i < 66; i++) sk66[i] = (unsigned char)(0x11 + 3 * i + 29 * kv * (i + 1));
        sk66[0] = 0;
        for (which = 0; which < 2; which++) {
            int hits = 0, fb = -1, fi = -1;
            poison(); r = which ? secp521r1_keypair_create(ctx, &kp, sk66) : secp521r1_ec_pubkey_create(ctx, &pub, sk66); capture();
            for (bl = 0; bl < COMB_BLOCKS; bl++) for (ix = 0; ix < COMB_POINTS; ix++) {
                const unsigned char *p = (const unsigned char *)&p521_ecmult_gen_prec_table[bl][ix] + 16;
                for (off = 0; off + 16 <= DEPTH; off++) if (g_copy[off] == p[0] && memcmp(g_copy + off, p, 16) == 0) { hits++; fb = bl; fi = ix; break; }
            }
            printf("key %d  %-18s ret=%d  table entries on stack=%d  block=%d index=%d\n", kv, which ? "keypair_create" : "ec_pubkey_create", r, hits, fb, fi);
        }
    }
    return 0;
}
