/* Stack probe for p521_ecmult_gen at rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258.
 *
 * Build (from a directory holding this file; D = path to the p521 directory of the pinned checkout):
 *   FL="-w -DECMULT_WINDOW_SIZE=13 -DENABLE_MODULE_EXTRAKEYS -DENABLE_MODULE_HD -DENABLE_MODULE_SCHNORRSIG \
 *       -DENABLE_MODULE_SILENTPAYMENTS -I$D/include -I$D/src -I$D/../src -I$D"
 *   gcc -O3 $FL comb_residue_poc.c $D/src/precomputed_ecmult.c $D/src/precomputed_ecmult_gen.c -o poc && ./poc
 *
 * For each of 4 secret keys and each public call it: fills 192 KB of stack below main with 0xA5, makes the call,
 * copies the same region, and searches it for 16 bytes of every comb table entry (stored form). It prints the
 * entry found and the entry the last comb step is expected to select for that key. */
#include "secp521r1.c"
#include <stdio.h>

#define DEPTH (192 * 1024)
static unsigned char g_copy[DEPTH];
static void opaque(void *p) { __asm__ __volatile__("" : : "r"(p) : "memory"); }
__attribute__((noinline)) static void poison(void) { volatile unsigned char buf[DEPTH]; size_t i; for (i = 0; i < DEPTH; i++) buf[i] = 0xA5; opaque((void *)buf); }
__attribute__((noinline)) static void capture(void) { unsigned char buf[DEPTH]; opaque(buf); memcpy(g_copy, buf, DEPTH); opaque(g_copy); }

/* Digit selected in the last comb step (block COMB_BLOCKS-1, comb_off 0), recomputed as in ecmult_gen_impl.h 62-82. */
static int expected_last_index(const secp521r1_context *ctx, const p521_scalar *gn) {
    p521_scalar d; uint32_t recoded[(COMB_BITS + 31) >> 5]; int i; uint32_t bits = 0, sign, tooth, bit_pos;
    memset(recoded, 0, sizeof(recoded));
    p521_scalar_add(&d, &ctx->ecmult_gen_ctx.scalar_offset, gn);
    for (i = 0; i < 2 * P521_SC_WORDS && i < ((COMB_BITS + 31) >> 5); ++i) recoded[i] = p521_scalar_get_bits_limb32(&d, (unsigned int)(32 * i), 32);
    bit_pos = (COMB_BLOCKS - 1) * COMB_TEETH * COMB_SPACING;
    for (tooth = 0; tooth < COMB_TEETH; ++tooth) { bits ^= ((recoded[bit_pos >> 5] >> (bit_pos & 31)) & 1U) << tooth; bit_pos += COMB_SPACING; }
    sign = (bits >> (COMB_TEETH - 1)) & 1;
    return (int)((bits ^ ((uint32_t)0 - sign)) & (COMB_POINTS - 1));
}

static int found_block, found_index;
static int scan_table(void) {
    int bl, ix, hits = 0; size_t off;
    for (bl = 0; bl < COMB_BLOCKS; bl++) for (ix = 0; ix < COMB_POINTS; ix++) {
        const unsigned char *p = (const unsigned char *)&p521_ecmult_gen_prec_table[bl][ix] + 16;
        for (off = 0; off + 16 <= DEPTH; off++) if (g_copy[off] == p[0] && memcmp(g_copy + off, p, 16) == 0) { hits++; found_block = bl; found_index = ix; break; }
    }
    return hits;
}

int main(void) {
    secp521r1_context *ctx = secp521r1_context_create(SECP521R1_CONTEXT_NONE);
    static unsigned char sk66[66], seed[32], tweak[66];
    static secp521r1_pubkey pub; static secp521r1_keypair kp; static secp521r1_hd_xpriv xm; static secp521r1_hd_xpub xp;
    static p521_scalar sk, tw, sum, hd;
    int kv, i, r, total = 0, agree = 0;
#ifdef RANDOMIZE
    { static const unsigned char rseed[32] = { 9, 8, 7, 6, 5, 4, 3, 2, 1 }; if (!secp521r1_context_randomize(ctx, rseed)) return 3; printf("context randomized\n"); }
#endif
    printf("comb %dx%dx%d; last step reads scalar bits %d..%d step %d\n", COMB_BLOCKS, COMB_TEETH, COMB_SPACING,
           (COMB_BLOCKS - 1) * COMB_TEETH * COMB_SPACING, (COMB_BLOCKS - 1) * COMB_TEETH * COMB_SPACING + (COMB_TEETH - 1) * COMB_SPACING, COMB_SPACING);
    for (kv = 0; kv < 4; kv++) {
        int e_sk, e_sum, e_hd, n;
        for (i = 0; i < 66; i++) { sk66[i] = (unsigned char)(0x11 + 3 * i + 29 * kv * (i + 1)); tweak[i] = (unsigned char)(0x77 ^ (5 * i)); }
        sk66[0] = 0; tweak[0] = 0;
        for (i = 0; i < 32; i++) seed[i] = (unsigned char)(0x51 + 7 * i + kv);
        p521_scalar_set_b66(&sk, sk66, NULL); p521_scalar_set_b66(&tw, tweak, NULL); p521_scalar_add(&sum, &sk, &tw);
        if (!secp521r1_hd_master(ctx, &xm, seed, 32)) return 2;
        p521_scalar_set_b66(&hd, xm.data + 80, NULL);
        e_sk = expected_last_index(ctx, &sk); e_sum = expected_last_index(ctx, &sum); e_hd = expected_last_index(ctx, &hd);

#define RUN(label, call, expect) do { poison(); r = (call); capture(); n = scan_table(); total += n; \
        if (n) { printf("key %d  %-22s ret=%d  table entries on stack=%d  found block=%d index=%d  expected index=%d%s\n", kv, label, r, n, found_block, found_index, expect, found_index == (expect) ? "  MATCH" : ""); if (found_index == (expect)) agree++; } \
        else printf("key %d  %-22s ret=%d  table entries on stack=0\n", kv, label, r); } while (0)
        RUN("ec_pubkey_create", secp521r1_ec_pubkey_create(ctx, &pub, sk66), e_sk);
        RUN("keypair_create", secp521r1_keypair_create(ctx, &kp, sk66), e_sk);
        RUN("keypair_tweak_add", secp521r1_keypair_tweak_add(ctx, &kp, tweak), e_sum);
        RUN("hd_xpub_from_xpriv", secp521r1_hd_xpub_from_xpriv(ctx, &xp, &xm), e_hd);
    }
    printf("total table entries found: %d, of which equal to the expected secret digit: %d\n", total, agree);
    return 0;
}
