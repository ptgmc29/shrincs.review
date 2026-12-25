/* Check: secp521r1_silentpayments_recipient_scan_outputs with an empty list,
 * with malformed tx_outputs entries, and with valid entries that are stored
 * inside the found_outputs objects (tx_outputs[i] == &found_outputs[i]->output).
 * Outputs are created with the library's own sender function. Test keys only.
 * MIT licence. */
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>
#include "secp521r1.c"

#define N 3
static int illegal_calls;
static void count_illegal(const char *msg, void *data) { (void)msg; (void)data; illegal_calls++; }

static secp521r1_context *ctx;
static secp521r1_pubkey outs[N], spend_pk, scan_pk, other_scan, other_spend;
static unsigned char scan_key[66], spend_key[66];
static secp521r1_silentpayments_prevouts_summary summary;

static int is_zero(const void *p, size_t n) { const unsigned char *b = p; size_t i; for (i = 0; i < n; i++) if (b[i]) return 0; return 1; }

static void setup(void) {
    unsigned char sk_in[66] = {0}, osk[66] = {0}, outpoint[36] = {9};
    secp521r1_silentpayments_recipient rec[N]; const secp521r1_silentpayments_recipient *rp[N];
    secp521r1_pubkey *gp[N]; const unsigned char *seckeys[1]; secp521r1_pubkey in_pk; const secp521r1_pubkey *in_ptrs[1];
    int i;
    memset(scan_key, 0, 66); memset(spend_key, 0, 66);
    scan_key[65] = 31; spend_key[65] = 37; sk_in[65] = 7;
    if (!secp521r1_ec_pubkey_create(ctx, &scan_pk, scan_key) || !secp521r1_ec_pubkey_create(ctx, &spend_pk, spend_key)) exit(1);
    osk[65] = 41; if (!secp521r1_ec_pubkey_create(ctx, &other_scan, osk)) exit(1);
    osk[65] = 43; if (!secp521r1_ec_pubkey_create(ctx, &other_spend, osk)) exit(1);
    /* outputs 0 and 2 pay the recipient under test, output 1 pays someone else */
    rec[0].scan_pubkey = scan_pk; rec[0].spend_pubkey = spend_pk;
    rec[1].scan_pubkey = other_scan; rec[1].spend_pubkey = other_spend;
    rec[2].scan_pubkey = scan_pk; rec[2].spend_pubkey = spend_pk;
    for (i = 0; i < N; i++) { rec[i].index = (size_t)i; rp[i] = &rec[i]; gp[i] = &outs[i]; }
    seckeys[0] = sk_in;
    if (!secp521r1_silentpayments_sender_create_outputs(ctx, gp, rp, N, outpoint, NULL, 0, seckeys, 1)) exit(1);
    if (!secp521r1_ec_pubkey_create(ctx, &in_pk, sk_in)) exit(1);
    in_ptrs[0] = &in_pk;
    if (!secp521r1_silentpayments_recipient_prevouts_summary_create(ctx, &summary, outpoint, in_ptrs, 1)) exit(1);
}

static void report(const char *name, int ret, uint32_t nf, const secp521r1_silentpayments_found_output *fo, const char *extra) {
    printf("%-58s return %d, callback calls %d, n_found %u, found entries all-zero: %d%d%d%s\n", name, ret, illegal_calls, (unsigned)nf,
           is_zero(&fo[0], sizeof(fo[0])), is_zero(&fo[1], sizeof(fo[1])), is_zero(&fo[2], sizeof(fo[2])), extra);
}

int main(void) {
    secp521r1_silentpayments_found_output fo[N], *fp[N];
    const secp521r1_pubkey *tp[N];
    secp521r1_pubkey bad;
    uint32_t nf;
    int ret, i;
    char extra[160];

    ctx = secp521r1_context_create(SECP521R1_CONTEXT_NONE);
    setup();
    secp521r1_context_set_illegal_callback(ctx, count_illegal, NULL);
    for (i = 0; i < N; i++) fp[i] = &fo[i];

    printf("== 1. separate storage (control)\n");
    for (i = 0; i < N; i++) { memset(&fo[i], 0xAA, sizeof(fo[i])); tp[i] = &outs[i]; }
    nf = 99; illegal_calls = 0;
    ret = secp521r1_silentpayments_recipient_scan_outputs(ctx, fp, &nf, tp, N, scan_key, &summary, &spend_pk, NULL, NULL);
    snprintf(extra, sizeof(extra), "; found keys equal outputs 0 and 2: %d", ret == 1 && nf == 2 && !memcmp(&fo[0].output, &outs[0], 132) && !memcmp(&fo[1].output, &outs[2], 132));
    report("three outputs, two of them ours", ret, nf, fo, extra);

    printf("== 2. empty list\n");
    for (i = 0; i < N; i++) memset(&fo[i], 0xAA, sizeof(fo[i]));
    nf = 99; illegal_calls = 0;
    ret = secp521r1_silentpayments_recipient_scan_outputs(ctx, NULL, &nf, NULL, 0, scan_key, &summary, &spend_pk, NULL, NULL);
    printf("%-58s return %d, callback calls %d, n_found %u\n", "n_tx_outputs == 0, both arrays NULL", ret, illegal_calls, (unsigned)nf);

    printf("== 3. malformed entries in separate storage\n");
    {
        static const char *names[5] = { "tx_outputs[1] == NULL", "tx_outputs[1] all-zero object", "tx_outputs[1] with x >= p", "tx_outputs[1] not on the curve", "tx_outputs[1] with y == 0" };
        int c;
        for (c = 0; c < 5; c++) {
            for (i = 0; i < N; i++) { memset(&fo[i], 0xAA, sizeof(fo[i])); tp[i] = &outs[i]; }
            bad = outs[1];
            if (c == 0) tp[1] = NULL; else tp[1] = &bad;
            if (c == 1) memset(&bad, 0, sizeof(bad));
            if (c == 2) memset(bad.data, 0xff, 66);
            if (c == 3) bad.data[131] ^= 1;
            if (c == 4) memset(bad.data + 66, 0, 66);
            nf = 99; illegal_calls = 0;
            ret = secp521r1_silentpayments_recipient_scan_outputs(ctx, fp, &nf, tp, N, scan_key, &summary, &spend_pk, NULL, NULL);
            report(names[c], ret, nf, fo, "");
        }
    }

    printf("== 4. valid keys stored inside the found_outputs objects\n");
    for (i = 0; i < N; i++) { memset(&fo[i], 0xAA, sizeof(fo[i])); fo[i].output = outs[i]; tp[i] = &fo[i].output; }
    nf = 99; illegal_calls = 0;
    ret = secp521r1_silentpayments_recipient_scan_outputs(ctx, fp, &nf, tp, N, scan_key, &summary, &spend_pk, NULL, NULL);
    snprintf(extra, sizeof(extra), "; caller's keys still intact: %d%d%d", !memcmp(tp[0], &outs[0], 132), !memcmp(tp[1], &outs[1], 132), !memcmp(tp[2], &outs[2], 132));
    report("tx_outputs[i] == &found_outputs[i]->output, all i", ret, nf, fo, extra);

    for (i = 0; i < N; i++) { memset(&fo[i], 0xAA, sizeof(fo[i])); tp[i] = &outs[i]; }
    fo[2].output = outs[1]; tp[1] = &fo[2].output;
    nf = 99; illegal_calls = 0;
    ret = secp521r1_silentpayments_recipient_scan_outputs(ctx, fp, &nf, tp, N, scan_key, &summary, &spend_pk, NULL, NULL);
    snprintf(extra, sizeof(extra), "; that key still intact: %d", !memcmp(tp[1], &outs[1], 132));
    report("only tx_outputs[1] == &found_outputs[2]->output", ret, nf, fo, extra);

    for (i = 0; i < N; i++) { memset(&fo[i], 0xAA, sizeof(fo[i])); tp[i] = &outs[i]; }
    fo[0].output = spend_pk;
    nf = 99; illegal_calls = 0;
    ret = secp521r1_silentpayments_recipient_scan_outputs(ctx, fp, &nf, tp, N, scan_key, &summary, &fo[0].output, NULL, NULL);
    snprintf(extra, sizeof(extra), "; spend key still intact: %d", !memcmp(&fo[0].output, &spend_pk, 132));
    report("unlabeled_spend_pubkey == &found_outputs[0]->output", ret, nf, fo, extra);

    printf("== 5. the layout of part 4 with the default illegal-argument callback (child process)\n");
    fflush(stdout);
    {
        pid_t pid = fork();
        if (pid == 0) {
            secp521r1_context *c2 = secp521r1_context_create(SECP521R1_CONTEXT_NONE);
            fclose(stderr);
            for (i = 0; i < N; i++) { fo[i].output = outs[i]; tp[i] = &fo[i].output; }
            ret = secp521r1_silentpayments_recipient_scan_outputs(c2, fp, &nf, tp, N, scan_key, &summary, &spend_pk, NULL, NULL);
            _exit(ret ? 10 : 11);
        } else {
            int st = 0; waitpid(pid, &st, 0);
            if (WIFSIGNALED(st)) printf("child terminated by signal %d (%s)\n", WTERMSIG(st), WTERMSIG(st) == SIGABRT ? "SIGABRT" : "other");
            else printf("child exited with status %d\n", WEXITSTATUS(st));
        }
    }
    return 0;
}
