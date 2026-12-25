/* Extension check for FND-110830: words of an HD private key after the HD accessor functions.
 * rbitcoin-org/libsecp521r1 5576d1da62415864b2046e0e208ad63f89d95258. Build (D = p521 directory):
 *   FL="-w -DECMULT_WINDOW_SIZE=13 -DENABLE_MODULE_EXTRAKEYS -DENABLE_MODULE_HD -DENABLE_MODULE_SCHNORRSIG \
 *       -DENABLE_MODULE_SILENTPAYMENTS -I$D/include -I$D/src -I$D/../src -I$D"
 *   gcc -O3 -DUSE_FORCE_WIDEMUL_INT64 $FL hdkw.c $D/src/precomputed_ecmult.c $D/src/precomputed_ecmult_gen.c -o hdkw && ./hdkw
 * Fills 192 KB of stack below main with 0xA5, makes one call, copies the region and searches it for each of the
 * eight full 64-bit words of the master key's scalar (8-byte search) and for two adjacent words (16-byte search). */
#include "secp521r1.c"
#include <stdio.h>
#define DEPTH (192 * 1024)
static unsigned char g_copy[DEPTH];
static void opaque(void *p) { __asm__ __volatile__("" : : "r"(p) : "memory"); }
__attribute__((noinline)) static void poison(void) { volatile unsigned char buf[DEPTH]; size_t i; for (i = 0; i < DEPTH; i++) buf[i] = 0xA5; opaque((void *)buf); }
__attribute__((noinline)) static void capture(void) { unsigned char buf[DEPTH]; opaque(buf); memcpy(g_copy, buf, DEPTH); opaque(g_copy); }
static uint64_t kw[8];
static int words(void) { int w, n = 0; size_t off; for (w = 0; w < 8; w++) for (off = 0; off + 8 <= DEPTH; off++) if (memcmp(g_copy + off, &kw[w], 8) == 0) { n++; break; } return n; }
static int pair(void) { size_t off; for (off = 0; off + 16 <= DEPTH; off++) if (memcmp(g_copy + off, &kw[2], 16) == 0) return 1; return 0; }
int main(void) {
    secp521r1_context *ctx = secp521r1_context_create(SECP521R1_CONTEXT_NONE);
    static unsigned char seed[32], ser[146], out66[66]; static secp521r1_hd_xpriv xm, y; int i, j, r, sv;
    for (sv = 0; sv < 3; sv++) {
        for (i = 0; i < 32; i++) seed[i] = (unsigned char)(0x51 + 7 * i + 13 * sv);
        if (!secp521r1_hd_master(ctx, &xm, seed, 32) || !secp521r1_hd_xpriv_serialize(ctx, ser, &xm)) return 2;
        for (i = 0; i < 8; i++) { uint64_t v = 0; for (j = 0; j < 8; j++) v = (v << 8) | xm.data[80 + 66 - 8 * (i + 1) + j]; kw[i] = v; }
#define RUN(label, call) do { poison(); r = (call); capture(); printf("seed %d  %-20s ret=%d  key words on stack: %d of 8  two adjacent words: %d\n", sv, label, r, words(), pair()); } while (0)
        RUN("hd_master", secp521r1_hd_master(ctx, &y, seed, 32));
        RUN("hd_xpriv_parse", secp521r1_hd_xpriv_parse(ctx, &y, ser));
        RUN("hd_xpriv_serialize", secp521r1_hd_xpriv_serialize(ctx, ser, &xm));
        RUN("hd_xpriv_seckey", secp521r1_hd_xpriv_seckey(ctx, out66, &xm));
    }
    return 0;
}
