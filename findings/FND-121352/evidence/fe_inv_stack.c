/* Check: what stays on the stack after p521_fe_inv (the constant-time field
 * inverse) returns?  The function clears its two named locals s and tmp.
 * The call runs on a separate pattern-filled stack; input and output live in
 * static storage; afterwards the stack is searched for
 *   - the limbs of the normalised input x,
 *   - the result in the signed-limb form the inverse routine works in,
 *   - the limbs of the result.
 * Works for both field back-ends. Test values only. MIT licence. */
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ucontext.h>
#include "secp521r1.c"

#define STK (512 * 1024)
static unsigned char *stk;
static ucontext_t ctx_main, ctx_job;
static p521_fe g_x, g_r;

static void job(void) { p521_fe_inv(&g_r, &g_x); swapcontext(&ctx_job, &ctx_main); }
static void run_job(void) {
    memset(stk, 0x5A, STK);
    getcontext(&ctx_job);
    ctx_job.uc_stack.ss_sp = stk; ctx_job.uc_stack.ss_size = STK; ctx_job.uc_link = &ctx_main;
    makecontext(&ctx_job, job, 0);
    swapcontext(&ctx_main, &ctx_job);
}
static int found(const void *needle, size_t n) { return memmem(stk, STK, needle, n) != NULL; }
/* count 8-byte windows of an object that occur on the stack; windows that are
 * all-zero or nearly so are skipped to avoid chance hits */
static void count_windows(const void *obj, size_t size, size_t step, int *hits, int *total) {
    const unsigned char *p = obj; size_t off;
    *hits = 0; *total = 0;
    for (off = 0; off + 8 <= size; off += step) {
        int nz = 0, k; for (k = 0; k < 8; k++) nz += (p[off + k] != 0);
        if (nz < 6) continue;
        (*total)++; (*hits) += found(p + off, 8);
    }
}

int main(void) {
    int round, h, t, tot_x = 0, tot_s = 0, tot_r = 0, n_x = 0, n_s = 0, n_r = 0;
    unsigned long long seed = 0x243F6A8885A308D3ULL;
    stk = malloc(STK);
    for (round = 0; round < 8; round++) {
        unsigned char b[66]; int i; p521_fe xn, rn;
        for (i = 0; i < 66; i++) { seed ^= seed << 13; seed ^= seed >> 7; seed ^= seed << 17; b[i] = (unsigned char)(seed >> 24); }
        b[0] &= 1;
        p521_fe_set_bytes_mod(&g_x, b);
        memset(&g_r, 0, sizeof(g_r));
        run_job();
        xn = g_x; p521_fe_normalize(&xn);
        rn = g_r; p521_fe_normalize(&rn);
        count_windows(xn.n, sizeof(xn.n), 8, &h, &t); tot_x += h; n_x += t;
#if defined(SECP256K1_WIDEMUL_INT128)
        { p521_modinv64_signed62 s; p521_fe_to_signed62(&s, &rn); count_windows(s.v, sizeof(s.v), 8, &h, &t); }
#else
        { p521_modinv32_signed30 s; p521_fe_to_signed30(&s, &rn); count_windows(s.v, sizeof(s.v), 8, &h, &t); }
#endif
        tot_s += h; n_s += t;
        count_windows(rn.n, sizeof(rn.n), 8, &h, &t); tot_r += h; n_r += t;
        { p521_fe chk; p521_fe_mul(&chk, &xn, &rn); p521_fe_normalize(&chk); if (!p521_fe_equal(&chk, &p521_fe_one)) { printf("inverse wrong\n"); return 1; } }
    }
    printf("8 inputs; 8-byte pieces found on the stack after p521_fe_inv: input limbs %d of %d, result in signed-limb form %d of %d, result limbs %d of %d\n",
           tot_x, n_x, tot_s, n_s, tot_r, n_r);
    return 0;
}
