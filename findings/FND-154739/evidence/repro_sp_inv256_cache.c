#include <stdio.h>
#include <stdint.h>
#include <string.h>
#define P521_FORCE_32BIT 1
#define ENABLE_MODULE_EXTRAKEYS 1
#define ENABLE_MODULE_SILENTPAYMENTS 1
#include "p521/src/secp521r1.c"

/* Replay p521_modinv32_var's exact divsteps_30_var loop on a signed30 input to count
 * p521_modinv32_inv256[(f >> 1) & 127] lookups and 64-byte cache-line (CL0: 0..63, CL1: 64..127) accesses. */
typedef struct {
    size_t total_lookups;
    size_t cl0_hits;
    size_t cl1_hits;
    uint64_t cl_trace_64; /* first 64 cache-line decisions (bit k = (idx_k >= 64)) */
    size_t outer_iters;
} inv256_stats;

static void trace_modinv32_var(const p521_fe *z_in, inv256_stats *st) {
    memset(st, 0, sizeof(*st));
    p521_fe tmp = *z_in;
    p521_modinv32_signed30 s;
    p521_fe_normalize_var(&tmp);
    p521_fe_to_signed30(&s, &tmp);

    const p521_modinv32_modinfo *modinfo = &p521_const_modinfo_fe;
    p521_modinv32_signed30 d = {{0}}, e = {{1}}, f = modinfo->modulus, g = s;
    int len = P521_MODINV32_LIMBS;
    int32_t eta = -1;

    while (1) {
        p521_modinv32_trans2x2 t;
        /* Instrument exact p521_modinv32_divsteps_30_var loop (modinv32_impl.h:185-224) */
        uint32_t u = 1, v = 0, q = 0, r = 1;
        uint32_t f0 = (uint32_t)f.v[0], g0 = (uint32_t)g.v[0];
        int i = 30;
        st->outer_iters++;
        for (;;) {
            int zeros = secp256k1_ctz32_var(g0 | (UINT32_MAX << i));
            g0 >>= zeros; u <<= zeros; v <<= zeros; eta -= zeros; i -= zeros;
            if (i == 0) break;
            if (eta < 0) {
                uint32_t sw;
                eta = -eta;
                sw = f0; f0 = g0; g0 = -sw;
                sw = u; u = q; q = -sw;
                sw = v; v = r; r = -sw;
            }
            int limit = ((int)eta + 1) > i ? i : ((int)eta + 1);
            uint32_t m = (UINT32_MAX >> (32 - limit)) & 255U;
            unsigned idx = (f0 >> 1) & 127U;
            int cl = (idx >= 64U) ? 1 : 0;
            if (st->total_lookups < 64) {
                st->cl_trace_64 |= ((uint64_t)cl << st->total_lookups);
            }
            st->total_lookups++;
            if (cl) st->cl1_hits++; else st->cl0_hits++;
            uint16_t w = (uint16_t)((g0 * p521_modinv32_inv256[idx]) & m);
            g0 += f0 * w; q += u * w; r += v * w;
        }
        t.u = (int32_t)u; t.v = (int32_t)v; t.q = (int32_t)q; t.r = (int32_t)r;
        p521_modinv32_update_de_30(&d, &e, &t, modinfo);
        p521_modinv32_update_fg_30_var(len, &f, &g, &t);
        int32_t fn = f.v[len - 1], gn = g.v[len - 1];
        int32_t cond = ((int32_t)len - 2) >> 31;
        cond |= fn ^ (fn >> 31);
        cond |= gn ^ (gn >> 31);
        if (cond == 0) {
            f.v[len - 2] |= (uint32_t)fn << 30;
            g.v[len - 2] |= (uint32_t)gn << 30;
            --len;
        }
        int g_zero = 1;
        for (int j = 0; j < len; j++) if (g.v[j] != 0) { g_zero = 0; break; }
        if (g_zero) break;
    }
}

static void run_scan_trace(const char *label, const secp521r1_context *ctx,
                           const unsigned char scan_key[66],
                           const secp521r1_silentpayments_prevouts_summary *summary,
                           const secp521r1_pubkey *spend_pk,
                           const secp521r1_pubkey *tx_pk1, const secp521r1_pubkey *tx_pk2) {
    p521_ge prev_ge, spend_ge, tx_ge[2], unlabeled_ge, unlabeled_neg_ge;
    p521_gej spend_gej, tweak_gej, cand_gej[2], tx_gej[2];
    p521_scalar scan_sc, ih_sc, tk_sc, one_sc;
    unsigned char shared66[66];
    int ov = 0;

    p521_scalar_set_b66(&scan_sc, scan_key, &ov);
    p521_scalar_set_int(&one_sc, 1);
    secp521r1_pubkey_load(ctx, &spend_ge, spend_pk);
    secp521r1_pubkey_load(ctx, &tx_ge[0], tx_pk1);
    secp521r1_pubkey_load(ctx, &tx_ge[1], tx_pk2);
    p521_sp_ge_from_bytes_checked(&prev_ge, &summary->data[5]);
    p521_scalar_set_b66_seckey(&ih_sc, &summary->data[5 + 132]);
    p521_scalar_mul(&scan_sc, &scan_sc, &ih_sc);
    p521_sp_create_shared_secret(shared66, &prev_ge, &scan_sc);
    p521_sp_create_output_tweak(ctx, &tk_sc, shared66, 0);

    /* Path A: p521_eckey_pubkey_tweak_add(&unlabeled_output_ge, &t_k_scalar) (main_impl.h:627)
     * -> p521_ecmult(&r, &p, &one, &tk_sc) -> p521_ge_set_gej_var -> p521_fe_inv_var(&tweak_gej.z)! */
    p521_gej_set_ge(&spend_gej, &spend_ge);
    p521_ecmult(&tweak_gej, &spend_gej, &one_sc, &tk_sc);
    inv256_stats st_tweak;
    trace_modinv32_var(&tweak_gej.z, &st_tweak);

    /* Path B: p521_sp_check_label_batch (main_impl.h:475) -> p521_ge_set_all_gej_var -> p521_fe_inv_var(z_prod)! */
    p521_ge_set_gej_var(&unlabeled_ge, &tweak_gej);
    p521_ge_neg(&unlabeled_neg_ge, &unlabeled_ge);
    for (int i = 0; i < 2; i++) {
        p521_gej_set_ge(&tx_gej[i], &tx_ge[i]);
        p521_gej_add_ge_var(&cand_gej[i], &tx_gej[i], &unlabeled_neg_ge, NULL);
    }
    p521_fe z_prod;
    p521_fe_mul(&z_prod, &cand_gej[0].z, &cand_gej[1].z);
    inv256_stats st_batch;
    trace_modinv32_var(&z_prod, &st_batch);

    printf("[%s] Path A (tweak_add -> ge_set_gej_var): iters=%zu lookups=%zu (CL0=%zu, CL1=%zu) trace64=0x%016llx\n",
           label, st_tweak.outer_iters, st_tweak.total_lookups, st_tweak.cl0_hits, st_tweak.cl1_hits,
           (unsigned long long)st_tweak.cl_trace_64);
    printf("[%s] Path B (label_batch -> set_all_gej_var): iters=%zu lookups=%zu (CL0=%zu, CL1=%zu) trace64=0x%016llx\n",
           label, st_batch.outer_iters, st_batch.total_lookups, st_batch.cl0_hits, st_batch.cl1_hits,
           (unsigned long long)st_batch.cl_trace_64);
}

int main(void) {
    secp521r1_context *ctx = secp521r1_context_create(SECP521R1_CONTEXT_NONE);
    unsigned char scan_keyA[66], scan_keyB[66], spend_key[66], sender_sk[66], tx_sk1[66], tx_sk2[66];
    secp521r1_pubkey spend_pk, sender_pk, tx_pk1, tx_pk2;
    const secp521r1_pubkey *prevout_pks[1];
    unsigned char outpoint[36];
    secp521r1_silentpayments_prevouts_summary summary;

    memset(scan_keyA, 0x11, 66); scan_keyA[0] = 0;
    memcpy(scan_keyB, scan_keyA, 66);
    scan_keyB[65] ^= 0x01; /* Differ by ONLY 1 bit in scan_key66! */
    memset(spend_key, 0x22, 66); spend_key[0] = 0;
    memset(sender_sk, 0x33, 66); sender_sk[0] = 0;
    memset(tx_sk1, 0x44, 66); tx_sk1[0] = 0;
    memset(tx_sk2, 0x55, 66); tx_sk2[0] = 0;
    memset(outpoint, 0x77, 36);

    secp521r1_ec_pubkey_create(ctx, &spend_pk, spend_key);
    secp521r1_ec_pubkey_create(ctx, &sender_pk, sender_sk);
    secp521r1_ec_pubkey_create(ctx, &tx_pk1, tx_sk1);
    secp521r1_ec_pubkey_create(ctx, &tx_pk2, tx_sk2);
    prevout_pks[0] = &sender_pk;
    secp521r1_silentpayments_recipient_prevouts_summary_create(ctx, &summary, outpoint, prevout_pks, 1);

    printf("p521_modinv32_inv256 size=%zu bytes (2 x 64-byte cache lines: CL0=[0..63], CL1=[64..127])\n",
           sizeof(p521_modinv32_inv256));
    run_scan_trace("scan_key_A", ctx, scan_keyA, &summary, &spend_pk, &tx_pk1, &tx_pk2);
    run_scan_trace("scan_key_B (1-bit flip)", ctx, scan_keyB, &summary, &spend_pk, &tx_pk1, &tx_pk2);

    secp521r1_context_destroy(ctx);
    return 0;
}
