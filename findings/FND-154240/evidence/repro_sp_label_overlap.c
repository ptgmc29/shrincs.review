#include <stdio.h>
#include <string.h>
#include "secp521r1.h"
#include "secp521r1_silentpayments.h"

int main(void) {
    secp521r1_context *ctx = secp521r1_context_create(SECP521R1_CONTEXT_NONE);
    unsigned char scan_sk[66], tw_disjoint[66], ser_disjoint[66], ser_from_tw[66];
    secp521r1_silentpayments_label lbl_disjoint;
    secp521r1_pubkey pk_from_tw;
    size_t outlen;
    int ret;

    memset(scan_sk, 0, 66); scan_sk[65] = 9;

    /* Control: disjoint buffers */
    ret = secp521r1_silentpayments_recipient_label_create(ctx, &lbl_disjoint, tw_disjoint, scan_sk, 1);
    secp521r1_silentpayments_recipient_label_serialize(ctx, ser_disjoint, &lbl_disjoint);
    secp521r1_ec_pubkey_create(ctx, &pk_from_tw, tw_disjoint);
    outlen = 66;
    secp521r1_ec_pubkey_serialize(ctx, ser_from_tw, &outlen, &pk_from_tw, SECP521R1_EC_PACKED);
    printf("Disjoint: ret=%d tweak_matches_label=%d\n", ret, memcmp(ser_disjoint, ser_from_tw, 66) == 0);

    /* Exact overlap: label->data == label_tweak66 */
    {
        unsigned char shared[sizeof(secp521r1_silentpayments_label) + 66];
        secp521r1_silentpayments_label *lbl = (secp521r1_silentpayments_label *)shared;
        unsigned char *tw = shared;
        int tw_ok, match = 0;
        memset(shared, 0, sizeof(shared));
        ret = secp521r1_silentpayments_recipient_label_create(ctx, lbl, tw, scan_sk, 1);
        tw_ok = secp521r1_ec_seckey_verify(ctx, tw);
        if (tw_ok) {
            secp521r1_ec_pubkey_create(ctx, &pk_from_tw, tw);
            outlen = 66;
            secp521r1_ec_pubkey_serialize(ctx, ser_from_tw, &outlen, &pk_from_tw, SECP521R1_EC_PACKED);
            match = (memcmp(ser_disjoint, ser_from_tw, 66) == 0);
        }
        printf("Exact overlap (offset 0): ret=%d label_matches_disjoint=%d tw_matches_disjoint=%d tw_valid_seckey=%d tw_matches_label=%d tw[0..3]=%02x%02x%02x%02x\n",
               ret, memcmp(lbl, &lbl_disjoint, sizeof(*lbl)) == 0, memcmp(tw, tw_disjoint, 66) == 0,
               tw_ok, match, tw[0], tw[1], tw[2], tw[3]);
    }

    /* Shifted overlap: label_tweak66 starts at shared+100 (overlaps tail 36 bytes of label->data) */
    {
        unsigned char shared[sizeof(secp521r1_silentpayments_label) + 66];
        secp521r1_silentpayments_label *lbl = (secp521r1_silentpayments_label *)shared;
        unsigned char *tw = shared + 100;
        int tw_ok, match = 0;
        memset(shared, 0, sizeof(shared));
        ret = secp521r1_silentpayments_recipient_label_create(ctx, lbl, tw, scan_sk, 1);
        tw_ok = secp521r1_ec_seckey_verify(ctx, tw);
        if (tw_ok) {
            secp521r1_ec_pubkey_create(ctx, &pk_from_tw, tw);
            outlen = 66;
            secp521r1_ec_pubkey_serialize(ctx, ser_from_tw, &outlen, &pk_from_tw, SECP521R1_EC_PACKED);
            match = (memcmp(ser_disjoint, ser_from_tw, 66) == 0);
        }
        printf("Shifted overlap (offset 100): ret=%d label_matches_disjoint=%d tw_matches_disjoint=%d tw_valid_seckey=%d tw_matches_label=%d\n",
               ret, memcmp(lbl, &lbl_disjoint, sizeof(*lbl)) == 0, memcmp(tw, tw_disjoint, 66) == 0,
               tw_ok, match);
    }

    secp521r1_context_destroy(ctx);
    return 0;
}
