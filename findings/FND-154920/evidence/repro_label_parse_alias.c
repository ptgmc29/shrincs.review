#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include "secp521r1.h"
#include "secp521r1_extrakeys.h"
#include "secp521r1_silentpayments.h"

int main(void) {
    secp521r1_context *ctx = secp521r1_context_create(SECP521R1_CONTEXT_NONE);
    unsigned char zero66[66], invalid66[66], g_packed[66], out66[66];
    secp521r1_pubkey g_pk;
    unsigned char sk1[66];
    secp521r1_silentpayments_label lbl_p0, lbl_g, lbl;
    size_t outlen = 66;
    int ret;

    memset(zero66, 0, 66);
    memset(invalid66, 0xff, 66);
    memset(sk1, 0, 66); sk1[65] = 1;
    if (!secp521r1_ec_pubkey_create(ctx, &g_pk, sk1)) return 1;
    if (!secp521r1_ec_pubkey_serialize(ctx, g_packed, &outlen, &g_pk, SECP521R1_EC_PACKED)) return 2;
    if (!secp521r1_silentpayments_recipient_label_parse(ctx, &lbl_p0, zero66)) return 3;
    if (!secp521r1_silentpayments_recipient_label_parse(ctx, &lbl_g, g_packed)) return 4;

    /* Case 1: Invalid in66 = 0xff^66 (>= p) -> disjoint rejects, aliased succeeds with P_0! */
    ret = secp521r1_silentpayments_recipient_label_parse(ctx, &lbl, invalid66);
    printf("Case 1a (invalid 0xff^66, disjoint): ret=%d\n", ret);

    memcpy(lbl.data, invalid66, 66);
    ret = secp521r1_silentpayments_recipient_label_parse(ctx, &lbl, lbl.data);
    printf("Case 1b (invalid 0xff^66, in66==label.data): ret=%d label_is_P0=%d\n",
           ret, memcmp(&lbl, &lbl_p0, sizeof(lbl)) == 0);

    /* Case 2: Valid in66 = G_packed -> aliased silently replaces G with P_0 and returns 1! */
    memcpy(lbl.data, g_packed, 66);
    ret = secp521r1_silentpayments_recipient_label_parse(ctx, &lbl, lbl.data);
    printf("Case 2 (valid G_packed, in66==label.data): ret=%d label_is_P0=%d label_is_G=%d\n",
           ret, memcmp(&lbl, &lbl_p0, sizeof(lbl)) == 0, memcmp(&lbl, &lbl_g, sizeof(lbl)) == 0);

    /* Case 3: Shifted overlap in 166-byte workspace (label at offset 0, invalid in66 at offset 100) */
    {
        unsigned char ws[166];
        unsigned char shifted_in[66];
        memset(ws, 0, sizeof(ws));
        /* Build an invalid in66 (>= p, top byte 0xff) whose low 30 bytes give an on-curve x when top 36 bytes are zeroed */
        memset(shifted_in, 0, 66);
        shifted_in[0] = 0xff; /* invalid >= p */
        /* Find a small valid x in low 30 bytes (e.g. x = 0 -> P_0, or x = k > 0 on-curve!) */
        for (unsigned k = 1; k < 256; k++) {
            unsigned char test66[66];
            memset(test66, 0, 66);
            test66[65] = (unsigned char)k;
            secp521r1_silentpayments_label tmp;
            if (secp521r1_silentpayments_recipient_label_parse(ctx, &tmp, test66)) {
                shifted_in[65] = (unsigned char)k;
                break;
            }
        }
        ret = secp521r1_silentpayments_recipient_label_parse(ctx, &lbl, shifted_in);
        printf("Case 3a (invalid shifted_in top=0xff lsb=%u, disjoint): ret=%d\n", shifted_in[65], ret);

        memcpy(ws + 100, shifted_in, 66);
        ret = secp521r1_silentpayments_recipient_label_parse(ctx, (secp521r1_silentpayments_label *)ws, ws + 100);
        memset(out66, 0, 66);
        if (ret) secp521r1_silentpayments_recipient_label_serialize(ctx, out66, (const secp521r1_silentpayments_label *)ws);
        printf("Case 3b (invalid shifted_in at ws+100, label at ws+0): ret=%d parsed_x_top=0x%02x parsed_x_lsb=%u\n",
               ret, out66[0], out66[65]);
    }

    secp521r1_context_destroy(ctx);
    return 0;
}
