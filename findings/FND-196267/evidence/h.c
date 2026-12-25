/* Ibex harness: includes pinned libsecp521r1 (5576d1da) source; modes chosen via g_mode. */
#include "secp521r1.c"
volatile unsigned int g_mode;
unsigned char g_in[66], g_in2[66], g_out[66];
static void run(void) {
    p521_scalar a, b, r;
    int of;
    p521_scalar_set_b66(&a, g_in, &of);
    p521_scalar_set_b66(&b, g_in2, &of);
    if (g_mode == 0) p521_scalar_inverse(&r, &a);
    else if (g_mode == 1) p521_scalar_mul(&r, &b, &a);  /* public e (b) times secret d (a) */
    else { p521_fe x, y; p521_fe_set_bytes_mod(&x, g_in); p521_fe_inv(&y, &x); p521_fe_normalize(&y); p521_fe_get_bytes(g_out, &y); return; }
    p521_scalar_get_b66(g_out, &r);
}
void hstart(void) {
    run();
    __asm__ volatile("ecall");
    for(;;);
}
