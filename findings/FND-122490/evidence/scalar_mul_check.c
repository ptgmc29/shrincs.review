/* p521_scalar_mul on the extreme inputs (libsecp521r1 5576d1da): prints r for a python check of a*b mod n. */
#include "secp521r1.c"
#include <stdio.h>
static void hex2b(unsigned char *o, const char *h) { int i; for (i = 0; i < 66; i++) { unsigned v; sscanf(h + 2 * i, "%2x", &v); o[i] = (unsigned char)v; } }
int main(void) {
    char ha[200], hb[200]; unsigned char ba[66], bb[66], out[66]; p521_scalar a, b, r; int ov, i;
    while (scanf("%199s %199s", ha, hb) == 2) {
        hex2b(ba, ha); hex2b(bb, hb);
        p521_scalar_set_b66(&a, ba, &ov); if (ov) return 2;
        p521_scalar_set_b66(&b, bb, &ov); if (ov) return 3;
        p521_scalar_mul(&r, &a, &b); p521_scalar_get_b66(out, &r);
        for (i = 0; i < 66; i++) printf("%02x", out[i]); printf("\n");
    }
    return 0;
}
