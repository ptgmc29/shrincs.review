/* subb_paths.c - own harness. Calls p521_scalar_add(d, offset, k) for many k derived from a seed, where
 * offset is the scalar offset of a freshly created (not randomised) context, as p521_ecmult_gen does with
 * a signing nonce at ecmult_gen_impl.h line 62. Each call is bracketed by mark()/mark_end() so the
 * emulator's block log can be cut per call. Prints offset and every k in hex so a script can compute, for
 * each call, the borrow bits of the trial subtraction (k + offset) - n and compare them with the path. */
#include "secp521r1.c"
#include <stdio.h>
#include <stdlib.h>
static volatile int mark_sink;
__attribute__((noinline)) void mark(int n) { mark_sink = n; }
__attribute__((noinline)) void mark_end(void) { mark_sink = -1; }
__attribute__((noinline)) static void one_add(p521_scalar *d, const p521_scalar *off, const p521_scalar *k) {
    mark(1); p521_scalar_add(d, off, k); mark_end();
}
static uint64_t lcg;
static void fill(unsigned char *b, size_t n) { size_t i; for (i = 0; i < n; i++) { lcg = lcg * 6364136223846793005ULL + 1442695040888963407ULL; b[i] = (unsigned char)(lcg >> 56); } }
static void hex(const char *label, const p521_scalar *s) { unsigned char b[66]; int i; p521_scalar_get_b66(b, s); printf("%s ", label); for (i = 0; i < 66; i++) printf("%02x", b[i]); printf("\n"); }
int main(int argc, char **argv) {
    int n = argc > 1 ? atoi(argv[1]) : 100, i, ov;
    secp521r1_context *ctx = secp521r1_context_create(SECP521R1_CONTEXT_NONE);
    p521_scalar k, d;
    unsigned char b[66];
    lcg = 0x243f6a8885a308d3ULL;
    hex("offset", &ctx->ecmult_gen_ctx.scalar_offset);
    for (i = 0; i < n; i++) {
        fill(b, 66); b[0] &= 1;
        p521_scalar_set_b66(&k, b, &ov);      /* reduced below n */
        hex("k", &k);
        fflush(stdout);
        one_add(&d, &ctx->ecmult_gen_ctx.scalar_offset, &k);
    }
    printf("done\n");
    return 0;
}
