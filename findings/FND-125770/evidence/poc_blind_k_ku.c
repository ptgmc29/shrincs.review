/* Clean-room PoC for FND-125770 against wolfSSL/wolfssl commit f1bb58b3c66576dd626e5f1537071ca8dddcefec.
 * Demonstrates:
 *  1) Under WOLFSSL_ECC_BLIND_K, synchronous export/ECDH properly clear key->ku via ecc_put_k().
 *  2) Under WC_ECC_NONBLOCK + WOLFSSL_SP_NONBLOCK on P-521, both wc_ecc_shared_secret() and
 *     wc_ecc_sign_hash() leave the exact unmasked 66-byte private scalar in key->ku on every
 *     FP_WOULDBLOCK yield and persistently after cancellation via wc_ecc_set_nonblock(&key, NULL).
 *  3) Calling ecc_put_k(&key) after every FP_WOULDBLOCK yield still completes both P-521 ECDH
 *     (identical shared secret) and P-521 ECDSA (verified signature), refuting the ecc.c:5537/8282
 *     comments claiming an incomplete operation still needs key->ku across yields.
 *
 * Build & run strictly inside a --network none container against pinned wolfSSL f1bb58b3 with
 * user_settings.h defining:
 *   WOLFCRYPT_ONLY, HAVE_ECC, HAVE_ECC521, ECC_USER_CURVES, HAVE_ECC_DHE, HAVE_ECC_SIGN,
 *   HAVE_ECC_VERIFY, WOLFSSL_ECC_BLIND_K, ECC_TIMING_RESISTANT, WOLFSSL_HAVE_SP_ECC,
 *   WOLFSSL_SP_521, WOLFSSL_SP_MATH_ALL, WOLFSSL_SP_NO_256, WOLFSSL_SP_NO_ASM,
 *   WOLFSSL_SP_NO_MALLOC, HAVE___UINT128_T, WC_ECC_NONBLOCK, WOLFSSL_SP_NONBLOCK,
 *   WOLFSSL_SHA256, WOLFSSL_SHA512, HAVE_HASHDRBG, NO_RSA, NO_DH, NO_DSA, NO_AES,
 *   NO_DES3, NO_MD5, NO_SHA, NO_RC4, NO_PWDBASED, NO_CODING, NO_CERTS, NO_ASN.
 */
#include <stdio.h>
#include <string.h>
#include <wolfssl/wolfcrypt/settings.h>
#include <wolfssl/wolfcrypt/ecc.h>
#include <wolfssl/wolfcrypt/random.h>

static int is_all_zero_dp(const mp_int *m) {
    int i;
    if (m == NULL) return 1;
    if (m->used != 0) return 0;
    for (i = 0; i < (int)m->size; i++) {
        if (m->dp[i] != 0) return 0;
    }
    return 1;
}

static int dump_and_match(const char *label, const ecc_key *key, const byte *want_priv, word32 sz) {
    byte got[80];
    int all_zero = is_all_zero_dp(key->ku);
    memset(got, 0, sizeof(got));
    if (!all_zero) {
        mp_to_unsigned_bin_len((mp_int *)key->ku, got, (int)sz);
    }
    int exact_match = (!all_zero && memcmp(got, want_priv, sz) == 0);
    printf("%-48s ku_zero=%d ku_used=%u matches_priv=%d\n",
           label, all_zero, (unsigned)key->ku->used, exact_match);
    return exact_match;
}

int main(void) {
    WC_RNG rng;
    ecc_key key, peer;
    ecc_nb_ctx_t nb_ctx;
    byte priv_orig[66], priv_k_blinded[66];
    word32 privSz = sizeof(priv_orig);
    byte secret_sync[66], secret_nb[66], secret_nb_wiped[66];
    word32 sLen;
    byte hash[64], sig[200];
    word32 sigLen;
    int ret, yields, verified = 0;

    if ((ret = wc_InitRng(&rng)) != 0) { printf("InitRng failed: %d\n", ret); return 1; }
    if (wc_ecc_init(&key) != 0 || wc_ecc_init(&peer) != 0) return 2;
    if (wc_ecc_make_key_ex(&rng, 66, &key, ECC_SECP521R1) != 0) return 3;
    if (wc_ecc_make_key_ex(&rng, 66, &peer, ECC_SECP521R1) != 0) return 4;

    if (wc_ecc_export_private_only(&key, priv_orig, &privSz) != 0 || privSz != 66) return 5;
    mp_to_unsigned_bin_len(key.k, priv_k_blinded, 66);
    printf("SETUP: P-521 key blinded (key->k != priv): %d\n",
           memcmp(priv_k_blinded, priv_orig, 66) != 0);
    dump_and_match("0. After export_private_only (sync)", &key, priv_orig, 66);

    sLen = sizeof(secret_sync);
    ret = wc_ecc_shared_secret(&key, &peer, secret_sync, &sLen);
    printf("SYNC ECDH ret=%d len=%u\n", ret, sLen);
    dump_and_match("1. After sync ECDH", &key, priv_orig, 66);

    memset(&nb_ctx, 0, sizeof(nb_ctx));
    wc_ecc_set_nonblock(&key, &nb_ctx);
    sLen = sizeof(secret_nb);
    ret = wc_ecc_shared_secret(&key, &peer, secret_nb, &sLen);
    printf("NB ECDH first call ret=%d (FP_WOULDBLOCK=%d)\n", ret, FP_WOULDBLOCK);
    dump_and_match("2a. After NB ECDH FP_WOULDBLOCK yield", &key, priv_orig, 66);

    wc_ecc_set_nonblock(&key, NULL);
    dump_and_match("2b. After NB ECDH cancel (set_nonblock NULL)", &key, priv_orig, 66);

    key.state = 0;
    ecc_put_k(&key);
    memset(&nb_ctx, 0, sizeof(nb_ctx));
    wc_ecc_set_nonblock(&key, &nb_ctx);
    yields = 0;
    do {
        sLen = sizeof(secret_nb_wiped);
        ret = wc_ecc_shared_secret(&key, &peer, secret_nb_wiped, &sLen);
        if (ret == FP_WOULDBLOCK) {
            yields++;
            ecc_put_k(&key);
        }
    } while (ret == FP_WOULDBLOCK);
    printf("NB ECDH with ecc_put_k every yield: ret=%d yields=%d matches_sync=%d\n",
           ret, yields, (ret == 0 && sLen == 66 && memcmp(secret_sync, secret_nb_wiped, 66) == 0));
    dump_and_match("3. After NB ECDH completion", &key, priv_orig, 66);

    memset(hash, 0x42, sizeof(hash));
    memset(&nb_ctx, 0, sizeof(nb_ctx));
    wc_ecc_set_nonblock(&key, &nb_ctx);
    sigLen = sizeof(sig);
    ret = wc_ecc_sign_hash(hash, sizeof(hash), sig, &sigLen, &rng, &key);
    printf("NB ECDSA first call ret=%d (FP_WOULDBLOCK=%d)\n", ret, FP_WOULDBLOCK);
    dump_and_match("4a. After NB ECDSA FP_WOULDBLOCK yield", &key, priv_orig, 66);
    wc_ecc_set_nonblock(&key, NULL);
    dump_and_match("4b. After NB ECDSA cancel (set_nonblock NULL)", &key, priv_orig, 66);

    ecc_put_k(&key);
    memset(&nb_ctx, 0, sizeof(nb_ctx));
    wc_ecc_set_nonblock(&key, &nb_ctx);
    yields = 0;
    do {
        sigLen = sizeof(sig);
        ret = wc_ecc_sign_hash(hash, sizeof(hash), sig, &sigLen, &rng, &key);
        if (ret == FP_WOULDBLOCK) {
            yields++;
            ecc_put_k(&key);
        }
    } while (ret == FP_WOULDBLOCK);
    wc_ecc_set_nonblock(&key, NULL);
    if (ret == 0) {
        wc_ecc_verify_hash(sig, sigLen, hash, sizeof(hash), &verified, &key);
    }
    printf("NB ECDSA with ecc_put_k every yield: ret=%d yields=%d verified=%d\n",
           ret, yields, verified);
    dump_and_match("5. After NB ECDSA completion", &key, priv_orig, 66);

    wc_ecc_free(&peer);
    wc_ecc_free(&key);
    wc_FreeRng(&rng);
    return 0;
}
