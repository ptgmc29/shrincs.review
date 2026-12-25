#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include "p521/src/secp521r1.c"

static volatile unsigned char g_stack_dump[16384];

__attribute__((noinline))
static void capture_dead_stack(void) {
    volatile unsigned char probe[16384];
    for (size_t i = 0; i < sizeof(probe); i++) {
        g_stack_dump[i] = probe[i];
    }
}

__attribute__((noinline))
static int call_scan(
    const secp521r1_context *ctx,
    secp521r1_silentpayments_found_output **found,
    uint32_t *n_found,
    const secp521r1_pubkey *const *tx_outputs,
    size_t n_tx_outputs,
    const unsigned char *scan_key66,
    const secp521r1_silentpayments_prevouts_summary *summary,
    const secp521r1_pubkey *spend_pubkey,
    secp521r1_silentpayments_label_lookup label_lookup,
    const void *label_ctx
) {
    return secp521r1_silentpayments_recipient_scan_outputs(
        ctx, found, n_found, tx_outputs, n_tx_outputs,
        scan_key66, summary, spend_pubkey, label_lookup, label_ctx
    );
}

static const unsigned char *dummy_label_lookup(const unsigned char *label66, const void *ctx) {
    (void)label66; (void)ctx;
    return NULL;
}

static int find_fe_in_dump(const p521_fe *needle, size_t *out_offset) {
    size_t nlen = sizeof(needle->n);
    for (size_t i = 0; i + nlen <= sizeof(g_stack_dump); i++) {
        if (memcmp((const void *)(g_stack_dump + i), needle->n, nlen) == 0) {
            *out_offset = i;
            return 1;
        }
    }
    return 0;
}

int main(void) {
    secp521r1_context *ctx = secp521r1_context_create(SECP521R1_CONTEXT_NONE);
    unsigned char scan_key[66], spend_key[66], sender_sk[66], tx_sk1[66], tx_sk2[66];
    secp521r1_pubkey spend_pk, sender_pk, tx_pk1, tx_pk2;
    const secp521r1_pubkey *prevout_pks[1];
    const secp521r1_pubkey *tx_pks[2];
    unsigned char outpoint[36];
    secp521r1_silentpayments_prevouts_summary summary;
    secp521r1_silentpayments_found_output found_arr[2];
    secp521r1_silentpayments_found_output *found_ptrs[2] = { &found_arr[0], &found_arr[1] };
    uint32_t n_found = 0;

    memset(scan_key, 0x11, 66); scan_key[0] = 0;
    memset(spend_key, 0x22, 66); spend_key[0] = 0;
    memset(sender_sk, 0x33, 66); sender_sk[0] = 0;
    memset(tx_sk1, 0x44, 66); tx_sk1[0] = 0;
    memset(tx_sk2, 0x55, 66); tx_sk2[0] = 0;
    memset(outpoint, 0x77, 36);

    if (!secp521r1_ec_pubkey_create(ctx, &spend_pk, spend_key)) return 1;
    if (!secp521r1_ec_pubkey_create(ctx, &sender_pk, sender_sk)) return 2;
    if (!secp521r1_ec_pubkey_create(ctx, &tx_pk1, tx_sk1)) return 3;
    if (!secp521r1_ec_pubkey_create(ctx, &tx_pk2, tx_sk2)) return 4;

    prevout_pks[0] = &sender_pk;
    tx_pks[0] = &tx_pk1;
    tx_pks[1] = &tx_pk2;
    if (!secp521r1_silentpayments_recipient_prevouts_summary_create(ctx, &summary, outpoint, prevout_pks, 1)) return 5;

    p521_ge prev_ge, spend_ge, tx_ge[2], unlabeled_ge, unlabeled_neg_ge;
    p521_gej cand_gej[2], tx_gej[2];
    p521_scalar scan_sc, ih_sc, tk_sc;
    unsigned char shared66[66];
    int overflow = 0;
    p521_scalar_set_b66(&scan_sc, scan_key, &overflow);
    secp521r1_pubkey_load(ctx, &spend_ge, &spend_pk);
    secp521r1_pubkey_load(ctx, &tx_ge[0], &tx_pk1);
    secp521r1_pubkey_load(ctx, &tx_ge[1], &tx_pk2);
    p521_sp_ge_from_bytes_checked(&prev_ge, &summary.data[5]);
    p521_scalar_set_b66_seckey(&ih_sc, &summary.data[5 + 132]);
    p521_scalar_mul(&scan_sc, &scan_sc, &ih_sc);
    p521_sp_create_shared_secret(shared66, &prev_ge, &scan_sc);
    p521_sp_create_output_tweak(ctx, &tk_sc, shared66, 0);
    unlabeled_ge = spend_ge;
    p521_eckey_pubkey_tweak_add(&unlabeled_ge, &tk_sc);
    p521_ge_neg(&unlabeled_neg_ge, &unlabeled_ge);
    for (int i = 0; i < 2; i++) {
        p521_gej_set_ge(&tx_gej[i], &tx_ge[i]);
        p521_gej_add_ge_var(&cand_gej[i], &tx_gej[i], &unlabeled_neg_ge, NULL);
    }

    p521_fe u_first, zi_last, zi2_last, zi3_last;
    {
        p521_fe prod, u;
        p521_fe_mul(&prod, &cand_gej[0].z, &cand_gej[1].z);
        p521_fe_inv_var(&u, &prod);
        p521_fe_mul(&zi_last, &cand_gej[0].z, &u);
        p521_fe_mul(&u_first, &u, &cand_gej[1].z);
        p521_fe_sqr(&zi2_last, &zi_last);
        p521_fe_mul(&zi3_last, &zi2_last, &zi_last);
    }

    int ret = call_scan(ctx, found_ptrs, &n_found, tx_pks, 2, scan_key, &summary, &spend_pk, dummy_label_lookup, NULL);
    capture_dead_stack();

    size_t off_u = 0, off_zi2 = 0, off_zi3 = 0;
    int hit_u = find_fe_in_dump(&u_first, &off_u);
    int hit_zi2 = find_fe_in_dump(&zi2_last, &off_zi2);
    int hit_zi3 = find_fe_in_dump(&zi3_last, &off_zi3);
    printf("scan ret=%d n_found=%u | u_first=%d (off=%zu) | zi2_last=%d (off=%zu) | zi3_last=%d (off=%zu)\n",
           ret, n_found, hit_u, off_u, hit_zi2, off_zi2, hit_zi3, off_zi3);

    p521_fe exp_x = unlabeled_ge.x;
    p521_fe_normalize(&exp_x);

    /* Recovery A: from (zi2, zi3) directly -> unique signed zi = zi3 / zi2 */
    if (hit_zi2 && hit_zi3) {
        p521_fe rec_zi2, rec_zi3, rec_zi2_inv, rec_zi, rec_z, half, diff_x, cand_x;
        memcpy(rec_zi2.n, (const void *)(g_stack_dump + off_zi2), sizeof(rec_zi2.n));
        memcpy(rec_zi3.n, (const void *)(g_stack_dump + off_zi3), sizeof(rec_zi3.n));
        p521_fe_inv_var(&rec_zi2_inv, &rec_zi2);
        p521_fe_mul(&rec_zi, &rec_zi3, &rec_zi2_inv);
        p521_fe_inv_var(&rec_z, &rec_zi);
        p521_fe_set_int(&half, 2);
        p521_fe_inv_var(&half, &half);
        p521_fe_mul(&diff_x, &rec_z, &half);
        cand_x = tx_ge[1].x;
        p521_fe_add(&cand_x, &diff_x);
        p521_fe_normalize(&cand_x);
        printf("Recovery from (zi2, zi3) exact: match=%d\n", p521_fe_equal(&cand_x, &exp_x));
    }
    /* Recovery B: from zi2 alone via sqrt(zi2) -> +/- zi -> 2 candidates */
    if (hit_zi2) {
        p521_fe rec_zi2, rec_zi, rec_z, half, diff_x, neg_diff, c_plus, c_minus;
        memcpy(rec_zi2.n, (const void *)(g_stack_dump + off_zi2), sizeof(rec_zi2.n));
        p521_fe_sqrt(&rec_zi, &rec_zi2);
        p521_fe_inv_var(&rec_z, &rec_zi);
        p521_fe_set_int(&half, 2);
        p521_fe_inv_var(&half, &half);
        p521_fe_mul(&diff_x, &rec_z, &half);
        c_plus = tx_ge[1].x;
        p521_fe_add(&c_plus, &diff_x);
        c_minus = tx_ge[1].x;
        p521_fe_negate(&neg_diff, &diff_x, 1);
        p521_fe_add(&c_minus, &neg_diff);
        p521_fe_normalize(&c_plus);
        p521_fe_normalize(&c_minus);
        printf("Recovery from zi2 alone (+/-sqrt): match_plus=%d match_minus=%d\n",
               p521_fe_equal(&c_plus, &exp_x), p521_fe_equal(&c_minus, &exp_x));
    }
    secp521r1_context_destroy(ctx);
    return 0;
}
