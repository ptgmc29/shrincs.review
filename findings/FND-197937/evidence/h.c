/* Ibex harness (lane 10): includes pinned libsecp521r1 (5576d1da) source. g_mode 0: fe_mul(x,y); 1: fe_sqr(x); 2: ecmult_gen(k*G) */
#include "secp521r1.c"
volatile unsigned int g_mode;
unsigned char g_in[66], g_in2[66], g_out[132];
static void run(void) {
    if (g_mode <= 1) {
        p521_fe x, y, r;
        p521_fe_set_bytes_mod(&x, g_in); p521_fe_set_bytes_mod(&y, g_in2);
        if (g_mode == 0) p521_fe_mul(&r, &x, &y); else p521_fe_sqr(&r, &x);
        p521_fe_normalize(&r); p521_fe_get_bytes(g_out, &r);
    } else {
        p521_ecmult_gen_context ctx; p521_gej rj; p521_ge r; p521_scalar k; int of;
        p521_ecmult_gen_context_build(&ctx);
        p521_scalar_set_b66(&k, g_in, &of);
        p521_ecmult_gen(&ctx, &rj, &k);
        p521_ge_set_gej(&r, &rj); p521_fe_normalize(&r.x); p521_fe_normalize(&r.y);
        p521_fe_get_bytes(g_out, &r.x); p521_fe_get_bytes(g_out + 66, &r.y);
    }
}
void hstart(void) { run(); __asm__ volatile("ecall"); for(;;); }
