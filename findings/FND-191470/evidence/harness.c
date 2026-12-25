/* Harness: pinned libsecp521r1 single TU, entry points for emulator. */
#include "secp521r1.c"
unsigned char g_in1[66], g_in2[66], g_out[66];
void run_fe_inv(void) { p521_fe a, r; p521_fe_set_bytes_mod(&a, g_in1); p521_fe_inv(&r, &a); p521_fe_normalize(&r); p521_fe_get_bytes(g_out, &r); }
void run_fe_mul(void) { p521_fe a, b, r; p521_fe_set_bytes_mod(&a, g_in1); p521_fe_set_bytes_mod(&b, g_in2); p521_fe_mul(&r, &a, &b); p521_fe_normalize(&r); p521_fe_get_bytes(g_out, &r); }
void run_scalar_mul(void) { p521_scalar a, b, r; int o; p521_scalar_set_b66(&a, g_in1, &o); p521_scalar_set_b66(&b, g_in2, &o); p521_scalar_mul(&r, &a, &b); p521_scalar_get_b66(g_out, &r); }
void run_scalar_inv(void) { p521_scalar a, r; int o; p521_scalar_set_b66(&a, g_in1, &o); p521_scalar_inverse(&r, &a); p521_scalar_get_b66(g_out, &r); }
static p521_ecmult_gen_context g_gctx;
void run_ecmult_gen(void) { p521_scalar k; p521_gej r; p521_ge a; int o; p521_scalar_set_b66(&k, g_in1, &o); p521_ecmult_gen_context_build(&g_gctx); p521_ecmult_gen(&g_gctx, &r, &k); p521_fe_normalize(&r.x); p521_fe_get_bytes(g_out, &r.x); (void)a; }
