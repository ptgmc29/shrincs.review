/* PoC TASK-087457: secp521r1_silentpayments_sender_create_outputs output zeroing on error (libsecp521r1 5576d1da) */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "secp521r1.h"
#include "secp521r1_preallocated.h"
#include "secp521r1_extrakeys.h"
#include "secp521r1_silentpayments.h"
static void ret_cb(const char *m, void *d) { (void)d; printf("    illegal_callback returned: %s\n", m); }
static int all(const unsigned char *p, size_t n, unsigned char v) { size_t i; for (i = 0; i < n; i++) if (p[i] != v) return 0; return 1; }
static const char *st(const secp521r1_pubkey *p) { return all(p->data, sizeof p->data, 0xAA) ? "UNCHANGED(0xAA)" : all(p->data, sizeof p->data, 0) ? "zeroed" : "written"; }
static secp521r1_context *ctx;
static secp521r1_pubkey o0, o1; static secp521r1_pubkey *outs[2];
static secp521r1_silentpayments_recipient r0, r1; static const secp521r1_silentpayments_recipient *rs[2];
static unsigned char outpoint[36], sk[66]; static const unsigned char *sks[1];
static void prefill(void) { memset(&o0, 0xAA, sizeof o0); memset(&o1, 0xAA, sizeof o1); outs[0] = &o0; outs[1] = &o1; }
static void report(const char *name, int r) { printf("%-52s -> %d, out[0] %s, out[1] %s\n", name, r, st(&o0), st(&o1)); }
static void mkpub(secp521r1_pubkey *pk, unsigned char v) { unsigned char s[66]; memset(s, 0, 66); s[65] = v; if (!secp521r1_ec_pubkey_create(ctx, pk, s)) exit(1); }
int main(void) {
    const secp521r1_silentpayments_recipient **volatile nrs = NULL;
    const unsigned char *volatile nop = NULL;
    size_t n; void *buf; secp521r1_context *dc; int r;
    ctx = secp521r1_context_create(SECP521R1_CONTEXT_NONE);
    secp521r1_context_set_illegal_callback(ctx, ret_cb, NULL);
    mkpub(&r0.scan_pubkey, 11); mkpub(&r0.spend_pubkey, 12); r0.index = 0;
    mkpub(&r1.scan_pubkey, 13); mkpub(&r1.spend_pubkey, 14); r1.index = 1;
    rs[0] = &r0; rs[1] = &r1; memset(outpoint, 0x5a, 36); memset(sk, 0, 66); sk[65] = 99; sks[0] = sk;

    prefill(); r = secp521r1_silentpayments_sender_create_outputs(ctx, outs, rs, 2, outpoint, NULL, 0, sks, 1);
    report("valid call (control)", r);
    prefill(); r = secp521r1_silentpayments_sender_create_outputs(ctx, outs, nrs, 2, outpoint, NULL, 0, sks, 1);
    report("recipients = NULL (L179)", r);
    prefill(); outs[0] = NULL; r = secp521r1_silentpayments_sender_create_outputs(ctx, outs, rs, 2, outpoint, NULL, 0, sks, 1);
    report("generated_outputs[0] = NULL (L182)", r);
    prefill(); outs[1] = NULL; r = secp521r1_silentpayments_sender_create_outputs(ctx, outs, rs, 2, outpoint, NULL, 0, sks, 1);
    report("generated_outputs[1] = NULL (L182)", r);
    prefill(); r = secp521r1_silentpayments_sender_create_outputs(ctx, outs, rs, 2, nop, NULL, 0, sks, 1);
    report("outpoint = NULL (L185, after zeroing loop)", r);
    prefill(); r = secp521r1_silentpayments_sender_create_outputs(ctx, outs, rs, 2, outpoint, NULL, 0, sks, 0);
    report("n_seckeys = n_keypairs = 0 (L186)", r);
    prefill(); sk[0] = 0x01; memset(sk + 1, 0xff, 65); r = secp521r1_silentpayments_sender_create_outputs(ctx, outs, rs, 2, outpoint, NULL, 0, sks, 1);
    report("seckey >= n (non-ARG_CHECK error)", r); memset(sk, 0, 66); sk[65] = 99;
    n = secp521r1_context_preallocated_size(SECP521R1_CONTEXT_NONE); buf = malloc(n);
    dc = secp521r1_context_preallocated_create(buf, SECP521R1_CONTEXT_NONE);
    secp521r1_context_set_illegal_callback(dc, ret_cb, NULL); secp521r1_context_preallocated_destroy(dc);
    prefill(); r = secp521r1_silentpayments_sender_create_outputs(dc, outs, rs, 2, outpoint, NULL, 0, sks, 1);
    report("unbuilt context (L177)", r);
    free(buf); secp521r1_context_destroy(ctx);
    return 0;
}
