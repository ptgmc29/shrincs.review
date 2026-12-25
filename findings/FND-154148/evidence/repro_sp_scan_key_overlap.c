#include <stdio.h>
#include <string.h>
#include "secp521r1.h"
#include "secp521r1_extrakeys.h"
#include "secp521r1_silentpayments.h"

int main(void) {
    secp521r1_context *ctx = secp521r1_context_create(SECP521R1_CONTEXT_NONE);
    unsigned char sender_sk[66], scan_sk[66], spend_sk[66], outpoint[36];
    secp521r1_keypair sender_kp;
    const secp521r1_keypair *sender_kps[1] = { &sender_kp };
    secp521r1_pubkey sender_pk, scan_pk, spend_pk, gen_out;
    const secp521r1_pubkey *sender_pks[1] = { &sender_pk };
    secp521r1_pubkey *gen_outs[1] = { &gen_out };
    const secp521r1_pubkey *tx_outs[1] = { &gen_out };
    secp521r1_silentpayments_recipient recip;
    const secp521r1_silentpayments_recipient *recips[1] = { &recip };
    secp521r1_silentpayments_prevouts_summary summary;
    secp521r1_silentpayments_found_output found_disjoint;
    secp521r1_silentpayments_found_output *found_ptrs[1] = { &found_disjoint };
    uint32_t n_found = 0;
    int ret, i;

    memset(sender_sk, 0, 66); sender_sk[65] = 3;
    memset(spend_sk, 0, 66);  spend_sk[65] = 5;
    /* scan_sk has nonzero bytes in both high (byte 1) and low (byte 65) positions */
    memset(scan_sk, 0, 66); scan_sk[1] = 0x11; scan_sk[65] = 0x22;
    for (i = 0; i < 36; i++) outpoint[i] = (unsigned char)(i + 1);

    if (!secp521r1_keypair_create(ctx, &sender_kp, sender_sk)) return 1;
    if (!secp521r1_ec_pubkey_create(ctx, &sender_pk, sender_sk)) return 2;
    if (!secp521r1_ec_pubkey_create(ctx, &scan_pk, scan_sk)) return 3;
    if (!secp521r1_ec_pubkey_create(ctx, &spend_pk, spend_sk)) return 4;

    recip.scan_pubkey = scan_pk;
    recip.spend_pubkey = spend_pk;
    recip.index = 0;

    if (!secp521r1_silentpayments_sender_create_outputs(ctx, gen_outs, recips, 1, outpoint, sender_kps, 1, NULL, 0)) return 5;
    if (!secp521r1_silentpayments_recipient_prevouts_summary_create(ctx, &summary, outpoint, sender_pks, 1)) return 6;

    /* Control: disjoint buffers */
    ret = secp521r1_silentpayments_recipient_scan_outputs(ctx, found_ptrs, &n_found, tx_outs, 1, scan_sk, &summary, &spend_pk, NULL, NULL);
    printf("Disjoint: ret=%d n_found=%u\n", ret, n_found);

    /* Partial overlap: found_outputs[0] ends 1 byte into scan_sk (or starts 1 byte before end of scan_sk) */
    {
        unsigned char shared[sizeof(secp521r1_silentpayments_found_output) + 66];
        secp521r1_silentpayments_found_output *f_alias = (secp521r1_silentpayments_found_output *)(shared + 32);
        secp521r1_silentpayments_found_output *f_ptrs[1] = { f_alias };
        unsigned char *sk_alias = shared; /* bytes 0..31 survive (scan_sk[1]=0x11), bytes 32..65 zeroed! */
        uint32_t n_found_alias = 99;
        memset(shared, 0, sizeof(shared));
        memcpy(sk_alias, scan_sk, 66);

        ret = secp521r1_silentpayments_recipient_scan_outputs(ctx, f_ptrs, &n_found_alias, tx_outs, 1, sk_alias, &summary, &spend_pk, NULL, NULL);
        printf("Partial overlap (tail 34B zeroed): ret=%d n_found=%u sk_tail_byte65=0x%02x (was 0x%02x)\n",
               ret, n_found_alias, sk_alias[65], scan_sk[65]);
    }

    secp521r1_context_destroy(ctx);
    return 0;
}
