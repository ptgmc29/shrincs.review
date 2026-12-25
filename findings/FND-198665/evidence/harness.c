/* Harness: run the pin's constant-time p521_scalar_inverse (modinv32 SafeGCD) and p521_fe_inv on a 66-byte input.
   Built for Intel XScale (ARMv5TE) ARM state; run under Unicorn by trace_mull.py, which models XScale multiply latency. */
#include "secp521r1.c"
void harness_scalar_inv(const unsigned char *in, unsigned char *out) {
    p521_scalar a, r; int of = 0;
    p521_scalar_set_b66(&a, in, &of);
    p521_scalar_inverse(&r, &a);
    p521_scalar_get_b66(out, &r);
}
void harness_fe_inv(const unsigned char *in, unsigned char *out) {
    p521_fe a, r;
    p521_fe_set_bytes_mod(&a, in);
    p521_fe_inv(&r, &a);
    p521_fe_normalize(&r);
    p521_fe_get_bytes(out, &r);
}
