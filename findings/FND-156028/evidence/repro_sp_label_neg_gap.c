#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "include/secp521r1.h"
#include "include/secp521r1_silentpayments.h"

static int g_cb = 0;
static void on_illegal(const char *msg, void *data) { (void)msg; (void)data; g_cb++; }

int main(void) {
    secp521r1_context *ctx = secp521r1_context_create(SECP521R1_CONTEXT_SIGN | SECP521R1_CONTEXT_VERIFY);
    unsigned char sk[66] = {0}, tw[66], out66[66];
    secp521r1_pubkey spend_pk, lbl_pk, neg_pk, out_pk;
    secp521r1_silentpayments_label lbl, bad_lbl;
    sk[65] = 7;
    secp521r1_context_set_illegal_callback(ctx, on_illegal, NULL);
    assert(secp521r1_ec_pubkey_create(ctx, &spend_pk, sk) == 1);
    assert(secp521r1_silentpayments_recipient_label_create(ctx, &lbl, tw, sk, 1) == 1);

    /* Case 1: label_serialize with bad magic */
    bad_lbl = lbl; bad_lbl.data[0] ^= 1; g_cb = 0;
    int s_magic = secp521r1_silentpayments_recipient_label_serialize(ctx, out66, &bad_lbl);
    int s_cb = g_cb;
    /* Case 2: create_labeled_spend_pubkey with B_spend + (-label) == O */
    assert(secp521r1_silentpayments_recipient_label_serialize(ctx, out66, &lbl) == 1);
    assert(secp521r1_ec_pubkey_parse(ctx, &lbl_pk, out66, 66) == 1);
    neg_pk = lbl_pk; assert(secp521r1_ec_pubkey_negate(ctx, &neg_pk) == 1);
    g_cb = 0;
    int c_inf = secp521r1_silentpayments_recipient_create_labeled_spend_pubkey(ctx, &out_pk, &neg_pk, &lbl);
    int c_cb = g_cb;
    printf("sp_label_neg: ser_magic=(ret=%d,cb=%d) create_inf=(ret=%d,cb=%d)\n", s_magic, s_cb, c_inf, c_cb);
    assert(s_magic == 0 && s_cb == 1 && c_inf == 0 && c_cb == 0);
    secp521r1_context_destroy(ctx);
    return 0;
}
