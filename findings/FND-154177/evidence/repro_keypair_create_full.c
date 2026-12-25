#include <stdio.h>
#include <string.h>
#include "secp521r1.h"
#include "secp521r1_extrakeys.h"

int main(void) {
    secp521r1_context *ctx = secp521r1_context_create(SECP521R1_CONTEXT_SIGN | SECP521R1_CONTEXT_VERIFY);
    unsigned char sk[66];
    union {
        secp521r1_keypair kp;
        unsigned char raw[264];
    } u;
    int r;

    memset(sk, 0x22, 66);
    sk[0] = 0x01; /* valid P-521 seckey (< n): 0x012222...22 */

#ifdef MODE_EXACT
    memcpy(u.raw, sk, 66);
    r = secp521r1_keypair_create(ctx, &u.kp, u.raw);
    printf("MODE_EXACT (off=0): ret=%d first8=%02x%02x%02x%02x%02x%02x%02x%02x\n",
           r, u.kp.data[0], u.kp.data[1], u.kp.data[2], u.kp.data[3],
           u.kp.data[4], u.kp.data[5], u.kp.data[6], u.kp.data[7]);
#elif defined(MODE_TAIL_OVERLAP)
    /* 8-byte tail overlap at offset 190: L48 memset zeroes sk[0..7], leaving valid non-zero sk[8..65]! */
    memcpy(u.raw + 190, sk, 66);
    r = secp521r1_keypair_create(ctx, &u.kp, u.raw + 190);
    printf("MODE_TAIL_OVERLAP (off=190): ret=%d (SILENT CORRUPTION!) kp.data[0..9]=%02x%02x%02x%02x%02x%02x%02x%02x%02x%02x (orig=%02x%02x...)\n",
           r, u.kp.data[0], u.kp.data[1], u.kp.data[2], u.kp.data[3],
           u.kp.data[4], u.kp.data[5], u.kp.data[6], u.kp.data[7],
           u.kp.data[8], u.kp.data[9], sk[0], sk[1]);
#elif defined(MODE_HEAD_OVERLAP)
    /* 1-byte shifted head overlap at offset 1: L54 memcpy triggers ASan memcpy-param-overlap! */
    memcpy(u.raw + 1, sk, 66);
    r = secp521r1_keypair_create(ctx, &u.kp, u.raw + 1);
    printf("MODE_HEAD_OVERLAP (off=1): ret=%d\n", r);
#endif
    secp521r1_context_destroy(ctx);
    return 0;
}
