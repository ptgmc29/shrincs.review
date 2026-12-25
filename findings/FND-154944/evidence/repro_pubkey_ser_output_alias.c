#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include "secp521r1.h"

static int cb_hits = 0;
static void silent_cb(const char *msg, void *data) { (void)msg; (void)data; cb_hits++; }

int main(void) {
    secp521r1_context *ctx = secp521r1_context_create(SECP521R1_CONTEXT_NONE);
    unsigned char zero66[66], out66[66], sk1[66];
    secp521r1_pubkey p0, bad_pk, g_pk, orig_g;
    size_t outlen;
    int ret;

    secp521r1_context_set_illegal_callback(ctx, silent_cb, NULL);
    memset(zero66, 0, 66);
    memset(sk1, 0, 66); sk1[65] = 1;
    if (!secp521r1_ec_pubkey_parse(ctx, &p0, zero66, 66)) return 1;
    if (!secp521r1_ec_pubkey_create(ctx, &g_pk, sk1)) return 2;
    orig_g = g_pk;

    /* Case 1: Invalid pubkey (x = 0xff^66 >= p, y = +sqrt(b)) */
    bad_pk = p0;
    memset(bad_pk.data, 0xff, 66);

    /* 1a: Disjoint output -> rejected (ret=0, cb_hits=1) */
    outlen = 66; cb_hits = 0;
    ret = secp521r1_ec_pubkey_serialize(ctx, out66, &outlen, &bad_pk, SECP521R1_EC_PACKED);
    printf("Case 1a (invalid x=0xff^66, disjoint output): ret=%d outlen=%zu cb_hits=%d\n", ret, outlen, cb_hits);

    /* 1b: Aliased output == bad_pk.data -> memset(output, 0, 66) at L318 clears x to 0 BEFORE pubkey_load at L319! */
    outlen = 66; cb_hits = 0;
    ret = secp521r1_ec_pubkey_serialize(ctx, bad_pk.data, &outlen, &bad_pk, SECP521R1_EC_PACKED);
    printf("Case 1b (invalid x=0xff^66, output==pk.data): ret=%d outlen=%zu cb_hits=%d out_is_P0=%d\n",
           ret, outlen, cb_hits, memcmp(bad_pk.data, zero66, 66) == 0);

    /* Case 2: Partial shifted overlap in 198-byte workspace: output at ws+0 (66B), bad_pk at ws+30 (x[0..35] overlapped) */
    {
        unsigned char ws[198];
        secp521r1_pubkey shifted_bad = p0;
        memset(shifted_bad.data, 0xff, 36); /* x = 0xff^36 || 0x00^30 (>= p, invalid!) */
        outlen = 66; cb_hits = 0;
        ret = secp521r1_ec_pubkey_serialize(ctx, out66, &outlen, &shifted_bad, SECP521R1_EC_PACKED);
        printf("Case 2a (invalid shifted x=0xff^36||0^30, disjoint): ret=%d outlen=%zu cb_hits=%d\n", ret, outlen, cb_hits);

        memset(ws, 0, sizeof(ws));
        memcpy(ws + 30, shifted_bad.data, 132);
        outlen = 66; cb_hits = 0;
        ret = secp521r1_ec_pubkey_serialize(ctx, ws, &outlen, (const secp521r1_pubkey *)(ws + 30), SECP521R1_EC_PACKED);
        printf("Case 2b (invalid shifted x, output=ws+0, pk=ws+30): ret=%d outlen=%zu cb_hits=%d out_is_P0=%d\n",
               ret, outlen, cb_hits, memcmp(ws, zero66, 66) == 0);
    }

    /* Case 3: Valid pubkey G with output == g_pk.data -> zeroes G.x, fails ARG_CHECK, corrupts G in place! */
    outlen = 66; cb_hits = 0;
    ret = secp521r1_ec_pubkey_serialize(ctx, g_pk.data, &outlen, &g_pk, SECP521R1_EC_PACKED);
    printf("Case 3 (valid G, output==pk.data): ret=%d outlen=%zu cb_hits=%d pk_corrupted=%d\n",
           ret, outlen, cb_hits, memcmp(&g_pk, &orig_g, sizeof(orig_g)) != 0);

    secp521r1_context_destroy(ctx);
    return 0;
}
