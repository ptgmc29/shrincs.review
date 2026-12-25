/* selfcheck.c - prints results of the operations measured by ctpath.c, to compare the Cortex-M0 build (run under
 * qemu-arm with the small runtime in mini.c) against a native build: the same lines mean the traced build works. */
#include "secp521r1.c"
#include <stdio.h>
static void hex(const char *name, const unsigned char *b, int n) { static const char d[] = "0123456789abcdef"; char s[300]; int i;
    for (i = 0; i < n && i < 140; i++) { s[2 * i] = d[b[i] >> 4]; s[2 * i + 1] = d[b[i] & 15]; } s[2 * i] = 0; printf("%s %s\n", name, s); }
int main(void) {
    int k, i;
    secp521r1_context *ctx = secp521r1_context_create(SECP521R1_CONTEXT_NONE);
    for (k = 1; k <= 3; k++) {
        unsigned char sk[66], tw[66], out[133]; size_t len = 133; p521_scalar a, b, r; p521_fe f, g; secp521r1_pubkey pk;
        for (i = 0; i < 66; i++) { sk[i] = (unsigned char)(17 * i + 29 * k + (i * i) % 7); tw[i] = (unsigned char)(0x3d + 7 * i); }
        sk[0] = 0; tw[0] = 0;
        p521_scalar_set_b66(&a, sk, NULL); p521_scalar_set_b66(&b, tw, NULL);
        p521_scalar_mul(&r, &a, &b); p521_scalar_get_b66(out, &r); hex("scalar_mul", out, 66);
        p521_scalar_inverse(&r, &a); p521_scalar_get_b66(out, &r); hex("scalar_inverse", out, 66);
        p521_fe_set_bytes_mod(&f, sk); p521_fe_inv(&g, &f); p521_fe_normalize(&g); p521_fe_get_bytes(out, &g); hex("fe_inv", out, 66);
        printf("pubkey_create %d\n", secp521r1_ec_pubkey_create(ctx, &pk, sk));
        secp521r1_ec_pubkey_serialize(ctx, out, &len, &pk, SECP521R1_EC_UNCOMPRESSED); hex("pubkey_x", out + 1, 66); hex("pubkey_y", out + 67, 66);
        printf("tweak_mul %d\n", secp521r1_ec_seckey_tweak_mul(ctx, sk, tw)); hex("tweaked", sk, 66);
    }
    return 0;
}
