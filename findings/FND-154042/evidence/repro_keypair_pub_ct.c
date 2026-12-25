#include <stdio.h>
#include <string.h>
#include <valgrind/memcheck.h>
#include "secp521r1.h"
#include "secp521r1_extrakeys.h"
#include "secp521r1_schnorrsig.h"

int main(void) {
    secp521r1_context *ctx = secp521r1_context_create(SECP521R1_CONTEXT_DECLASSIFY);
    unsigned char sk[66], out66[66], msg[32], aux[32], sig132[132];
    secp521r1_keypair kp;
    secp521r1_pubkey pk;
    size_t outlen = sizeof(out66);
    int ret, i;

    memset(sk, 0, sizeof(sk));
    sk[65] = 7;
    for (i = 0; i < 32; i++) { msg[i] = (unsigned char)(i + 1); aux[i] = (unsigned char)(i + 3); }

    VALGRIND_MAKE_MEM_UNDEFINED(sk, sizeof(sk));
    ret = secp521r1_keypair_create(ctx, &kp, sk);
    VALGRIND_MAKE_MEM_DEFINED(&ret, sizeof(ret));
    if (!ret) return 1;

    ret = secp521r1_keypair_pub(ctx, &pk, &kp);
    if (!ret) return 2;

    {
        unsigned char vbits[132];
        int undef = 0;
        VALGRIND_GET_VBITS(pk.data, vbits, 132);
        for (i = 0; i < 132; i++) if (vbits[i]) undef++;
        printf("After keypair_pub: pk.data undef bytes = %d/132\n", undef);
    }

    /* Downstream public-key consumer 1: serialize packed66 */
    ret = secp521r1_ec_pubkey_serialize(ctx, out66, &outlen, &pk, SECP521R1_EC_PACKED);
    printf("ec_pubkey_serialize ret=%d outlen=%zu\n", ret, outlen);

    /* Downstream public-key consumer 2: schnorrsig_verify */
    ret = secp521r1_schnorrsig_sign(ctx, sig132, msg, sizeof(msg), &kp, aux);
    if (!ret) return 3;
    ret = secp521r1_schnorrsig_verify(ctx, sig132, msg, sizeof(msg), &pk);
    printf("schnorrsig_verify ret=%d\n", ret);

    secp521r1_context_destroy(ctx);
    return 0;
}
