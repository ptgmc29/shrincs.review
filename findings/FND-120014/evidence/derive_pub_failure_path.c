/* Check: what does secp521r1_hd_derive_pub leave behind when the child point
 * is the point at infinity (the failing branch at hd/main_impl.h L239-243)?
 * That branch needs tweak == -d mod n, which cannot be found by search, so the
 * first 66 bytes of the 130-byte derivation stream are replaced after hashing
 * by a wrapper around p521_shake256_v4_finish. The module source is unmodified.
 * The call runs on a separate, pattern-filled stack which is searched afterwards.
 * Test keys only. MIT licence. */
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ucontext.h>
#include "util.h"
#include "shake256_impl.h"
static int inject_on = 0;
static unsigned char inject[66];
static unsigned char seen_stream[130]; /* static storage: not on the searched stack */
static int seen_n = 0;
static void wrapped_finish(p521_shake256 *st, unsigned char *out, size_t out_len) {
    p521_shake256_v4_finish(st, out, out_len);
    if (out_len == 130) {
        if (inject_on) memcpy(out, inject, 66);
        memcpy(seen_stream, out, 130); seen_n++;
    }
}
#define p521_shake256_v4_finish wrapped_finish
#include "secp521r1.c"

#define STK (512 * 1024)
static unsigned char *stk;
static ucontext_t ctx_main, ctx_job;
static secp521r1_context *ctx;
static secp521r1_hd_xpub g_parent, g_child;
static unsigned int g_index;
static int g_ret, g_job;
static unsigned char g_keyid[32];
static secp521r1_pubkey g_pk;

static void job(void) {
    if (g_job == 0) g_ret = secp521r1_hd_derive_pub(ctx, &g_child, &g_parent, g_index);
    swapcontext(&ctx_job, &ctx_main);
}
static void run_job(int which) {
    memset(stk, 0x5A, STK);
    getcontext(&ctx_job);
    ctx_job.uc_stack.ss_sp = stk; ctx_job.uc_stack.ss_size = STK; ctx_job.uc_link = &ctx_main;
    g_job = which;
    makecontext(&ctx_job, job, 0);
    swapcontext(&ctx_main, &ctx_job);
}
static size_t count_hits(const void *needle, size_t n) {
    size_t hits = 0; unsigned char *p = stk, *end = stk + STK;
    while ((p = memmem(p, (size_t)(end - p), needle, n)) != NULL) { hits++; p++; }
    return hits;
}
static size_t used_bytes(void) { size_t i; for (i = 0; i < STK && stk[i] == 0x5A; i++) {} return STK - i; }

static void be_sub(unsigned char *r, const unsigned char *a, const unsigned char *b) {
    int i, c = 0; for (i = 65; i >= 0; i--) { int s = a[i] - b[i] - c; c = s < 0; r[i] = (unsigned char)(s & 0xff); }
}

int main(void) {
    unsigned char seed[32], n66[66], d66[66], t66[66];
    secp521r1_hd_xpriv master;
    p521_scalar t_expect, d_scalar, s;
    size_t w, words_t = 0, words_d = 0, nwords = sizeof(p521_scalar) / sizeof(s.d[0]);
    int i, allzero = 1, round;

    stk = malloc(STK);
    ctx = secp521r1_context_create(SECP521R1_CONTEXT_NONE);
    { p521_scalar one; p521_scalar_set_int(&one, 1); p521_scalar_negate(&s, &one); p521_scalar_get_b66(n66, &s);
      for (i = 65; i >= 0; i--) { if (++n66[i]) break; } } /* n = (n-1) + 1 */

    for (round = 0; round < 2; round++) {
        memset(seed, 0x42 + round, 32);
        if (!secp521r1_hd_master(ctx, &master, seed, 32)) return 1;
        if (!secp521r1_hd_xpub_from_xpriv(ctx, &g_parent, &master)) return 1;
        if (!secp521r1_hd_xpub_pubkey(ctx, &g_pk, &g_parent)) return 1;
        if (!secp521r1_hd_key_id(ctx, g_keyid, &g_pk)) return 1;
        memcpy(d66, master.data + 80, 66);
        g_index = 5;

        printf("--- parent %d, index %u\n", round + 1, g_index);
        /* (a) ordinary successful call, for comparison */
        inject_on = 0; memset(&g_child, 0xAA, sizeof(g_child));
        run_job(0);
        printf("ordinary call: return %d, stack used %lu bytes\n", g_ret, (unsigned long)used_bytes());
        { unsigned char wide[66]; memcpy(wide, seen_stream, 66); p521_scalar_set_b66_wide(&t_expect, wide); }
        printf("  stream bytes 0..65 on the stack: %lu; stream bytes 20..35: %lu; whole tweak scalar t (%lu bytes): %lu\n",
               (unsigned long)count_hits(seen_stream, 66), (unsigned long)count_hits(seen_stream + 20, 16), (unsigned long)sizeof(p521_scalar), (unsigned long)count_hits(&t_expect, sizeof(t_expect)));
        printf("  child chain code (64 bytes) on the stack: %lu; child key bytes (66): %lu; first 4 bytes of key id + index: %lu\n",
               (unsigned long)count_hits(g_child.data + 16, 64), (unsigned long)count_hits(g_child.data + 80, 66), (unsigned long)count_hits(g_child.data + 8, 8));

        /* (b) the failing branch: stream[0..65] := n - d, so that pk + t*G is the point at infinity */
        be_sub(t66, n66, d66); memcpy(inject, t66, 66); inject_on = 1; seen_n = 0;
        memset(&g_child, 0xAA, sizeof(g_child));
        run_job(0);
        inject_on = 0;
        allzero = 1; for (i = 0; i < 146; i++) allzero &= (g_child.data[i] == 0);
        { unsigned char wide[66]; memcpy(wide, t66, 66); p521_scalar_set_b66_wide(&t_expect, wide); }
        { int o; p521_scalar_set_b66(&d_scalar, d66, &o); }
        words_t = 0; words_d = 0;
        for (w = 0; w < nwords; w++) {
            if (t_expect.d[w] > 0xffff) words_t += count_hits(&t_expect.d[w], sizeof(t_expect.d[w])) > 0;
            if (d_scalar.d[w] > 0xffff) words_d += count_hits(&d_scalar.d[w], sizeof(d_scalar.d[w])) > 0;
        }
        printf("failing branch (tweak = n - d): return %d, wrapper calls %d, child all-zero: %s, stack used %lu bytes\n",
               g_ret, seen_n, allzero ? "yes" : "NO", (unsigned long)used_bytes());
        printf("  stream bytes 0..65 (the tweak as bytes) on the stack: %lu; stream bytes 66..129 (would-be chain code): %lu; any 16 bytes of the stream: %lu\n",
               (unsigned long)count_hits(seen_stream, 66), (unsigned long)count_hits(seen_stream + 66, 64), (unsigned long)(count_hits(seen_stream + 20, 16) + count_hits(seen_stream + 90, 16)));
        printf("  whole tweak scalar t (%lu bytes) on the stack: %lu; words of t found: %lu of %lu; words of the parent secret key d found: %lu of %lu\n",
               (unsigned long)sizeof(p521_scalar), (unsigned long)count_hits(&t_expect, sizeof(t_expect)), (unsigned long)words_t, (unsigned long)nwords, (unsigned long)words_d, (unsigned long)nwords);
        printf("  key id (32 bytes) on the stack: %lu; parent key bytes 1..65: %lu\n",
               (unsigned long)count_hits(g_keyid, 32), (unsigned long)count_hits(g_parent.data + 81, 65));
        { /* is t really -d ?  t + d == 0 */
            p521_scalar z; p521_scalar_add(&z, &t_expect, &d_scalar);
            printf("  check: t + d == 0 mod n: %s\n", p521_scalar_is_zero(&z) ? "yes" : "NO");
        }
    }
    return 0;
}
