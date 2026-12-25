/* Same check against the archive built by the project's Makefile (make CFLAGS="-O3 -flto"), public functions only:
 *   gcc -O2 -w -DECMULT_WINDOW_SIZE=13 -I$D/include -I$D/src -I$D/../src sign_lto_lib.c <dir>/libsecp521r1.a -o p && ./p
 * One key, 12 messages. Internal headers are included only for the type and extern declaration of the table. */
#include <stdio.h>
#include <string.h>
#include "secp521r1.h"
#include "secp521r1_extrakeys.h"
#include "secp521r1_schnorrsig.h"
#include "util.h"
#include "group.h"
#include "ecmult_gen.h"
#include "precomputed_ecmult_gen.h"
#define DEPTH (192 * 1024)
static unsigned char g_copy[DEPTH];
static void opaque(void *p) { __asm__ __volatile__("" : : "r"(p) : "memory"); }
__attribute__((noinline)) static void poison(void) { volatile unsigned char buf[DEPTH]; size_t i; for (i = 0; i < DEPTH; i++) buf[i] = 0xA5; opaque((void *)buf); }
__attribute__((noinline)) static void capture(void) { unsigned char buf[DEPTH]; opaque(buf); memcpy(g_copy, buf, DEPTH); opaque(g_copy); }
int main(void) { secp521r1_context *ctx = secp521r1_context_create(SECP521R1_CONTEXT_NONE); static unsigned char sk66[66], msg[32], sig[132]; static secp521r1_keypair kp; int i, mi, r, any = 0; int seen[32] = {0}, distinct = 0;
  for (i = 0; i < 66; i++) sk66[i] = (unsigned char)(0x11 + 3 * i); sk66[0] = 0; if (!secp521r1_keypair_create(ctx, &kp, sk66)) return 2;
  for (mi = 0; mi < 12; mi++) { int bl, ix, found = 0, fb = -1, fi = -1; size_t off; for (i = 0; i < 32; i++) msg[i] = (unsigned char)(i + 31 * mi);
    poison(); r = secp521r1_schnorrsig_sign(ctx, sig, msg, 32, &kp, NULL); capture();
    for (bl = 0; bl < COMB_BLOCKS; bl++) for (ix = 0; ix < COMB_POINTS; ix++) { const unsigned char *p = (const unsigned char *)&p521_ecmult_gen_prec_table[bl][ix] + 16; for (off = 0; off + 16 <= DEPTH; off++) if (memcmp(g_copy + off, p, 16) == 0) { found++; fb = bl; fi = ix; break; } }
    printf("msg %2d sign ret=%d entries=%d block=%d index=%d\n", mi, r, found, fb, fi); if (found) { any++; if (!seen[fi]) { seen[fi] = 1; distinct++; } } }
  printf("same key, 12 messages: signatures with a table entry left: %d; distinct indices: %d\n", any, distinct); return 0; }
