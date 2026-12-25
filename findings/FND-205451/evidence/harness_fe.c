/* Harness (lane 10): pinned 21x25 field multiply/square on a secret 66-byte input, and pubkey_create on a secret key.
   Built for i386 (-march=i486, 32-bit long -> SECP256K1_WIDEMUL_INT64 -> 21x25 field); run under Unicorn by trace_fe386.py. */
#include "secp521r1.c"
static const unsigned char B66[66] = {0x01,0x23,0x45,0x67,0x89,0xab,0xcd,0xef,0x10,0x32,0x54,0x76,0x98,0xba,0xdc,0xfe,0x0f,0x1e,0x2d,0x3c,0x4b,0x5a,0x69,0x78,0x87,0x96,0xa5,0xb4,0xc3,0xd2,0xe1,0xf0,0x11,0x22,0x33,0x44,0x55,0x66,0x77,0x88,0x99,0xaa,0xbb,0xcc,0xdd,0xee,0xff,0x00,0x13,0x57,0x9b,0xdf,0x24,0x68,0xac,0xe0,0x02,0x46,0x8a,0xce,0x13,0x57,0x9b,0xdf,0x24,0x68};
/* r = a*B mod p, a secret, B fixed public */
void harness_fe_mul(const unsigned char *in, unsigned char *out) {
    p521_fe a, b, r;
    p521_fe_set_bytes_mod(&a, in); p521_fe_set_bytes_mod(&b, B66);
    p521_fe_mul(&r, &a, &b);
    p521_fe_normalize(&r); p521_fe_get_bytes(out, &r);
}
/* r = a^2 mod p */
void harness_fe_sqr(const unsigned char *in, unsigned char *out) {
    p521_fe a, r;
    p521_fe_set_bytes_mod(&a, in);
    p521_fe_sqr(&r, &a);
    p521_fe_normalize(&r); p521_fe_get_bytes(out, &r);
}
#include "../include/secp521r1_preallocated.h"
/* public key of secret key `in` (preallocated SECP521R1_CONTEXT_NONE context, unrandomized): out[0] = return value, out[1..132] = x || y */
static double ctxbuf[4096];
void harness_pubkey(const unsigned char *in, unsigned char *out) {
    secp521r1_pubkey pk; unsigned char ser[200]; size_t len = sizeof(ser);
    secp521r1_context *ctx;
    int ok = sizeof(ctxbuf) >= secp521r1_context_preallocated_size(SECP521R1_CONTEXT_NONE);
    ctx = secp521r1_context_preallocated_create(ctxbuf, SECP521R1_CONTEXT_NONE);
    ok = ok && ctx && secp521r1_ec_pubkey_create(ctx, &pk, in);
    (void)ser; (void)len;
    out[0] = (unsigned char)ok;
    memcpy(out + 1, pk.data, 132); /* x || y, normalized */
}
