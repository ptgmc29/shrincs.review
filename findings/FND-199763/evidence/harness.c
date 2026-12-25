/* Harness: run the pin's constant-time p521_scalar_inverse (modinv32 SafeGCD) and p521_fe_inv on a 66-byte input. Built for i386 (-march=i486); run under Unicorn by trace_mul386.py. */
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
/* p521_scalar_mul(r, a, b): a = secret 66-byte input (key or nonce), b = fixed public scalar (B below). */
static const unsigned char B66[66] = {0x01,0x23,0x45,0x67,0x89,0xab,0xcd,0xef,0x10,0x32,0x54,0x76,0x98,0xba,0xdc,0xfe,0x0f,0x1e,0x2d,0x3c,0x4b,0x5a,0x69,0x78,0x87,0x96,0xa5,0xb4,0xc3,0xd2,0xe1,0xf0,0x11,0x22,0x33,0x44,0x55,0x66,0x77,0x88,0x99,0xaa,0xbb,0xcc,0xdd,0xee,0xff,0x00,0x13,0x57,0x9b,0xdf,0x24,0x68,0xac,0xe0,0x02,0x46,0x8a,0xce,0x13,0x57,0x9b,0xdf,0x24,0x68};
void harness_scalar_mul(const unsigned char *in, unsigned char *out) {
    p521_scalar a, b, r; int of = 0;
    p521_scalar_set_b66(&a, in, &of);
    p521_scalar_set_b66(&b, B66, &of);
    p521_scalar_mul(&r, &a, &b);
    p521_scalar_get_b66(out, &r);
}
