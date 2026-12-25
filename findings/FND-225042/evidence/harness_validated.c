/* Runs in-scope functions of the pinned library (one translation unit) on fixed secrets and prints
 * results plus, in the instrumented build, the modelled helper work per product site. */
#include <stdio.h>
#include "model.h"
#include "secp521r1.c"
static const char *SITE[NSITE] = {"field21x25", "mul64", "modinv32_secret", "modinv32_moduluslimb", "modinv32_inv30"};
static void reset(void) { memset(g_cnt, 0, sizeof(g_cnt)); memset(g_muldi3, 0, sizeof(g_muldi3)); memset(g_mulsi3, 0, sizeof(g_mulsi3)); memset(g_carry, 0, sizeof(g_carry)); memset(g_w,0,sizeof(g_w)); memset(g_l,0,sizeof(g_l)); }
static void hex(const char *tag, const unsigned char *b, int n) { int i; printf("RESULT %s", tag); for (i = 0; i < n; i++) printf("%s%02x", (i % 22) == 0 ? " " : "", b[i]); printf("\n"); }
static void report(const char *exp, const char *key) {
    int s;
    for (s = 0; s < NSITE; s++) if (g_muldi3[s] || g_mulsi3[s])
        printf("COUNT %s key=%s site=%s muldi3_calls=%llu mulsi3_calls=%llu carry_taken=%llu | microblaze_insns order0=%llu order1=%llu | lm32_iters order0=%llu order1=%llu | nios2_iters order0=%llu order1=%llu\n",
               exp, key, SITE[s], g_muldi3[s], g_mulsi3[s], g_carry[s], g_cnt[0][0][s], g_cnt[0][1][s], g_cnt[1][0][s], g_cnt[1][1][s], g_cnt[2][0][s], g_cnt[2][1][s]);
    for (s = 0; s < NSITE; s++) if (g_muldi3[s]) printf("WORLD %s key=%s site=%s mb I0/u=first %llu I0/u=second %llu I1/u=first %llu I1/u=second %llu | lm32same %llu %llu %llu %llu\n", exp, key, SITE[s], g_w[0][s], g_w[1][s], g_w[2][s], g_w[3][s], g_l[0][s], g_l[1][s], g_l[2][s], g_l[3][s]);
}
static void fill(unsigned char *b, int mul, int add) { int i; for (i = 0; i < 66; i++) b[i] = (unsigned char)(i * mul + add); b[0] = 0; }
int main(void) {
    static const char *KN[4] = {"K1", "K2", "K3", "K4"};
    unsigned char K[4][66], E[66], out[66], msg[32], aux[32], sig[132];
    secp521r1_context *ctx = secp521r1_context_create(SECP521R1_CONTEXT_NONE);
    int i, ov;
    fill(K[0], 37, 11); fill(K[1], 91, 201);
    memset(K[2], 0, 66); K[2][65] = 3;
    memset(K[3], 0, 66); K[3][0] = 1; K[3][65] = 1;
    fill(E, 53, 7); memset(msg, 0x42, 32); memset(aux, 0x24, 32);
    for (i = 0; i < 4; i++) hex(KN[i], K[i], 66);
    hex("E", E, 66);
    for (i = 0; i < 4; i++) {            /* E1: p521_scalar_mul(&s, &e, &sk), e public, sk secret (schnorrsig/main_impl.h L66) */
        p521_scalar sk, e, s;
        p521_scalar_set_b66(&sk, K[i], &ov); p521_scalar_set_b66(&e, E, &ov);
        reset(); p521_scalar_mul(&s, &e, &sk); report("E1_scalar_mul", KN[i]);
        p521_scalar_get_b66(out, &s); hex("E1", out, 66);
    }
    for (i = 0; i < 4; i++) {            /* E2: p521_fe_inv on the Z of k*G (group_impl.h L116), k secret */
        p521_scalar k; p521_gej Rj; p521_fe zi; p521_ge R;
        p521_scalar_set_b66(&k, K[i], &ov);
        p521_ecmult_gen(&ctx->ecmult_gen_ctx, &Rj, &k);
        reset(); p521_fe_inv(&zi, &Rj.z); report("E2_fe_inv_Z", KN[i]);
        p521_ge_set_gej(&R, &Rj); p521_fe_normalize(&R.x); p521_fe_get_bytes(out, &R.x); hex("E2_x", out, 66);
    }
    for (i = 0; i < 4; i++) {            /* E3: secp521r1_keypair_create ; E4: secp521r1_schnorrsig_sign */
        secp521r1_keypair kp; int ok;
        reset(); ok = secp521r1_keypair_create(ctx, &kp, K[i]); report("E3_keypair_create", KN[i]);
        reset(); ok &= secp521r1_schnorrsig_sign(ctx, sig, msg, 32, &kp, aux); report("E4_schnorrsig_sign", KN[i]);
        printf("ok=%d\n", ok); hex("E4_sig", sig, 132);
    }
    secp521r1_context_destroy(ctx);
    return 0;
}
