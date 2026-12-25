#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include "secp521r1.h"

static int cb_hits = 0;
static void silent_cb(const char *msg, void *data) { (void)msg; (void)data; cb_hits++; }

int main(void) {
    secp521r1_context *ctx = secp521r1_context_create(SECP521R1_CONTEXT_NONE);
    unsigned char zero66[66], out256[256];
    secp521r1_pubkey p0, corrupted_p0;
    size_t outlen;
    int ret;

    secp521r1_context_set_illegal_callback(ctx, silent_cb, NULL);
    memset(zero66, 0, sizeof(zero66));
    if (!secp521r1_ec_pubkey_parse(ctx, &p0, zero66, 66)) return 1;

    /* Case 1: Invalid off-curve pubkey formed by placing size_t len=66 in p0.data[0..7]. */
    corrupted_p0 = p0;
    {
        size_t fake_len = 66;
        memcpy(corrupted_p0.data, &fake_len, sizeof(fake_len));
    }

    /* 1a: Disjoint outputlen -> rejected (ret=0, illegal_callback fired) */
    outlen = 66; cb_hits = 0;
    ret = secp521r1_ec_pubkey_serialize(ctx, out256, &outlen, &corrupted_p0, SECP521R1_EC_PACKED);
    printf("Case 1a (invalid off-curve, disjoint outputlen): ret=%d outlen=%zu cb_hits=%d\n", ret, outlen, cb_hits);

    /* 1b: Aliased outputlen == (size_t *)corrupted_p0.data -> line 301 zeroes data[0..7] BEFORE pubkey_load! */
    cb_hits = 0;
    memset(out256, 0xAA, 66);
    ret = secp521r1_ec_pubkey_serialize(ctx, out256, (size_t *)corrupted_p0.data, &corrupted_p0, SECP521R1_EC_PACKED);
    printf("Case 1b (invalid off-curve, aliased outputlen==pk.data): ret=%d outlen_after=%zu cb_hits=%d out_is_P0_packed=%d\n",
           ret, *(size_t *)corrupted_p0.data, cb_hits, memcmp(out256, zero66, 66) == 0);

    /* 1c: After return, line 322 restored *outputlen=66 into corrupted_p0.data[0..7], so disjoint call rejects it again! */
    outlen = 66; cb_hits = 0;
    ret = secp521r1_ec_pubkey_serialize(ctx, out256, &outlen, &corrupted_p0, SECP521R1_EC_PACKED);
    printf("Case 1c (same struct re-checked with disjoint outputlen): ret=%d outlen=%zu cb_hits=%d\n", ret, outlen, cb_hits);

    /* Case 2: Valid pubkey G in a 144-byte workspace with outputlen overlapping pk.data[131] (1-byte overlap) */
    {
        unsigned char sk[66];
        union {
            unsigned char buf[144];
            size_t align_dummy;
        } ws;
        secp521r1_pubkey orig_pk;
        unsigned char expected_ser[66];
        size_t exp_len = 66;
        size_t *aliased_len;
        memset(sk, 0, sizeof(sk));
        sk[65] = 1;
        memset(&ws, 0, sizeof(ws));
        /* Find a valid key with pk.data[131] >= 66 so *aliased_len is in [66, 255] */
        do {
            sk[65]++;
            if (!secp521r1_ec_pubkey_create(ctx, &orig_pk, sk)) return 2;
        } while (orig_pk.data[131] < 66);

        if (!secp521r1_ec_pubkey_serialize(ctx, expected_ser, &exp_len, &orig_pk, SECP521R1_EC_PACKED)) return 3;
        /* Place orig_pk at ws.buf[5..136] so ws.buf[136] == orig_pk.data[131] is 8-byte aligned (136 % 8 == 0)! */
        memcpy(ws.buf + 5, orig_pk.data, 132);
        aliased_len = (size_t *)(ws.buf + 136); /* overlaps ONLY orig_pk.data[131] (LSB of y), ws.buf[137..143]==0 */
        printf("Case 2 setup: sk_lsb=%u pk.data[131]=0x%02x *aliased_len=%zu\n",
               sk[65], orig_pk.data[131], *aliased_len);
        cb_hits = 0;
        ret = secp521r1_ec_pubkey_serialize(ctx, out256, aliased_len, (const secp521r1_pubkey *)(ws.buf + 5), SECP521R1_EC_PACKED);
        printf("Case 2 (valid pubkey, 1-byte outputlen overlap at pk.data[131]): ret=%d *aliased_len=%zu cb_hits=%d pk_corrupted=%d\n",
               ret, *aliased_len, cb_hits, memcmp(ws.buf + 5, orig_pk.data, 132) != 0);
    }

    secp521r1_context_destroy(ctx);
    return 0;
}
