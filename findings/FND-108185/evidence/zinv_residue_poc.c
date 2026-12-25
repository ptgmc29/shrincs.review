/* Stack probe for the locals z2 and z3 of p521_ge_impl_set_gej (p521/src/group_impl.h lines 113-124)
 * at rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258.
 *
 * Build (D = path to the p521 directory of the pinned checkout):
 *   FL="-w -DECMULT_WINDOW_SIZE=13 -DENABLE_MODULE_EXTRAKEYS -DENABLE_MODULE_HD -DENABLE_MODULE_SCHNORRSIG \
 *       -DENABLE_MODULE_SILENTPAYMENTS -I$D/include -I$D/src -I$D/../src -I$D"
 *   gcc -O2 $FL zinv_residue_poc.c $D/src/precomputed_ecmult.c $D/src/precomputed_ecmult_gen.c -o poc && ./poc
 *
 * For each public call: fill 192 KB of stack below main with 0xA5, make the call, copy the region, and search it
 * for 16 bytes (limbs 2-3) of Z, 1/Z, 1/Z^2 and 1/Z^3 of the generator multiple the call computes. The expected
 * values are computed beforehand with the library's own functions; the context is not randomized, so they are
 * deterministic. A control that copies the key to a local without clearing shows the search detects leftovers. */
#include "secp521r1.c"
#include <stdio.h>

#define DEPTH (192 * 1024)
static unsigned char g_copy[DEPTH];
static void opaque(void *p) { __asm__ __volatile__("" : : "r"(p) : "memory"); }
__attribute__((noinline)) static void poison(void) { volatile unsigned char buf[DEPTH]; size_t i; for (i = 0; i < DEPTH; i++) buf[i] = 0xA5; opaque((void *)buf); }
__attribute__((noinline)) static void capture(void) { unsigned char buf[DEPTH]; opaque(buf); memcpy(g_copy, buf, DEPTH); opaque(g_copy); }
__attribute__((noinline)) static int leaky(const unsigned char *s) { volatile unsigned char tmp[66]; int i, a = 0; for (i = 0; i < 66; i++) tmp[i] = s[i]; opaque((void *)tmp); for (i = 0; i < 66; i++) a ^= tmp[i]; return a | 1; }
static int has(const void *pat, size_t len) { size_t off; const unsigned char *p = (const unsigned char *)pat; for (off = 0; off + len <= DEPTH; off++) if (g_copy[off] == p[0] && memcmp(g_copy + off, p, len) == 0) return 1; return 0; }

typedef struct { p521_fe z, zi, z2, z3; } zset;
static void zvals(const secp521r1_context *ctx, zset *o, const p521_scalar *s) { p521_gej J; p521_ecmult_gen(&ctx->ecmult_gen_ctx, &J, s); o->z = J.z; p521_fe_inv(&o->zi, &o->z); p521_fe_sqr(&o->z2, &o->zi); p521_fe_mul(&o->z3, &o->zi, &o->z2); }
static void report(const char *label, int ret, const zset *e) {
    printf("%-34s ret=%d  Z:%d  1/Z:%d  1/Z^2:%d  1/Z^3:%d\n", label, ret, has(&e->z.n[2], 16), has(&e->zi.n[2], 16), has(&e->z2.n[2], 16), has(&e->z3.n[2], 16)); }

int main(void) {
    secp521r1_context *ctx = secp521r1_context_create(SECP521R1_CONTEXT_NONE);
    static unsigned char sk66[66], seed[32], tweak[66], msg[32], aux[32], sig[132];
    static secp521r1_pubkey pub; static secp521r1_keypair kp, kp2; static secp521r1_hd_xpriv xm, xc; static secp521r1_hd_xpub xp;
    static p521_scalar sk, tw, sum, hd, k; static zset e_sk, e_sum, e_hd, e_k; int i, r;
    for (i = 0; i < 66; i++) { sk66[i] = (unsigned char)(0x11 + 3 * i); tweak[i] = (unsigned char)(0x77 ^ (5 * i)); } sk66[0] = 0; tweak[0] = 0;
    for (i = 0; i < 32; i++) { seed[i] = (unsigned char)(0x51 + 7 * i); msg[i] = (unsigned char)(0x30 + i); aux[i] = (unsigned char)(0xC0 + i); }
    if (!secp521r1_keypair_create(ctx, &kp, sk66) || !secp521r1_hd_master(ctx, &xm, seed, 32) || !secp521r1_keypair_pub(ctx, &pub, &kp)) return 2;
    p521_scalar_set_b66(&sk, sk66, NULL); p521_scalar_set_b66(&tw, tweak, NULL); p521_scalar_add(&sum, &sk, &tw); p521_scalar_set_b66(&hd, xm.data + 80, NULL);
    { unsigned char masked[66], pk_enc[66], nb[66]; p521_ge P; p521_shake256 st; secp521r1_pubkey_load(ctx, &P, &pub); p521_eckey_pubkey_serialize_packed(&P, pk_enc); p521_schnorr_mask_secret(masked, &sk, aux);
      p521_shake256_v4_init(&st, "schnorr/nonce", 13, 66); p521_shake256_v4_write_frame(&st, masked, 66); p521_shake256_v4_write_frame(&st, pk_enc, 66); p521_shake256_v4_write_frame(&st, msg, 32); p521_shake256_v4_finish(&st, nb, 66); p521_scalar_set_b66_wide(&k, nb); }
    zvals(ctx, &e_sk, &sk); zvals(ctx, &e_sum, &sum); zvals(ctx, &e_hd, &hd); zvals(ctx, &e_k, &k);

    poison(); r = leaky(sk66); capture(); printf("%-34s key bytes found: %d (must be 1)\n", "control (uncleared local copy)", has(sk66 + 20, 24));
    poison(); r = secp521r1_ec_pubkey_create(ctx, &pub, sk66); capture(); report("ec_pubkey_create (sk*G)", r, &e_sk);
    poison(); r = secp521r1_keypair_create(ctx, &kp, sk66); capture(); report("keypair_create (sk*G)", r, &e_sk);
    poison(); r = secp521r1_hd_xpub_from_xpriv(ctx, &xp, &xm); capture(); report("hd_xpub_from_xpriv (d*G)", r, &e_hd);
    kp2 = kp; poison(); r = secp521r1_keypair_tweak_add(ctx, &kp2, tweak); capture(); report("keypair_tweak_add ((sk+t)*G)", r, &e_sum);
    poison(); r = secp521r1_hd_derive_priv(ctx, &xc, &xm, 7U); capture(); report("hd_derive_priv (d*G)", r, &e_hd);
    poison(); r = secp521r1_schnorrsig_sign(ctx, sig, msg, 32, &kp, aux); capture(); report("schnorrsig_sign (nonce k*G)", r, &e_k);
    return 0;
}
