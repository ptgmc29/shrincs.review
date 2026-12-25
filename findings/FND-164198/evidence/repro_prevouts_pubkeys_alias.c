/* Reproducer: secp521r1_silentpayments_recipient_prevouts_summary_create
 * entry memset (main_impl.h:427) zeroes the low byte of an overlapping
 * pubkeys[0] pointer on 64-bit little-endian, redirecting &keys[1] -> &keys[0],
 * returning 1 with wrong A_sum so recipient_scan_outputs misses the payment.
 * Strict C89 (-std=c89 -pedantic), UBSan/ASan-clean.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "secp521r1.h"
#include "secp521r1_silentpayments.h"

typedef secp521r1_silentpayments_prevouts_summary PS;

static int g_illegal_cb = 0;
static void ill_cb(const char *msg, void *data) {
    (void)msg;
    (void)data;
    g_illegal_cb++;
}

static unsigned char *align256(unsigned char *p) {
    size_t rem = (size_t)p % 256u;
    return p + (rem ? (256u - rem) : 0u);
}

static void print_hex(const char *label, const unsigned char *buf, size_t len) {
    size_t i;
    printf("%s=", label);
    for (i = 0; i < len; i++) {
        printf("%02x", (unsigned)buf[i]);
    }
    printf("\n");
}

int main(void) {
    secp521r1_context *ctx = secp521r1_context_create(SECP521R1_CONTEXT_NONE);
    unsigned char *m1 = (unsigned char *)calloc(1, 768);
    unsigned char *m2 = (unsigned char *)calloc(1, 768);
    unsigned char *b;
    unsigned char op[36];
    unsigned char sk0[66], sk1[66], scan_sk[66], spend_sk[66];
    secp521r1_pubkey *keys;
    secp521r1_pubkey scan_pk, spend_pk, gen_out_val;
    secp521r1_pubkey *gen_outs[1];
    const secp521r1_pubkey *tx_outs[1];
    const secp521r1_pubkey **pubkeys;
    const secp521r1_pubkey *one[1];
    const unsigned char *sender_sks[1];
    secp521r1_silentpayments_recipient recip_val;
    const secp521r1_silentpayments_recipient *recips[1];
    secp521r1_silentpayments_found_output found_want_val, found_alias_val;
    secp521r1_silentpayments_found_output *found_want[1], *found_alias[1];
    uint32_t nf_want = 99, nf_alias = 99;
    PS *ps, want, decoy;
    int ok = 1, r_alias, r_send, r_scan_want, r_scan_alias;

    if (!ctx || !m1 || !m2) {
        fprintf(stderr, "alloc failed\n");
        return 2;
    }
    secp521r1_context_set_illegal_callback(ctx, ill_cb, NULL);

    b = align256(m1);
    keys = (secp521r1_pubkey *)(void *)align256(m2);

    memset(op, 0xab, sizeof(op));
    memset(sk0, 0, sizeof(sk0)); sk0[65] = 7;
    memset(sk1, 0, sizeof(sk1)); sk1[65] = 5;
    memset(scan_sk, 0, sizeof(scan_sk)); scan_sk[65] = 11;
    memset(spend_sk, 0, sizeof(spend_sk)); spend_sk[65] = 13;

    ok &= secp521r1_ec_pubkey_create(ctx, &keys[0], sk0);
    ok &= secp521r1_ec_pubkey_create(ctx, &keys[1], sk1);
    ok &= secp521r1_ec_pubkey_create(ctx, &scan_pk, scan_sk);
    ok &= secp521r1_ec_pubkey_create(ctx, &spend_pk, spend_sk);

    /* Disjoint reference summaries for keys[1] (intended) and keys[0] (decoy). */
    one[0] = &keys[1];
    ok &= secp521r1_silentpayments_recipient_prevouts_summary_create(ctx, &want, op, one, 1);
    one[0] = &keys[0];
    ok &= secp521r1_silentpayments_recipient_prevouts_summary_create(ctx, &decoy, op, one, 1);

    /* Shared heap allocation: pubkeys at +208 (8-byte aligned), ps at +6.
     * sizeof(PS) == 203 covers bytes 6..208, clearing only byte 208 (low byte
     * of pubkeys[0]). Since keys is 256-aligned and sizeof(secp521r1_pubkey) == 132 (0x84),
     * &keys[1] has low byte 0x84 and clearing it yields &keys[0] (low byte 0x00).
     */
    pubkeys = (const secp521r1_pubkey **)(void *)(b + 208);
    ps = (PS *)(void *)(b + 6);
    pubkeys[0] = &keys[1];

    printf("sizeof_pubkey=%lu sizeof_ps=%lu low_keys0=0x%02x low_keys1=0x%02x\n",
           (unsigned long)sizeof(secp521r1_pubkey),
           (unsigned long)sizeof(PS),
           (unsigned)((size_t)&keys[0] & 0xffu),
           (unsigned)((size_t)&keys[1] & 0xffu));

    r_alias = secp521r1_silentpayments_recipient_prevouts_summary_create(ctx, ps, op, pubkeys, 1);

    /* Downstream end-to-end check: sender pays using intended key sk1 (keys[1]). */
    recip_val.scan_pubkey = scan_pk;
    recip_val.spend_pubkey = spend_pk;
    recip_val.index = 0;
    recips[0] = &recip_val;
    gen_outs[0] = &gen_out_val;
    sender_sks[0] = sk1;
    r_send = secp521r1_silentpayments_sender_create_outputs(
        ctx, gen_outs, recips, 1, op, NULL, 0, sender_sks, 1);

    tx_outs[0] = &gen_out_val;
    found_want[0] = &found_want_val;
    found_alias[0] = &found_alias_val;
    r_scan_want = secp521r1_silentpayments_recipient_scan_outputs(
        ctx, found_want, &nf_want, tx_outs, 1, scan_sk, &want, &spend_pk, NULL, NULL);
    r_scan_alias = secp521r1_silentpayments_recipient_scan_outputs(
        ctx, found_alias, &nf_alias, tx_outs, 1, scan_sk, ps, &spend_pk, NULL, NULL);

    printf("controls=%d ret_alias=%d cb=%d equals_keys1=%d equals_keys0=%d\n",
           ok, r_alias, g_illegal_cb,
           memcmp(ps, &want, sizeof(want)) == 0,
           memcmp(ps, &decoy, sizeof(decoy)) == 0);
    printf("sender=%d scan_want=(ret=%d,nf=%u) scan_alias=(ret=%d,nf=%u)\n",
           r_send, r_scan_want, (unsigned)nf_want, r_scan_alias, (unsigned)nf_alias);
    print_hex("want_head16", want.data, 16);
    print_hex("alias_head16", ps->data, 16);
    print_hex("want_hash16", want.data + 137, 16);
    print_hex("alias_hash16", ps->data + 137, 16);

    ok = ok && r_alias == 1 && g_illegal_cb == 0
         && memcmp(ps, &want, sizeof(want)) != 0
         && memcmp(ps, &decoy, sizeof(decoy)) == 0
         && r_send == 1
         && r_scan_want == 1 && nf_want == 1
         && r_scan_alias == 1 && nf_alias == 0;

    secp521r1_context_destroy(ctx);
    free(m1);
    free(m2);
    return ok ? 0 : 1;
}
