#define SECP256K1_BUILD 1
#include "assumptions.h"
#include "util.h"
#include "field_impl.h"
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <ucontext.h>
#define STK_SIZE (1024*1024)
static unsigned char stk[STK_SIZE];
static ucontext_t main_ctx, job_ctx;
static unsigned char inbuf[66];
static unsigned char snap[1024];
static uint64_t expect_hi;
static uint64_t regs[9];
__attribute__((noinline)) void wrap_set_bytes_mod(p521_fe *r, const unsigned char *a) {
    p521_fe_set_bytes_mod(r, a);
}
extern void call_and_capture(uint64_t *regs, void *stackbuf, long stackn, p521_fe *r, const unsigned char *a);
static void job(void) {
    p521_fe r;
    memset(&r, 0, sizeof(r));
    call_and_capture(regs, snap, sizeof(snap), &r, inbuf);
}
static void trampoline(void) { job(); }
int main(void) {
    int i;
    for (i = 0; i < 66; i++) inbuf[i] = (unsigned char)(0x21 + (i % 17));
    inbuf[0] = 0xFE; inbuf[1] = 0xCD;
    expect_hi = (uint64_t)(inbuf[0] >> 1);
    memset(stk, 0, STK_SIZE); memset(snap, 0, sizeof(snap));
    getcontext(&job_ctx);
    job_ctx.uc_stack.ss_sp = stk; job_ctx.uc_stack.ss_size = STK_SIZE; job_ctx.uc_link = &main_ctx;
    makecontext(&job_ctx, trampoline, 0);
    swapcontext(&main_ctx, &job_ctx);
    {
        int c = 0, c32 = 0; size_t i;
        for (i = 0; i + 8 <= sizeof(snap); i += 8) { uint64_t x; memcpy(&x, snap + i, 8); if (x == expect_hi) c++; }
        for (i = 0; i + 4 <= sizeof(snap); i += 4) { uint32_t x; memcpy(&x, snap + i, 4); if ((uint64_t)x == expect_hi) c32++; }
        printf("expect_hi=0x%016llx qword_hits=%d dword_hits=%d\n", (unsigned long long)expect_hi, c, c32);
    }
    return 0;
}
