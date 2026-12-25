/* Check: on every return-0 path of secp521r1_silentpayments_recipient_scan_outputs
 * that can be reached before the scan loop, what is in *n_found_outputs and in
 * found_outputs afterwards, and is anything derived from the scan key left on
 * the stack?  The header says found_outputs is "Zeroed on failure".
 * Each call runs on a separate pattern-filled stack that is searched afterwards.
 * Test keys only. MIT licence. */
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ucontext.h>
#include "secp521r1.c"

#define NOUT 3
#define STK (512 * 1024)
static unsigned char *stk;
static ucontext_t ctx_main, ctx_job;
static secp521r1_context *ctx;
static int illegal_calls;
static void count_illegal(const char *msg, void *data) { (void)msg; (void)data; illegal_calls++; }

/* arguments of the call under test */
static secp521r1_silentpayments_found_output fo[NOUT], *fo_ptrs[NOUT], **a_found;
static uint32_t n_found, *a_n_found;
static secp521r1_pubkey outs[NOUT], bad_pk; static const secp521r1_pubkey *out_ptrs[NOUT], * const *a_tx;
static size_t a_n;
static unsigned char scan_key[66]; static const unsigned char *a_scan;
static secp521r1_silentpayments_prevouts_summary summary, *a_sum;
static secp521r1_pubkey spend_pk; static const secp521r1_pubkey *a_spend;
static secp521r1_silentpayments_label_lookup a_lookup; static const void *a_lctx;
static int g_ret;

static void job(void) {
    g_ret = secp521r1_silentpayments_recipient_scan_outputs(ctx, a_found, a_n_found, a_tx, a_n, a_scan, a_sum, a_spend, a_lookup, a_lctx);
    swapcontext(&ctx_job, &ctx_main);
}
static size_t count_hits(const void *needle, size_t n) {
    size_t hits = 0; unsigned char *p = stk, *end = stk + STK;
    while ((p = memmem(p, (size_t)(end - p), needle, n)) != NULL) { hits++; p++; }
    return hits;
}
static void reset_args(void) {
    int i;
    for (i = 0; i < NOUT; i++) { memset(&fo[i], 0xAA, sizeof(fo[i])); fo_ptrs[i] = &fo[i]; out_ptrs[i] = &outs[i]; }
    a_found = fo_ptrs; n_found = 0xDEADBEEFu; a_n_found = &n_found; a_tx = out_ptrs; a_n = NOUT;
    a_scan = scan_key; a_sum = &summary; a_spend = &spend_pk; a_lookup = NULL; a_lctx = NULL;
}
static int n_cases = 0, n_not_zeroed = 0, n_stale = 0, n_keywords = 0;
static void run_case(const char *name, int documented_failure) {
    int i, j, zeroed = 0, untouched = 0, mixed = 0, passed = 0; size_t w, kw = 0; p521_scalar sk; int o;
    memset(stk, 0x5A, STK);
    getcontext(&ctx_job);
    ctx_job.uc_stack.ss_sp = stk; ctx_job.uc_stack.ss_size = STK; ctx_job.uc_link = &ctx_main;
    makecontext(&ctx_job, job, 0);
    illegal_calls = 0;
    swapcontext(&ctx_main, &ctx_job);
    /* only entries that were actually handed to the function are counted */
    for (i = 0; i < NOUT; i++) {
        int z = 1, u = 1; const unsigned char *p = (const unsigned char *)&fo[i];
        if (a_found == NULL || (size_t)i >= a_n || a_found[i] == NULL) continue;
        passed++;
        for (j = 0; j < (int)sizeof(fo[i]); j++) { z &= (p[j] == 0); u &= (p[j] == 0xAA); }
        zeroed += z; untouched += u; mixed += (!z && !u);
    }
    p521_scalar_set_b66(&sk, scan_key, &o);
    for (w = 0; w < sizeof(sk.d) / sizeof(sk.d[0]); w++) if (sk.d[w] > 0xffff) kw += count_hits(&sk.d[w], sizeof(sk.d[w])) > 0;
    printf("%-44s ret=%d illegal=%d n_found=%-10s found_outputs passed %d: zeroed %d, untouched %d, other %d; scan key words on stack %lu%s\n",
           name, g_ret, illegal_calls, a_n_found == NULL ? "(not passed)" : (n_found == 0 ? "0" : "STALE"),
           passed, zeroed, untouched, mixed, (unsigned long)kw, (g_ret == 0 && zeroed != passed && documented_failure) ? "   <-- not zeroed" : "");
    n_cases++; n_not_zeroed += (g_ret == 0 && zeroed != passed); n_stale += (g_ret == 0 && a_n_found != NULL && n_found != 0); n_keywords += (kw != 0);
    reset_args();
}

int main(void) {
    unsigned char sk_in[66] = {0}, sk_spend[66] = {0}, outpoint[36] = {1}, n66[66];
    secp521r1_pubkey in_pk; const secp521r1_pubkey *in_ptrs[1];
    secp521r1_silentpayments_prevouts_summary good;
    p521_scalar s; int i;

    stk = malloc(STK);
    ctx = secp521r1_context_create(SECP521R1_CONTEXT_NONE);
    secp521r1_context_set_illegal_callback(ctx, count_illegal, NULL);
    { p521_scalar one; p521_scalar_set_int(&one, 1); p521_scalar_negate(&s, &one); p521_scalar_get_b66(n66, &s);
      for (i = 65; i >= 0; i--) { if (++n66[i]) break; } }

    for (i = 0; i < 66; i++) scan_key[i] = (unsigned char)(0x11 + 3 * i); scan_key[0] = 0;
    sk_in[65] = 7; sk_spend[65] = 11;
    if (!secp521r1_ec_pubkey_create(ctx, &in_pk, sk_in) || !secp521r1_ec_pubkey_create(ctx, &spend_pk, sk_spend)) return 1;
    for (i = 0; i < NOUT; i++) { unsigned char k[66] = {0}; k[65] = (unsigned char)(21 + i); if (!secp521r1_ec_pubkey_create(ctx, &outs[i], k)) return 1; }
    in_ptrs[0] = &in_pk;
    if (!secp521r1_silentpayments_recipient_prevouts_summary_create(ctx, &good, outpoint, in_ptrs, 1)) return 1;
    summary = good; memset(&bad_pk, 0, sizeof(bad_pk));
    reset_args();

    printf("== control\n");
    run_case("valid arguments, no output is ours", 0);

    printf("== invalid data (no illegal-argument callback expected)\n");
    summary.data[0] ^= 1;                    run_case("summary: wrong magic", 1); summary = good;
    summary.data[4] = 1;                     run_case("summary: reserved byte set", 1); summary = good;
    memset(&summary.data[5], 0xff, 66);      run_case("summary: x coordinate >= p", 1); summary = good;
    summary.data[5 + 131] ^= 1;              run_case("summary: point not on the curve", 1); summary = good;
    memset(&summary.data[5 + 66], 0, 66);    run_case("summary: y coordinate zero", 1); summary = good;
    memset(&summary.data[5 + 132], 0, 66);   run_case("summary: input hash zero", 1); summary = good;
    memcpy(&summary.data[5 + 132], n66, 66); run_case("summary: input hash equal to n", 1); summary = good;
    summary.data[5 + 132] |= 0x80;           run_case("summary: input hash with bit 527 set", 1); summary = good;
    { unsigned char keep[66]; memcpy(keep, scan_key, 66);
      memset(scan_key, 0, 66);               run_case("scan key zero", 1); memcpy(scan_key, keep, 66);
      memcpy(scan_key, n66, 66);             run_case("scan key equal to n", 1); memcpy(scan_key, keep, 66); }
    a_n = 0;                                 run_case("n_tx_outputs == 0", 1);

    printf("== illegal arguments (callback returns; header: 0 on invalid arguments, found_outputs zeroed on failure)\n");
    a_n_found = NULL;                        run_case("n_found_outputs == NULL", 1);
    a_found = NULL;                          run_case("found_outputs == NULL", 1);
    a_tx = NULL;                             run_case("tx_outputs == NULL", 1);
    fo_ptrs[0] = NULL;                       run_case("found_outputs[0] == NULL", 1);
    fo_ptrs[1] = NULL;                       run_case("found_outputs[1] == NULL", 1);
    fo_ptrs[2] = NULL;                       run_case("found_outputs[2] == NULL", 1);
    out_ptrs[1] = NULL;                      run_case("tx_outputs[1] == NULL", 1);
    out_ptrs[1] = &bad_pk;                   run_case("tx_outputs[1] is an all-zero key object", 1);
    a_scan = NULL;                           run_case("scan_key66 == NULL", 1);
    a_sum = NULL;                            run_case("prevouts_summary == NULL", 1);
    a_spend = NULL;                          run_case("unlabeled_spend_pubkey == NULL", 1);
    a_spend = &bad_pk;                       run_case("unlabeled_spend_pubkey all-zero key object", 1);
    a_lctx = &good;                          run_case("label_context set, label_lookup NULL", 1);

    printf("cases: %d; return 0 with found_outputs not all zeroed: %d; return 0 with *n_found_outputs not 0: %d; cases with scan key words on the stack: %d\n",
           n_cases, n_not_zeroed, n_stale, n_keywords);
    return 0;
}
