/* ctpath.c - executed-path comparison for functions of rbitcoin-org/libsecp521r1
 * (5576d1da62415864b2046e0e208ad63f89d95258) that are used on secret data.
 *
 * usage: ctpath <function-number> <seed>   |   ctpath list
 * The secret inputs are derived from <seed>; everything else is fixed. The selected function runs
 * between trace_begin() and trace_end(). Run under  qemu-<arch> -d exec,nochain -D log  and compare the
 * sequence of executed block addresses between the two markers for different seeds: if the sequence
 * differs, the path taken through the code depends on the secret input. */
#include "secp521r1.c"
#include <stdio.h>
#include <stdlib.h>

__attribute__((noinline)) void trace_begin(void) { __asm__ volatile (""); }
__attribute__((noinline)) void trace_end(void) { __asm__ volatile (""); }

static uint64_t rs;
static uint64_t rnd(void) { uint64_t z = (rs += 0x9e3779b97f4a7c15ULL);
    z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL; z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL; return z ^ (z >> 31); }
static void fill66(unsigned char *b, int kind) { int i;
    for (i = 0; i < 66; i++) b[i] = (unsigned char)rnd();
    b[0] &= 1;
    if (kind == 1) memset(b, 0, 66);                       /* zero */
    if (kind == 2) { memset(b, 0, 66); b[65] = 1; }        /* one */
    if (kind == 3) { memset(b, 0xff, 66); b[0] = 1; b[65] = 0xfe; }  /* p - 1 (as a field element) / >= n as scalar bytes */
    if (kind == 4) { memset(b, 0xff, 66); b[0] = 1; }      /* 2^521 - 1 */
    if (kind == 5) { memset(b, 0, 66); b[0] = 1; }         /* 2^520 */
}
static const char *names[] = {
 /* 0*/ "fe_normalize", "fe_normalize_weak", "fe_normalizes_to_zero", "fe_add", "fe_negate", "fe_mul_int",
 /* 6*/ "fe_mul", "fe_sqr", "fe_half", "fe_inv", "fe_cmov", "fe_storage_cmov", "fe_to_storage", "fe_from_storage",
 /*14*/ "fe_get_b66", "fe_set_bytes_mod", "fe_set_bytes_limit", "fe_is_zero", "fe_is_odd", "fe_equal", "fe_sqrt",
 /*21*/ "scalar_set_b66", "scalar_set_b66_wide", "scalar_set_b66_seckey", "scalar_get_b66", "scalar_add", "scalar_cadd_bit",
 /*27*/ "scalar_mul", "scalar_half", "scalar_negate", "scalar_cond_negate", "scalar_inverse", "scalar_is_zero", "scalar_is_one",
 /*34*/ "scalar_is_even", "scalar_is_high", "scalar_eq", "scalar_cmov", "scalar_get_bits_limb32",
 /*39*/ "gej_add_ge", "gej_double", "ge_set_gej", "ge_set_all_gej", "gej_cmov", "ge_storage_cmov", "gej_rescale",
 /*46*/ "ecmult_gen", "ecmult_const", "scalar_cond_negate_ret_used",
 /*49*/ "fe_normalize_at_p", "fe_normalize_weak_at_p", "fe_normalizes_to_zero_both", "fe_equal_both", "scalar_eq_both",
 /*54*/ "gej_add_ge_same", "gej_add_ge_neg", "gej_add_ge_a_inf", "gej_add_ge_a_inf_same", "gej_double_inf", "ge_set_gej_inf",
 /*60*/ "fe_normalize_var_free_2p", "scalar_negate_zero", "fe_is_zero_after_norm", "ge_neg", "gej_neg", "fe_get_bytes_only",
 /*66*/ "scalar_set_b66_wide_full", "scalar_sqr_or_mul", "scalar_add_to_zero",
 /*69*/ "scalar_mul_public_x_secret", "api_seckey_tweak_mul", "api_pubkey_create" };
#define NFN ((int)(sizeof(names) / sizeof(names[0])))
static volatile int sink;

int main(int argc, char **argv) {
    int fn, kind, flag, i, needpts; uint64_t seed;
    unsigned char ba[66], bb[66], out[132];
    p521_fe fa, fb, fr; p521_fe_storage fs, fs2; p521_scalar sa, sb, sr;
    p521_ge ga, gb, gr[3]; p521_gej ja, jb, jr, jarr[3];
    static p521_ecmult_gen_context genctx;
    if (argc == 2 && !strcmp(argv[1], "list")) { for (i = 0; i < NFN; i++) printf("%d %s\n", i, names[i]); return 0; }
    if (argc < 3) return 2;
    fn = atoi(argv[1]); seed = strtoull(argv[2], NULL, 0);
    rs = seed * 0x100000001b3ULL + 77; kind = (int)(seed >> 32);     /* high half of the seed picks a special value */
    fill66(ba, kind); fill66(bb, 0); flag = (int)(seed & 1);
    p521_fe_set_bytes_mod(&fa, ba); p521_fe_set_bytes_mod(&fb, bb); p521_fe_normalize(&fa); p521_fe_normalize(&fb);
    p521_fe_to_storage(&fs, &fb); p521_fe_to_storage(&fs2, &fa);
    p521_scalar_set_b66(&sa, ba, NULL); p521_scalar_set_b66(&sb, bb, NULL);
    needpts = (fn >= 39 && fn <= 47) || (fn >= 54 && fn <= 59) || fn == 63 || fn == 64;
    if (needpts) {
    /* two secret points: multiples of G by secret scalars (computed outside the traced region) */
    p521_ecmult_gen_context_build(&genctx);
    { p521_scalar t = sa; if (p521_scalar_is_zero(&t)) p521_scalar_set_int(&t, 7); p521_ecmult_gen(&genctx, &ja, &t); p521_ge_set_gej(&ga, &ja);
      t = sb; if (p521_scalar_is_zero(&t)) p521_scalar_set_int(&t, 9); p521_ecmult_gen(&genctx, &jb, &t); p521_ge_set_gej(&gb, &jb);
      p521_gej_set_ge(&ja, &ga); p521_gej_rescale(&ja, &fb); p521_gej_set_ge(&jb, &gb); jarr[0] = ja; jarr[1] = jb; p521_gej_double(&jarr[2], &ja); }
    }
    else { memset(&ga, 0, sizeof(ga)); memset(&gb, 0, sizeof(gb)); memset(&ja, 0, sizeof(ja)); memset(&jb, 0, sizeof(jb)); memset(jarr, 0, sizeof(jarr)); }
    fr = fa; sr = sa; jr = ja;
    { p521_fe fsel = flag ? fa : fb; p521_scalar ssel = flag ? sa : sb; p521_ge gsame = flag ? ga : gb, gneg = gb, ginf = gb; p521_gej jinf = ja;
      p521_fe f2p; p521_scalar szero = sa, sneg = sb, epub; unsigned char bw[66], tweak[66]; secp521r1_context *apictx = NULL; secp521r1_pubkey apipk;
      if (flag) { p521_scalar_set_int(&szero, 0); p521_scalar_negate(&sneg, &sa); }
      for (i = 0; i < 66; i++) bw[i] = (unsigned char)rnd();
      for (i = 0; i < 66; i++) tweak[i] = (unsigned char)(0x3d + 7 * i); tweak[0] = 0;
      p521_scalar_set_b66(&epub, tweak, NULL);
      if (fn == 71) apictx = secp521r1_context_create(SECP521R1_CONTEXT_NONE);
      if (flag) { p521_ge_neg(&gneg, &ga); p521_ge_set_infinity(&ginf); p521_gej_set_infinity(&jinf); }
      /* f2p: an unreduced representation of 2p (flag) or of a random value with the same magnitude */
      f2p = fa; if (flag) { p521_fe_set_int(&f2p, 0); p521_fe_negate(&f2p, &f2p, 1); } else { p521_fe_add(&f2p, &fb); }
    trace_begin();
    switch (fn) {
    case 49: p521_fe_add_int(&fr, 1); p521_fe_normalize(&fr); break;
    case 50: p521_fe_add_int(&fr, 1); p521_fe_normalize_weak(&fr); break;
    case 51: p521_fe_negate(&fr, &fa, 1); p521_fe_add(&fr, &fsel); sink = p521_fe_normalizes_to_zero(&fr); break;
    case 52: sink = p521_fe_equal(&fa, &fsel); break;
    case 53: sink = p521_scalar_eq(&sa, &ssel); break;
    case 54: p521_gej_add_ge(&jr, &ja, &gsame); break;
    case 55: p521_gej_add_ge(&jr, &ja, &gneg); break;
    case 56: p521_gej_add_ge(&jr, &jinf, &gb); break;
    case 57: p521_gej_add_ge(&jr, &jinf, &gsame); break;
    case 58: p521_gej_double(&jr, &jinf); break;
    case 59: p521_ge_set_gej(&gr[0], &jinf); break;
    case 60: p521_fe_normalize(&f2p); sink = (int)f2p.n[0]; break;
    case 61: p521_scalar_negate(&sr, &szero); break;
    case 66: p521_scalar_set_b66_wide(&sr, bw); break;
    case 67: p521_scalar_mul(&sr, &sa, &ssel); break;
    case 68: sink = p521_scalar_add(&sr, &sa, &sneg); break;
    case 69: p521_scalar_mul(&sr, &epub, &sa); break;                          /* s = e * d: e fixed and public, d secret */
    case 70: sink = secp521r1_ec_seckey_tweak_mul(secp521r1_context_static, ba, tweak); break;   /* secret key in ba, fixed public tweak */
    case 71: sink = secp521r1_ec_pubkey_create(apictx, &apipk, ba); break;     /* secret key in ba */
    case 62: p521_fe_normalize(&f2p); sink = p521_fe_is_zero(&f2p); break;
    case 63: p521_ge_neg(&gr[0], &ga); break;
    case 64: p521_gej_neg(&jr, &ja); break;
    case 65: p521_fe_get_bytes(out, &fb); break;
    default: goto orig;
    }
    goto done;
    orig:
    switch (fn) {
    case 0: p521_fe_add(&fr, &fb); p521_fe_normalize(&fr); break;
    case 1: p521_fe_add(&fr, &fb); p521_fe_normalize_weak(&fr); break;
    case 2: p521_fe_negate(&fr, &fa, 1); p521_fe_add(&fr, &fb); sink = p521_fe_normalizes_to_zero(&fr); break;
    case 3: p521_fe_add(&fr, &fb); break;
    case 4: p521_fe_negate(&fr, &fa, 1); break;
    case 5: p521_fe_mul_int(&fr, 3); break;
    case 6: p521_fe_mul(&fr, &fa, &fb); break;
    case 7: p521_fe_sqr(&fr, &fa); break;
    case 8: p521_fe_half(&fr); break;
    case 9: p521_fe_inv(&fr, &fa); break;
    case 10: p521_fe_cmov(&fr, &fb, flag); break;
    case 11: p521_fe_storage_cmov(&fs, &fs2, flag); break;
    case 12: p521_fe_to_storage(&fs, &fa); break;
    case 13: p521_fe_from_storage(&fr, &fs2); break;
    case 14: p521_fe_normalize(&fr); p521_fe_get_bytes(out, &fr); break;
    case 15: p521_fe_set_bytes_mod(&fr, ba); break;
    case 16: sink = p521_fe_set_bytes_limit(&fr, ba); break;
    case 17: sink = p521_fe_is_zero(&fa); break;
    case 18: sink = p521_fe_is_odd(&fa); break;
    case 19: sink = p521_fe_equal(&fa, &fb); break;
    case 20: sink = p521_fe_sqrt(&fr, &fa); break;
    case 21: { int ov; p521_scalar_set_b66(&sr, ba, &ov); sink = ov; } break;
    case 22: p521_scalar_set_b66_wide(&sr, ba); break;
    case 23: sink = p521_scalar_set_b66_seckey(&sr, ba); break;
    case 24: p521_scalar_get_b66(out, &sa); break;
    case 25: sink = p521_scalar_add(&sr, &sa, &sb); break;
    case 26: p521_scalar_cadd_bit(&sr, 517, flag); break;
    case 27: p521_scalar_mul(&sr, &sa, &sb); break;
    case 28: p521_scalar_half(&sr, &sa); break;
    case 29: p521_scalar_negate(&sr, &sa); break;
    case 30: p521_scalar_cond_negate(&sr, flag); break;
    case 31: p521_scalar_inverse(&sr, &sa); break;
    case 32: sink = p521_scalar_is_zero(&sa); break;
    case 33: sink = p521_scalar_is_one(&sa); break;
    case 34: sink = p521_scalar_is_even(&sa); break;
    case 35: sink = p521_scalar_is_high(&sa); break;
    case 36: sink = p521_scalar_eq(&sa, &sb); break;
    case 37: p521_scalar_cmov(&sr, &sb, flag); break;
    case 38: sink = (int)p521_scalar_get_bits_limb32(&sa, 250, 5); break;
    case 39: p521_gej_add_ge(&jr, &ja, &gb); break;
    case 40: p521_gej_double(&jr, &ja); break;
    case 41: p521_ge_set_gej(&gr[0], &jr); break;
    case 42: p521_ge_set_all_gej(gr, jarr, 3); break;
    case 43: p521_fe_cmov(&jr.x, &jb.x, flag); p521_fe_cmov(&jr.y, &jb.y, flag); p521_fe_cmov(&jr.z, &jb.z, flag); break;
    case 44: { p521_ge_storage s1, s2; p521_ge_to_storage(&s1, &ga); p521_ge_to_storage(&s2, &gb); p521_ge_storage_cmov(&s1, &s2, flag); sink = (int)s1.x.n[0]; } break;
    case 45: p521_gej_rescale(&jr, &fb); break;
    case 46: p521_ecmult_gen(&genctx, &jr, &sa); break;
    case 47: p521_ecmult_const(&jr, &gb, &sa); break;
    case 48: sink = p521_scalar_cond_negate(&sr, flag); break;
    default: return 3;
    }
    done:
    trace_end(); }
    (void)out; (void)fr; (void)sr; (void)jr; (void)gr; (void)fs;
    return 0;
}
