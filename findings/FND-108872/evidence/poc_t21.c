/* poc_t21.c -- deterministic check: does the 21x25 field code leave a copy of a
 * product or square on the stack after the caller has cleared the result?
 *
 * Written for shrincs.review TASK-085446. MIT licence. Test keys only (fixed
 * byte patterns invented for this file; never used anywhere else).
 *
 * The file includes the library as one translation unit (the way the library's
 * own tests do), so that it can reach the static field functions. Build with
 *   -DUSE_FORCE_WIDEMUL_INT64   (selects the 21 x 25-bit field)
 * against one of three source trees:
 *   pristine  the pinned commit, unmodified
 *   fix       the same with secp256k1_memclear_explicit(t, sizeof(t)) added at
 *             the end of p521_fe_mul_inner and p521_fe_sqr_inner
 *   log       the same with a recorder in the two functions (-DPOC_LOGGING)
 *
 * Method. Each job runs on its own zero-filled stack (makecontext/swapcontext).
 * When the job has returned, nothing on that stack is live, so every non-zero
 * byte is a residue. The stack is then searched for limb images of field values
 * (21 uint32_t limbs, 84 bytes; see count_on_stack).
 */
#include "secp521r1.c"
#include "../include/secp521r1_extrakeys.h"
#include "../include/secp521r1_schnorrsig.h"
#include "../include/secp521r1_silentpayments.h"

#include <stdio.h>
#include <stdlib.h>
#include <ucontext.h>

#if !defined(SECP256K1_WIDEMUL_INT64)
#error "build with -DUSE_FORCE_WIDEMUL_INT64 (21x25 field)"
#endif

#define STK_SIZE (512 * 1024)
#define LIMB_BYTES (21 * sizeof(uint32_t))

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

/* Search the (now dead) job stack for the limb image of a field value.
 * A compiler may keep some limbs of a local array in registers, so the search
 * key is limbs 2..19 (72 bytes); every hit is then extended to limbs 1, 0 and 20.
 * Returns the number of places found; *best_limbs is the largest number of
 * consecutive limbs matched at one place (18..21), *first_depth the distance in
 * bytes from the top of the stack to limb 2 of the first place. */
static int count_on_stack(const uint32_t *limbs, long *first_depth, int *best_limbs) {
    int n = 0, best = 0;
    size_t i;
    for (i = 8; i + 19 * 4 <= STK_SIZE; i += 4) {
        if (memcmp(stk + i, limbs + 2, 18 * 4) == 0) {
            int got = 18;
            if (memcmp(stk + i - 4, limbs + 1, 4) == 0) {
                got++;
                if (memcmp(stk + i - 8, limbs, 4) == 0) got++;
            }
            if (memcmp(stk + i + 18 * 4, limbs + 20, 4) == 0) got++;
            if (got > best) best = got;
            if (n == 0 && first_depth != NULL) *first_depth = (long)(STK_SIZE - i);
            n++;
        }
    }
    if (best_limbs != NULL) *best_limbs = best;
    return n;
}

static size_t nonzero_bytes_on_stack(void) {
    size_t i, n = 0;
    for (i = 0; i < STK_SIZE; i++) n += (stk[i] != 0);
    return n;
}

/* ---- fixed inputs ------------------------------------------------------- */
static unsigned char in_a[66], in_b[66], seckey[66], msg[32], aux[32];
static const secp521r1_context *ctx;
static secp521r1_keypair kp_out;      /* outputs live outside the job stack */
static secp521r1_keypair kp_sign;
static unsigned char sig_out[132];
static int api_ret;

static void fill_inputs(void) {
    int i;
    for (i = 0; i < 66; i++) {
        in_a[i] = (unsigned char)(0x11 + 3 * i);
        in_b[i] = (unsigned char)(0xC7 ^ (5 * i));
        seckey[i] = (unsigned char)(0x5A + 7 * i);
    }
    in_a[0] &= 0x01; in_b[0] &= 0x01;
    seckey[0] = 0x00;                 /* below n */
    for (i = 0; i < 32; i++) { msg[i] = (unsigned char)(0xA0 + i); aux[i] = (unsigned char)(0x31 * i + 1); }
}

/* ---- unit-level jobs ---------------------------------------------------- */
/* Called through volatile pointers so that this file's call sites cannot be
 * specialised by the compiler: the library's own out-of-line code runs. */
static void (*volatile mul_fp)(p521_fe *, const p521_fe *, const p521_fe *) = p521_fe_impl_mul;
static void (*volatile sqr_fp)(p521_fe *, const p521_fe *) = p521_fe_impl_sqr;

static void job_mul(void) {
    p521_fe a, b, r;
    p521_fe_set_bytes_mod(&a, in_a);
    p521_fe_set_bytes_mod(&b, in_b);
    mul_fp(&r, &a, &b);
    p521_fe_clear(&r);                /* the caller clears the product ... */
    p521_fe_clear(&a);
    p521_fe_clear(&b);
}

static void job_sqr(void) {
    p521_fe a, r;
    p521_fe_set_bytes_mod(&a, in_a);
    sqr_fp(&r, &a);
    p521_fe_clear(&r);
    p521_fe_clear(&a);
}

/* Control: p521_fe_normalize keeps its limbs in a local array too, but clears it (L67). */
static void job_normalize(void) {
    p521_fe a, b;
    p521_fe_set_bytes_mod(&a, in_a);
    p521_fe_set_bytes_mod(&b, in_b);
    p521_fe_add(&a, &b);              /* magnitude 2, limbs above 25 bits */
    p521_fe_normalize(&a);
    p521_fe_clear(&a);
    p521_fe_clear(&b);
}

/* ---- API-level jobs ----------------------------------------------------- */
static void job_keypair_create(void) {
    api_ret = secp521r1_keypair_create(ctx, &kp_out, seckey);
}

static void job_sign(void) {
    api_ret = secp521r1_schnorrsig_sign(ctx, sig_out, msg, sizeof(msg), &kp_sign, aux);
}

/* Silent payments, sender side: one input secret key, one recipient. */
static unsigned char scan_sk[66], spend_sk[66], outpoint[36];
static secp521r1_silentpayments_recipient recipient;
static const secp521r1_silentpayments_recipient *recipient_ptrs[1];
static secp521r1_pubkey sp_out;
static secp521r1_pubkey *sp_out_ptrs[1];
static const unsigned char *sp_seckeys[1];

static int sp_setup(void) {
    int i;
    for (i = 0; i < 66; i++) { scan_sk[i] = (unsigned char)(0x21 + 11 * i); spend_sk[i] = (unsigned char)(0x9D ^ (13 * i)); }
    scan_sk[0] = 0x00; spend_sk[0] = 0x01;
    for (i = 0; i < 36; i++) outpoint[i] = (unsigned char)(0x70 + i);
    recipient.index = 0;
    recipient_ptrs[0] = &recipient;
    sp_out_ptrs[0] = &sp_out;
    sp_seckeys[0] = seckey;
    return secp521r1_ec_pubkey_create(ctx, &recipient.scan_pubkey, scan_sk) && secp521r1_ec_pubkey_create(ctx, &recipient.spend_pubkey, spend_sk);
}

static void job_sp_sender(void) {
    api_ret = secp521r1_silentpayments_sender_create_outputs(ctx, sp_out_ptrs, recipient_ptrs, 1, outpoint, NULL, 0, sp_seckeys, 1);
}

/* Context re-blinding with a caller-supplied 32-byte seed. Runs last: it changes the context. */
static secp521r1_context *ctx_mut;
static unsigned char seed32[32];
static void job_randomize(void) {
    api_ret = secp521r1_context_randomize(ctx_mut, seed32);
}

/* ---- recorder (log build only) ------------------------------------------ */
#define MAX_LOG 400000
#ifdef POC_LOGGING
static uint32_t (*poc_log)[22];
static long poc_log_n;
static void poc_log_fn(const uint32_t *t) {
    if (poc_log != NULL && poc_log_n < MAX_LOG) {
        /* the value stored to r: t after the final carry */
        memcpy(poc_log[poc_log_n], t, LIMB_BYTES);
        poc_log[poc_log_n][21] = (uint32_t)poc_phase | ((uint32_t)poc_in_ss << 8);
        poc_log_n++;
    }
}
static void dump_log(const char *path) {
    FILE *f = fopen(path, "wb");
    if (f == NULL || fwrite(poc_log, sizeof(poc_log[0]), (size_t)poc_log_n, f) != (size_t)poc_log_n) { perror(path); exit(1); }
    fclose(f);
    printf("log: %ld field products/squares written to %s\n", poc_log_n, path);
}
#endif

int main(int argc, char **argv) {
    p521_fe a, b, r;
    long depth = 0;
    int n, best = 0;
    const char *dir = argc > 1 ? argv[1] : ".";
    char path_kp[512], path_sign[512], path_sp[512], path_rnd[512];

    sprintf(path_kp, "%s/values_keypair_create.bin", dir);
    sprintf(path_sign, "%s/values_sign.bin", dir);
    sprintf(path_sp, "%s/values_sp_sender.bin", dir);
    sprintf(path_rnd, "%s/values_context_randomize.bin", dir);
    fill_inputs();
    stk = (unsigned char *)malloc(STK_SIZE);
    if (stk == NULL) return 1;
    ctx_mut = secp521r1_context_create(SECP521R1_CONTEXT_NONE);
    ctx = ctx_mut;
    for (n = 0; n < 32; n++) seed32[n] = (unsigned char)(0xE1 ^ (9 * n));

#ifdef POC_LOGGING
    poc_log = malloc(sizeof(poc_log[0]) * MAX_LOG);
    if (poc_log == NULL) return 1;
    poc_log_n = 0;
    job_keypair_create();
    if (!api_ret) return 1;
    dump_log(path_kp);
    kp_sign = kp_out;
    poc_log_n = 0;
    job_sign();
    if (!api_ret) return 1;
    dump_log(path_sign);
    if (!sp_setup()) return 1;
    poc_log_n = 0;
    job_sp_sender();
    if (!api_ret) return 1;
    dump_log(path_sp);
    {
        /* Which recorded value is the last one made inside p521_sp_create_shared_secret?
         * Recompute the shared point here from the same inputs and compare. */
        long i, last = -1, n_api = poc_log_n;
        p521_scalar a_sc, ih;
        p521_gej aj, ssj;
        p521_ge a_ge, scan_ge, ss;
        for (i = 0; i < n_api; i++) if (poc_log[i][21] >> 8) last = i;
        if (last < 0) return 1;
        if (!p521_scalar_set_b66_seckey(&a_sc, seckey)) return 1;
        p521_ecmult_gen(&ctx->ecmult_gen_ctx, &aj, &a_sc);
        p521_ge_set_gej(&a_ge, &aj);
        if (!p521_sp_calculate_input_hash_scalar(&ih, outpoint, &a_ge)) return 1;
        p521_scalar_mul(&a_sc, &a_sc, &ih);
        if (!secp521r1_pubkey_load(ctx, &scan_ge, &recipient.scan_pubkey)) return 1;
        p521_ecmult_const(&ssj, &scan_ge, &a_sc);
        p521_ge_set_gej(&ss, &ssj);    /* ss.y is the raw product Y * Z^-3 */
        printf("silent payments sender: call #%ld is the last product made inside p521_sp_create_shared_secret;\n", last);
        printf("  it equals the y coordinate of the shared-secret point recomputed here: %s\n",
               memcmp(poc_log[last], ss.y.n, LIMB_BYTES) == 0 ? "yes" : "NO");
    }
    poc_log_n = 0;
    job_randomize();
    if (!api_ret) return 1;
    dump_log(path_rnd);
    {
        long i, last = -1;
        for (i = 0; i < poc_log_n; i++) if ((poc_log[i][21] & 0xff) == 2) last = i;
        if (last < 0) return 1;
        printf("context_randomize: call #%ld is the last product made inside p521_ge_set_gej (and the last of the whole call);\n", last);
        printf("  it equals the y coordinate now stored in the context as ge_offset, the new blinding point: %s\n",
               (last == poc_log_n - 1 && memcmp(poc_log[last], ctx->ecmult_gen_ctx.ge_offset.y.n, LIMB_BYTES) == 0) ? "yes" : "NO");
    }
    (void)a; (void)b; (void)r; (void)depth; (void)best;
    (void)job_mul; (void)job_sqr; (void)job_normalize; (void)run_on_fresh_stack; (void)count_on_stack; (void)nonzero_bytes_on_stack;
    return 0;
#else
    /* expected values, computed on the ordinary stack */
    printf("field level: the caller clears the result, then the dead stack is searched\n");
    p521_fe_set_bytes_mod(&a, in_a);
    p521_fe_set_bytes_mod(&b, in_b);
    p521_fe_mul(&r, &a, &b);
    run_on_fresh_stack(job_mul);
    n = count_on_stack(r.n, &depth, &best);
    printf("p521_fe_mul      : product image found at %d place(s)", n);
    if (n) printf(", %d of 21 limbs (%d bytes), %ld bytes below the stack top", best, 4 * best, depth);
    printf("; %lu non-zero bytes on the job stack\n", (unsigned long)nonzero_bytes_on_stack());

    p521_fe_sqr(&r, &a);
    run_on_fresh_stack(job_sqr);
    n = count_on_stack(r.n, &depth, &best);
    printf("p521_fe_sqr      : square image found at %d place(s)", n);
    if (n) printf(", %d of 21 limbs (%d bytes), %ld bytes below the stack top", best, 4 * best, depth);
    printf("; %lu non-zero bytes on the job stack\n", (unsigned long)nonzero_bytes_on_stack());

    r = a;
    p521_fe_add(&r, &b);
    p521_fe_normalize(&r);
    run_on_fresh_stack(job_normalize);
    n = count_on_stack(r.n, &depth, &best);
    printf("p521_fe_normalize: normalized image found at %d place(s) (control: its array is cleared at L67)\n", n);

    return 0;
#endif
}
