#define SECP256K1_BUILD 1
#include "assumptions.h"
#include "util.h"
#include "field_impl.h"
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <ucontext.h>

#define SNAPSZ 1024
#define STK_SIZE (1024*1024)
static unsigned char stk[STK_SIZE];
static ucontext_t main_ctx, job_ctx;
static unsigned char inbuf[66];
static unsigned char snap[SNAPSZ];
static uint64_t regs[9];
static uint64_t expect_w[9];
static uint64_t expect_hi;
static uint64_t expect_d[9];

__attribute__((noinline)) void wrap_set_bytes_mod(p521_fe *r, const unsigned char *a) {
    p521_fe_set_bytes_mod(r, a);
}
extern void call_and_capture(uint64_t *regs, void *stackbuf, long stackn, p521_fe *r, const unsigned char *a);

static void build_input(void) {
    int i;
    for (i = 0; i < 66; i++) inbuf[i] = (unsigned char)(0x21 + (i % 17));
    inbuf[0] = 0xFE; inbuf[1] = 0xCD;
    p521_bytes_to_words(expect_w, inbuf);
    expect_hi = expect_w[8] >> 9;
    {
        p521_fe tmp;
        p521_fe_set_bytes_mod(&tmp, inbuf);
        memcpy(expect_d, tmp.n, sizeof(expect_d));
        p521_fe_clear(&tmp);
    }
}
static void job(void) {
    p521_fe r;
    memset(&r, 0, sizeof(r));
    call_and_capture(regs, snap, SNAPSZ, &r, inbuf);
}
static void trampoline(void) { job(); }

static int find_in(const unsigned char *buf, size_t n, uint64_t v, int *offs, int maxo) {
    size_t i; int c = 0;
    for (i = 0; i + 8 <= n; i += 8) {
        uint64_t x; memcpy(&x, buf + i, 8);
        if (x == v) { if (c < maxo) offs[c] = (int)i; c++; }
    }
    return c;
}

int main(void) {
    int i, k, j;
    int hh, ho[4], hw[9], hd[9], hwo[9][4], hdo[9][4];
    (void)i;
    build_input();
    memset(stk, 0, STK_SIZE);
    memset(snap, 0, SNAPSZ);
    memset(regs, 0, sizeof(regs));
    getcontext(&job_ctx);
    job_ctx.uc_stack.ss_sp = stk;
    job_ctx.uc_stack.ss_size = STK_SIZE;
    job_ctx.uc_link = &main_ctx;
    makecontext(&job_ctx, trampoline, 0);
    swapcontext(&main_ctx, &job_ctx);
    printf("expect_w:"); for (k=0;k<9;k++) printf(" w%d=0x%016llx",k,(unsigned long long)expect_w[k]);
    printf(" hi=0x%016llx\n", (unsigned long long)expect_hi);
    hh = find_in(snap, SNAPSZ, expect_hi, ho, 1);
    printf("stack_hi_hits=%d", hh);
    if (hh) printf("@%d", ho[0]);
    for (k = 0; k < 9; k++) {
        hw[k] = find_in(snap, SNAPSZ, expect_w[k], hwo[k], 4);
        hd[k] = find_in(snap, SNAPSZ, expect_d[k], hdo[k], 4);
    }
    printf(" stack_w_limb_hits:");
    for (k = 0; k < 9; k++) { if (hw[k]) printf(" w%d:%d@%d", k, hw[k], hwo[k][0]); else printf(" w%d:0", k); }
    printf(" stack_d_limb_hits:");
    for (k = 0; k < 9; k++) { if (hd[k]) printf(" d%d:%d@%d", k, hd[k], hdo[k][0]); else printf(" d%d:0", k); }
    printf("\nregs_after_return:");
    for (k = 0; k < 9; k++) printf(" r%d=0x%016llx", k, (unsigned long long)regs[k]);
    printf("\nreg_hits(w):");
    for (k = 0; k < 9; k++) {
        int c = 0;
        for (j = 0; j < 9; j++) if (regs[j] == expect_w[k]) c++;
        printf(" w%d:%d", k, c);
    }
    printf(" reg_hits(hi):");
    { int c = 0; for (j = 0; j < 9; j++) if (regs[j] == expect_hi) c++; printf(" %d", c); }
    printf("\n");
    return 0;
}
