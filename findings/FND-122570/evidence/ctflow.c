/* ctflow.c - own harness. Runs secret-processing routines of the pinned library on inputs derived from a
 * numeric seed (argv[1]) and a class selector (argv[2]). Nothing printed depends on the inputs. The program
 * is run under an instruction-set emulator that logs every executed basic block; two runs whose secrets
 * differ must log the same sequence of block addresses if control flow does not depend on the secrets.
 * mark(n) opens a compared stage and mark_end() closes it; blocks outside a stage (set-up) are not compared.
 * Build: single translation unit, includes the library's secp521r1.c. */
#include "secp521r1.c"
#include <stdio.h>
#include <stdlib.h>

static volatile int mark_sink;
#if defined(__GNUC__)
__attribute__((noinline))
#endif
void mark(int n) { mark_sink = n; }
#if defined(__GNUC__)
__attribute__((noinline))
#endif
void mark_end(void) { mark_sink = -1; }


#if defined(__GNUC__)
#define NOINL __attribute__((noinline))
#else
#define NOINL
#endif
/* Each flag stage runs inside its own function so that the compared blocks do not depend on how the
 * compiler laid out the class-dependent set-up code in main. */
NOINL static void st_verify(const secp521r1_context *c, const unsigned char *a) { mark(10); mark_sink = secp521r1_ec_seckey_verify(c, a); mark_end(); }
NOINL static void st_negate(const secp521r1_context *c, unsigned char *a) { mark(11); mark_sink = secp521r1_ec_seckey_negate(c, a); mark_end(); }
NOINL static void st_tadd(const secp521r1_context *c, unsigned char *a, const unsigned char *t, int n) { mark(n); mark_sink = secp521r1_ec_seckey_tweak_add(c, a, t); mark_end(); }
NOINL static void st_tmul(const secp521r1_context *c, unsigned char *a, const unsigned char *t, int n) { mark(n); mark_sink = secp521r1_ec_seckey_tweak_mul(c, a, t); mark_end(); }
NOINL static void st_adapt(const secp521r1_context *c, unsigned char *o, const unsigned char *p, const unsigned char *t) { mark(15); mark_sink = secp521r1_adaptor_adapt(c, o, p, t); mark_end(); }
NOINL static void st_extract(const secp521r1_context *c, unsigned char *o, const unsigned char *s, const unsigned char *p, const secp521r1_pubkey *T, int n) { mark(n); mark_sink = secp521r1_adaptor_extract(c, o, s, p, T); mark_end(); }

static uint64_t lcg;
static void fill(unsigned char *b, size_t n) { size_t i; for (i = 0; i < n; i++) { lcg = lcg * 6364136223846793005ULL + 1442695040888963407ULL; b[i] = (unsigned char)(lcg >> 56); } }
static void fill_scalar(unsigned char *b) { fill(b, 66); b[0] = 0; b[65] |= 1; }

/* group order n, big-endian 66 bytes */
static const unsigned char ORDER_N[66] = {
 0x01,0xff,0xff,0xff,0xff,0xff,0xff,0xff,0xff,0xff,0xff,0xff,0xff,0xff,0xff,0xff,0xff,0xff,0xff,0xff,0xff,0xff,
 0xff,0xff,0xff,0xff,0xff,0xff,0xff,0xff,0xff,0xff,0xff,0xfa,0x51,0x86,0x87,0x83,0xbf,0x2f,0x96,0x6b,0x7f,0xcc,
 0x01,0x48,0xf7,0x09,0xa5,0xd0,0x3b,0xb5,0xc9,0xb8,0x89,0x9c,0x47,0xae,0xbb,0x6f,0xb7,0x1e,0x91,0x38,0x64,0x09 };

int main(int argc, char **argv) {
    unsigned long seed = argc > 1 ? strtoul(argv[1], NULL, 10) : 1;
    int cls = argc > 2 ? atoi(argv[2]) : 0;     /* 0 valid; 1 zero; 2 equal to n (classes for the flag stages) */
    static secp521r1_context *ctx;
    unsigned char sk66[66], k66[66], t66[66], aux[32], buf[66], buf2[66], seed32[32], sig[132], presig[132], out[132];
    unsigned char msg[32];
    p521_scalar sk, k, e, s, t, z;
    p521_gej Rj; p521_ge R, T, G2;
    p521_fe fx;
    secp521r1_pubkey Tpub;
    int ret, i, ov;

    ctx = secp521r1_context_create(SECP521R1_CONTEXT_NONE);
    for (i = 0; i < 32; i++) msg[i] = (unsigned char)(i + 1);
    /* fixed public values */
    { unsigned char f[66]; memset(f, 0, 66); f[65] = 5; CHECK(secp521r1_ec_pubkey_create(ctx, &Tpub, f)); CHECK(secp521r1_pubkey_load(ctx, &T, &Tpub)); }
    { unsigned char f[66]; memset(f, 0x11, 66); f[0] = 0; p521_scalar_set_b66(&e, f, &ov); }
    { unsigned char f[66]; memset(f, 0x22, 66); f[0] = 0; p521_scalar_set_b66(&z, f, &ov); }
    G2 = T;

    lcg = 0x9e3779b97f4a7c15ULL ^ (uint64_t)seed;
    fill_scalar(sk66); fill_scalar(k66); fill_scalar(t66); fill(aux, 32); fill(seed32, 32);

    /* ---- stage 1: scalar parsing and arithmetic on secrets */
    mark(1);
    ret = p521_scalar_set_b66_seckey(&sk, sk66);
    p521_scalar_set_b66(&k, k66, &ov);
    p521_scalar_mul(&s, &e, &sk);
    p521_scalar_add(&s, &s, &k);
    p521_scalar_negate(&t, &s);
    ret &= !p521_scalar_is_zero(&t);
    p521_scalar_cmov(&t, &p521_scalar_one, !ret);
    p521_scalar_get_b66(buf, &s);
    p521_scalar_set_b66_wide(&t, buf);
    /* ---- stage 2: nonce derivation as in signing (masked key, framed hash, wide reduction) */
    mark(2);
    { unsigned char masked[66], nonce[66], pk_enc[66]; p521_shake256 st;
      memset(pk_enc, 0x33, 66);
      p521_schnorr_mask_secret(masked, &sk, aux);
      p521_shake256_v4_init(&st, "schnorr/nonce", 13, 66);
      p521_shake256_v4_write_frame(&st, masked, 66);
      p521_shake256_v4_write_frame(&st, pk_enc, 66);
      p521_shake256_v4_write_frame(&st, msg, 32);
      p521_shake256_v4_finish(&st, nonce, 66);
      p521_scalar_set_b66_wide(&k, nonce);
      ret = !p521_scalar_is_zero(&k);
      mark_sink = ret; }
    /* ---- stage 3: fixed-base multiplication with the secret nonce, conversion to affine */
    mark(3);
    p521_ecmult_gen(&ctx->ecmult_gen_ctx, &Rj, &k);
    mark(4);
    p521_ge_set_gej(&R, &Rj);
    mark(5);
    p521_fe_normalize(&R.x); p521_fe_normalize(&R.y);
    p521_fe_get_bytes(buf, &R.x); p521_fe_get_bytes(buf2, &R.y);
    mark_sink = p521_fe_is_odd(&R.y);
    /* ---- stage 6: pre-signature point addition k*G + T (complete addition) */
    mark(6);
    p521_ecmult_gen(&ctx->ecmult_gen_ctx, &Rj, &k);
    p521_gej_add_ge(&Rj, &Rj, &T);
    mark_sink = p521_gej_is_infinity(&Rj);
    /* ---- stage 7: s = e*sk + k and serialisation */
    mark(7);
    p521_scalar_mul(&s, &e, &sk);
    p521_scalar_add(&s, &s, &k);
    p521_scalar_get_b66(buf, &s);
    /* ---- stage 8: variable-base constant-time multiplication with a secret scalar */
    mark(8);
    p521_ecmult_const(&Rj, &G2, &sk);
    mark(9);
    p521_ge_set_gej(&R, &Rj);
    p521_fe_normalize(&R.x);
    fx = R.x; mark_sink = (int)p521_fe_is_zero(&fx);
    /* ---- stage 10: public API calls whose result flag is the only data-dependent output.
     * cls selects the class of the secret input: valid, zero, or equal to the group order. */
    mark_end();
    if (cls == 1) { memset(sk66, 0, 66); memset(t66, 0, 66); }
    if (cls == 2) { memcpy(sk66, ORDER_N, 66); memcpy(t66, ORDER_N, 66); }
    st_verify(ctx, sk66);
    memcpy(buf, sk66, 66); st_negate(ctx, buf);
    memcpy(buf, k66, 66); st_tadd(ctx, buf, t66, 12);      /* valid key, tweak by class */
    memcpy(buf, k66, 66); st_tmul(ctx, buf, t66, 13);
    memcpy(buf, sk66, 66); st_tmul(ctx, buf, k66, 14);     /* key by class, valid tweak */
    memset(presig, 0x44, 132); presig[66] = 0;
    st_adapt(ctx, sig, presig, t66);                        /* adaptor secret by class */
    /* extract without a point: s - z is the secret; classes 1 and 2 make it zero */
    memset(sig, 0x44, 132); sig[66] = 0;
    if (cls == 0) { memcpy(sig + 66, k66, 66); }
    st_extract(ctx, out, sig, presig, NULL, 16);
    /* extract with a point: class 0 matches T (secret 5), other classes do not */
    { unsigned char five[66]; memset(five, 0, 66); five[65] = 5; memset(presig, 0x44, 132); presig[66] = 0;
      CHECK(secp521r1_adaptor_adapt(ctx, sig, presig, five));
      if (cls == 1) { sig[131] ^= 1; }           /* different secret: T does not match */
      if (cls == 2) { memcpy(sig + 66, presig + 66, 66); }  /* s == z: secret is zero */
      st_extract(ctx, out, sig, presig, &Tpub, 17); }
    /* ---- stage 18: context re-blinding with a secret seed */
    mark(18);
    p521_ecmult_gen_blind(&ctx->ecmult_gen_ctx, seed32);
    mark(19);
    p521_ecmult_gen(&ctx->ecmult_gen_ctx, &Rj, &k);
    /* ---- stage 20: positive control. The library's variable-time multiplication is given the secret
     * nonce; its block sequence must differ between seeds, which shows the comparison can see a difference. */
    mark(20);
    p521_ecmult(&Rj, NULL, NULL, &k);
    mark_end();
    printf("done\n");
    return 0;
}
