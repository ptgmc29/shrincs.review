/* client.c - a program that uses libsecp521r1 through its public headers only. Written for this record. */
#include <stdio.h>
#include <string.h>
#include "secp521r1.h"
#include "secp521r1_extrakeys.h"
#include "secp521r1_schnorrsig.h"
#include "secp521r1_ecdh.h"
int main(void) {
    secp521r1_context *ctx = secp521r1_context_create(SECP521R1_CONTEXT_NONE); secp521r1_keypair kp; secp521r1_pubkey pk, pk2; secp521r1_ecdsa_signature es;
    unsigned char sk[66], msg[32], msg64[64], sig[132], ser[67], out[64]; size_t len = sizeof(ser); int i, r;
    secp521r1_nonce_function nf = secp521r1_nonce_function_default;           /* data object of the library */
    secp521r1_ecdh_hash_function hf = secp521r1_ecdh_hash_function_shake256;   /* data object of the library */
    for (i = 0; i < 66; i++) sk[i] = (unsigned char)(i * 7 + 3);
    sk[0] = 0; for (i = 0; i < 32; i++) msg[i] = (unsigned char)i; for (i = 0; i < 64; i++) msg64[i] = (unsigned char)(i * 3);
    r = secp521r1_keypair_create(ctx, &kp, sk) && secp521r1_keypair_pub(ctx, &pk, &kp) && secp521r1_schnorrsig_sign(ctx, sig, msg, 32, &kp, NULL) && secp521r1_schnorrsig_verify(ctx, sig, msg, 32, &pk);
    printf("context created by the library: keypair, Schnorr sign and verify: %d\n", r);
    r = secp521r1_ecdsa_sign(ctx, &es, msg64, sk, nf, NULL) && secp521r1_ecdsa_verify(secp521r1_context_static, &es, msg64, &pk);
    printf("ECDSA sign with the library's default nonce function object, verify with its static context object: %d\n", r);
    r = secp521r1_ec_pubkey_serialize(secp521r1_context_static, ser, &len, &pk, SECP521R1_EC_COMPRESSED) && secp521r1_ec_pubkey_parse(secp521r1_context_static, &pk2, ser, len) && secp521r1_ec_pubkey_cmp(secp521r1_context_static, &pk, &pk2) == 0;
    printf("serialize, parse and compare through the static context object: %d (length %lu)\n", r, (unsigned long)len);
    r = secp521r1_ecdh(ctx, out, &pk, sk, hf, NULL);
    printf("ECDH with the library's hash function object: %d\n", r);
    printf("data object addresses non-null: %d %d %d\n", secp521r1_context_static != NULL, nf != NULL, hf != NULL);
    secp521r1_context_destroy(ctx);
    return 0;
}
