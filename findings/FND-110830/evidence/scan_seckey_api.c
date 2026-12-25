/* scan_seckey_api.c -- for shrincs.review TASK-089761.
 * After a public function that parses a 66-byte secret key has returned, are
 * words or bytes of that key still in stack memory that is no longer in use?
 * Each call runs on its own zero-filled stack; the key itself lives in static
 * storage, outside that stack. Uses only the public headers and links the
 * library object built with the library's own flags. MIT licence.
 * Test key only (a fixed byte pattern).
 */
#include <secp521r1.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ucontext.h>

#define STK_SIZE (256 * 1024)
static unsigned char *stk;
static ucontext_t main_ctx, job_ctx;
static void (*job_fn)(void);
static void trampoline(void) { job_fn(); }
static void run_on_fresh_stack(void (*fn)(void)) {
    memset(stk, 0, STK_SIZE);
    job_fn = fn;
    getcontext(&job_ctx);
    job_ctx.uc_stack.ss_sp = stk;
    job_ctx.uc_stack.ss_size = STK_SIZE;
    job_ctx.uc_link = &main_ctx;
    makecontext(&job_ctx, trampoline, 0);
    swapcontext(&main_ctx, &job_ctx);
}

static const secp521r1_context *ctx;
static unsigned char seckey[66], work[66], tweak[66];
static int api_ret;
static void job_verify(void) { api_ret = secp521r1_ec_seckey_verify(ctx, seckey); }
static void job_negate(void) { memcpy(work, seckey, 66); api_ret = secp521r1_ec_seckey_negate(ctx, work); }
static void job_tweak_add(void) { memcpy(work, seckey, 66); api_ret = secp521r1_ec_seckey_tweak_add(ctx, work, tweak); }

/* the key as nine little-endian 64-bit words, the way the library holds a scalar */
static void key_words(uint64_t *w, const unsigned char *b) {
    int i, j;
    for (i = 0; i < 8; i++) { w[i] = 0; for (j = 0; j < 8; j++) w[i] = (w[i] << 8) | b[2 + 8 * (7 - i) + j]; }
    w[8] = ((uint64_t)b[0] << 8) | b[1];
}

static void scan(const char *name) {
    uint64_t kw[9];
    size_t i, nz = 0;
    int j, words = 0, best_run = 0, byte_run = 0, start;
    long depth = 0;
    key_words(kw, seckey);
    for (i = 0; i < STK_SIZE; i++) nz += (stk[i] != 0);
    for (j = 0; j < 8; j++) {                               /* word 8 has nine bits: too small to recognise */
        int hit = 0;
        for (i = 0; i + 8 <= STK_SIZE; i += 8) {
            if (memcmp(stk + i, &kw[j], 8) == 0) {
                int run = 1;
                hit = 1;
                while (j + run < 8 && i + 8 * (size_t)run + 8 <= STK_SIZE && memcmp(stk + i + 8 * (size_t)run, &kw[j + run], 8) == 0) run++;
                if (run > best_run) { best_run = run; depth = (long)(STK_SIZE - i); }
            }
        }
        words += hit;
    }
    for (start = 0; start + 8 <= 66; start++) {             /* pieces of the big-endian byte string */
        for (i = 0; i + 8 <= STK_SIZE; i++) {
            if (memcmp(stk + i, seckey + start, 8) == 0) {
                int run = 8;
                while (start + run < 66 && i + (size_t)run < STK_SIZE && stk[i + run] == seckey[start + run]) run++;
                if (run > byte_run) byte_run = run;
            }
        }
    }
    printf("%-30s returned %d; %5lu non-zero bytes left; key words found: %d of 8 (longest run %d", name, api_ret, (unsigned long)nz, words, best_run);
    if (words) printf(", %ld bytes below the stack top", depth);
    printf("); longest piece of the 66 key bytes: %d\n", byte_run);
}

int main(void) {
    int i;
    for (i = 0; i < 66; i++) { seckey[i] = (unsigned char)(0x5A + 7 * i); tweak[i] = (unsigned char)(0x17 + 3 * i); }
    seckey[0] = 0x00; tweak[0] = 0x00;
    stk = malloc(STK_SIZE);
    ctx = secp521r1_context_create(SECP521R1_CONTEXT_NONE);
    if (stk == NULL || ctx == NULL) return 1;
    run_on_fresh_stack(job_verify);    scan("secp521r1_ec_seckey_verify");
    run_on_fresh_stack(job_negate);    scan("secp521r1_ec_seckey_negate");
    run_on_fresh_stack(job_tweak_add); scan("secp521r1_ec_seckey_tweak_add");
    return 0;
}
