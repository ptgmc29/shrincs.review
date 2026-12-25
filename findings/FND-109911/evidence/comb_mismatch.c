/* comb_mismatch.c - reproduction for the unguarded generator table of
 * rbitcoin-org/libsecp521r1 at 5576d1da62415864b2046e0e208ad63f89d95258.
 *
 * Written for this finding. It includes the library as one translation unit, is linked with
 * the library's checked-in table files, and reports whether multiplication by the generator
 * is still correct. Build it with and without a comb override:
 *
 *   P=<checkout>/p521
 *   W="-std=c89 -pedantic -Wall -Wextra -Wno-long-long -Wno-unused-function"   (the Makefile's flags)
 *   D="-DECMULT_WINDOW_SIZE=13 -DENABLE_MODULE_EXTRAKEYS -DENABLE_MODULE_SCHNORRSIG"
 *   I="-I$P/include -I$P/src -I$P/../src"
 *   gcc -O2 $W $D $I [-DCOMB_BLOCKS=12 | -DCOMB_TEETH=7 | ...] -c $P/src/precomputed_ecmult_gen.c -o gen.o
 *   gcc -O2 $W $D $I [same override] -c $P/src/precomputed_ecmult.c -o pre.o
 *   gcc -O2 -std=c99 -w $D $I [same override] comb_mismatch.c gen.o pre.o -o comb_mismatch
 */
#include "secp521r1.c"
#include <stdio.h>

static int illegal_calls = 0;
static void count_illegal(const char *m, void *d) { (void)m; (void)d; illegal_calls++; }

int main(void) {
    secp521r1_context *ctx;
    unsigned char sk[66], msg[32], sig[132], got[66], want[66], got66y[66], want66y[66];
    secp521r1_pubkey pk; secp521r1_keypair kp;
    p521_ge g, loaded;
    int i, r_create, r_kp, r_sign, match = 0;

    setvbuf(stdout, NULL, _IONBF, 0);

    printf("COMB_BLOCKS %d, COMB_TEETH %d, COMB_SPACING %d, COMB_POINTS %d (table declared with %d x %d entries)\n",
           (int)COMB_BLOCKS, (int)COMB_TEETH, (int)COMB_SPACING, (int)COMB_POINTS, (int)COMB_BLOCKS, (int)COMB_POINTS);
    secp521r1_selftest();
    ctx = secp521r1_context_create(SECP521R1_CONTEXT_NONE);
    printf("secp521r1_selftest returned; secp521r1_context_create -> %s\n", ctx != NULL ? "context" : "NULL");

    /* secret key 1: the public key must be the generator */
    memset(sk, 0, 66); sk[65] = 1;
    r_create = secp521r1_ec_pubkey_create(ctx, &pk, sk);
    /* read the 132 stored bytes directly, so that an off-curve result is reported instead of
     * ending the program in the library's illegal-argument handler */
    (void)p521_fe_set_bytes_limit(&loaded.x, pk.data); (void)p521_fe_set_bytes_limit(&loaded.y, pk.data + 66); loaded.infinity = 0;
    p521_fe_get_bytes(got, &loaded.x); p521_fe_get_bytes(got66y, &loaded.y);
    g = p521_ge_const_g; p521_fe_normalize_var(&g.x); p521_fe_normalize_var(&g.y);
    p521_fe_get_bytes(want, &g.x); p521_fe_get_bytes(want66y, &g.y);
    printf("secp521r1_ec_pubkey_create(secret key 1) -> %d; result is on the curve: %d; result equals the generator: %d\n",
           r_create, p521_ge_is_valid_var(&loaded), memcmp(got, want, 66) == 0 && memcmp(got66y, want66y, 66) == 0);

    /* 50 scalars: comb multiplication against the table-free reference inside the library */
    for (i = 0; i < 50; i++) {
        p521_scalar k; p521_gej a, b; p521_ge ga, gb;
        p521_scalar_set_int(&k, 0x9e3779b9u * (unsigned)(i + 1)); p521_scalar_mul(&k, &k, &k); p521_scalar_mul(&k, &k, &k);
        p521_ecmult_gen(&ctx->ecmult_gen_ctx, &a, &k); p521_ecmult(&b, NULL, NULL, &k);
        p521_ge_set_gej_var(&ga, &a); p521_ge_set_gej_var(&gb, &b);
        match += (!ga.infinity && !gb.infinity && p521_ge_eq_var(&ga, &gb));
    }
    printf("p521_ecmult_gen equals p521_ecmult for %d of 50 scalars\n", match);

    for (i = 1; i < 66; i++) sk[i] = (unsigned char)(3 * i + 1);
    sk[0] = 0; memset(msg, 7, 32);
    secp521r1_context_set_illegal_callback(ctx, count_illegal, NULL);
    r_kp = secp521r1_keypair_create(ctx, &kp, sk);
    r_sign = r_kp ? secp521r1_schnorrsig_sign(ctx, sig, msg, 32, &kp, NULL) : -1;
    printf("secp521r1_keypair_create -> %d; secp521r1_schnorrsig_sign with that keypair -> %d (illegal-argument callback called %d times)\n",
           r_kp, r_sign, illegal_calls);
    secp521r1_context_destroy(ctx);
    return 0;
}
