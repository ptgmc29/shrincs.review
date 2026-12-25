/* Stack-residue probe for p521_fe_impl_normalize (21x25 backend) at
 * rbitcoin-org/libsecp521r1 5576d1da62415864b2046e0e208ad63f89d95258.
 * Written for TASK-101013. Runs the routine on a separate, pattern-filled
 * stack (ucontext), with input and output in static storage, then searches
 * that stack for 4-byte copies of
 *   (a) the 21 limbs of the normalised result (the contents of t[] at L66),
 *   (b) the 21 limbs of the input (t[] at L44),
 *   (c) the AND mask m (L52) and, for the x=1 case, nothing (x is one bit).
 * Inputs are built so that m is a distinctive value: every low limb has the
 * bits of KMASK set, so m == KMASK | (AND of the random parts).
 * Only pieces >= 2^16 are searched (25-bit limbs never match the 0xA5 fill).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <ucontext.h>

#include "field_impl.h"

#define STK (256 * 1024)
#define KMASK 0x0153A6Cu /* < 2^25, three nonzero bytes */

static unsigned char stack_mem[STK];
static ucontext_t main_ctx, work_ctx;
static p521_fe g_in, g_out;

static void work(void) {
    g_out = g_in;
#ifndef NO_NORM
    p521_fe_impl_normalize(&g_out);
#endif
}

static uint64_t rs = 0x9E3779B97F4A7C15ull;
static uint32_t rnd(void) {
    rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17;
    return (uint32_t)(rs >> 11);
}

static int count_hits(uint32_t v) {
    size_t i; int n = 0;
    unsigned char b[4];
    if (v < 0x10000u) return 0;
    memcpy(b, &v, 4);
    for (i = 0; i + 4 <= STK; i += 4) if (memcmp(stack_mem + i, b, 4) == 0) n++;
    return n;
}

int main(int argc, char **argv) {
    int iters = argc > 1 ? atoi(argv[1]) : 8;
    int it, i;
    int res_found = 0, res_total = 0, in_found = 0, in_total = 0, m_found = 0, m_total = 0;
    int bad = 0, der_found = 0, der_total = 0;
    for (it = 0; it < iters; it++) {
        uint32_t m_ref = P521_FE_M, x_case = (uint32_t)(it & 1);
        memset(&g_in, 0, sizeof(g_in));
        for (i = 0; i < 20; i++) {
            g_in.n[i] = (rnd() & P521_FE_M) | KMASK;
            if (x_case) g_in.n[i] = (rnd() & 0xFFFFFFu) * 2u + 0x2000000u + KMASK; /* magnitude > 1 */
        }
        g_in.n[20] = rnd() & P521_FE_TOPM;
#ifdef VERIFY
        g_in.magnitude = 8; g_in.normalized = 0;
#endif
        memset(stack_mem, 0xA5, STK);
        getcontext(&work_ctx);
        work_ctx.uc_stack.ss_sp = stack_mem;
        work_ctx.uc_stack.ss_size = STK;
        work_ctx.uc_link = &main_ctx;
        makecontext(&work_ctx, work, 0);
        swapcontext(&main_ctx, &work_ctx);

        /* reference: recompute m exactly as L48-53 do */
        {
            uint32_t t[21], x; int k;
            for (k = 0; k < 21; k++) t[k] = g_in.n[k];
            x = t[20] >> 21; t[20] &= P521_FE_TOPM; t[0] += x;
            for (k = 0; k < 20; k++) { t[k + 1] += t[k] >> 25; t[k] &= P521_FE_M; m_ref &= t[k]; }
        }
        /* sanity: result canonical and congruent (compare with normalize_var) */
        {
            p521_fe v = g_in;
            p521_fe_impl_normalize_var(&v);
            if (memcmp(v.n, g_out.n, sizeof(v.n)) != 0) bad++;
        }
        for (i = 0; i < 21; i++) {
            if (g_out.n[i] >= 0x10000u) { res_total++; if (count_hits(g_out.n[i])) res_found++; }
            /* derived: result limbs that differ from every input limb, so only normalize computed them */
            if (g_out.n[i] >= 0x10000u) {
                int k, same = 0;
                for (k = 0; k < 21; k++) if (g_in.n[k] == g_out.n[i]) same = 1;
                if (!same) { der_total++; if (count_hits(g_out.n[i])) der_found++; }
            }
            if (g_in.n[i] >= 0x10000u && g_in.n[i] != g_out.n[i]) { in_total++; if (count_hits(g_in.n[i])) in_found++; }
        }
        if (m_ref >= 0x10000u) { m_total++; if (count_hits(m_ref)) m_found++; }
    }
    printf("result-limbs %d/%d derived-limbs %d/%d input-limbs %d/%d m %d/%d mismatches %d\n",
           res_found, res_total, der_found, der_total, in_found, in_total, m_found, m_total, bad);
    return bad != 0;
}
