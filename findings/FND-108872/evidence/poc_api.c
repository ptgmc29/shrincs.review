/* poc_api.c -- public-API half of the check for shrincs.review TASK-085446.
 *
 * Uses only the public headers and links against the library object built from
 * the pinned source with the library's own flags plus -DUSE_FORCE_WIDEMUL_INT64.
 * Each API call runs on its own zero-filled stack; after it returns, that stack
 * is searched for the limb images of every field product/square of the same
 * call. The list of those values comes from the recorder build (poc_t21.c with
 * -DPOC_LOGGING), which runs the identical deterministic call.
 *
 * MIT licence. Test keys only (fixed byte patterns invented for this file).
 */
#include <secp521r1.h>
#include <secp521r1_extrakeys.h>
#include <secp521r1_schnorrsig.h>
#include <secp521r1_silentpayments.h>

#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ucontext.h>

#define STK_SIZE (512 * 1024)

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

/* Same search as in poc_t21.c: key is limbs 2..19, hits are extended to limbs 1, 0, 20. */
static int count_on_stack(const uint32_t *limbs, int *best_limbs, long *depths, int max_depths) {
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
            if (n < max_depths) depths[n] = (long)(STK_SIZE - i);
            n++;
        }
    }
    *best_limbs = best;
    return n;
}

static unsigned char seckey[66], msg[32], aux[32];
static const secp521r1_context *ctx;
static secp521r1_keypair kp_out, kp_sign;
static unsigned char sig_out[132];
static int api_ret;

static void job_keypair_create(void) { api_ret = secp521r1_keypair_create(ctx, &kp_out, seckey); }
static void job_sign(void) { api_ret = secp521r1_schnorrsig_sign(ctx, sig_out, msg, sizeof(msg), &kp_sign, aux); }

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
static void job_randomize(void) { api_ret = secp521r1_context_randomize(ctx_mut, seed32); }

/* Each record: 21 limbs, then a tag written by the recorder build:
 * low byte 1 = made inside p521_ecmult_gen, 2 = inside p521_ge_set_gej, 0 = elsewhere;
 * bit 8 set = made inside p521_sp_create_shared_secret. */
static void scan_recorded(const char *path, const char *label) {
    FILE *f = fopen(path, "rb");
    uint32_t rec[22];
    long idx = 0, depths[8], last_ss = -1, last_any = -1;
    long values[4] = {0, 0, 0, 0}, places[4] = {0, 0, 0, 0};
    size_t i, nz = 0;
    int n, best, j, cls, nonzero_limbs;
    static const char *cls_name[4] = { "elsewhere", "inside p521_ecmult_gen", "inside p521_ge_set_gej", "inside p521_sp_create_shared_secret" };
    if (f == NULL) { perror(path); exit(1); }
    while (fread(rec, sizeof(rec), 1, f) == 1) { if (rec[21] >> 8) last_ss = idx; last_any = idx; idx++; }
    rewind(f);
    idx = 0;
    for (i = 0; i < STK_SIZE; i++) nz += (stk[i] != 0);
    printf("%s: %lu non-zero bytes on the dead stack\n", label, (unsigned long)nz);
    while (fread(rec, sizeof(rec), 1, f) == 1) {
        nonzero_limbs = 0;
        for (j = 2; j < 20; j++) nonzero_limbs += (rec[j] != 0);
        cls = (rec[21] >> 8) ? 3 : (int)(rec[21] & 0xff);
        /* a value with zero limbs would match the zero fill of the stack: skip it */
        n = nonzero_limbs >= 16 ? count_on_stack(rec, &best, depths, 8) : 0;
        if (n > 0) {
            values[cls]++;
            places[cls] += n;
            if (cls != 0) {
                printf("  %s | call #%ld (%s%s%s): %d place(s), up to %d of 21 limbs, bytes below stack top:", label, idx, cls_name[cls],
                       idx == last_ss ? ", the last one: y of the shared-secret point" : "",
                       idx == last_any ? ", last product of the whole call" : "", n, best);
                for (j = 0; j < n && j < 8; j++) printf(" %ld", depths[j]);
                printf("\n");
            }
        }
        idx++;
    }
    fclose(f);
    printf("  totals (values / places): ecmult_gen %ld / %ld; ge_set_gej %ld / %ld; shared-secret %ld / %ld; elsewhere %ld / %ld\n",
           values[1], places[1], values[2], places[2], values[3], places[3], values[0], places[0]);
}

int main(int argc, char **argv) {
    const char *dir = argc > 1 ? argv[1] : ".";
    char path[512];
    unsigned char pk33[133];
    size_t i, len = sizeof(pk33);
    secp521r1_pubkey pub;

    for (i = 0; i < 66; i++) seckey[i] = (unsigned char)(0x5A + 7 * i);
    seckey[0] = 0x00;
    for (i = 0; i < 32; i++) { msg[i] = (unsigned char)(0xA0 + i); aux[i] = (unsigned char)(0x31 * i + 1); }
    stk = (unsigned char *)malloc(STK_SIZE);
    if (stk == NULL) return 1;
    ctx_mut = secp521r1_context_create(SECP521R1_CONTEXT_NONE);
    ctx = ctx_mut;
    for (i = 0; i < 32; i++) seed32[i] = (unsigned char)(0xE1 ^ (9 * i));

    run_on_fresh_stack(job_keypair_create);
    if (!api_ret) { printf("keypair_create failed\n"); return 1; }
    sprintf(path, "%s/values_keypair_create.bin", dir);
    scan_recorded(path, "secp521r1_keypair_create");

    kp_sign = kp_out;
    run_on_fresh_stack(job_sign);
    if (!api_ret) { printf("sign failed\n"); return 1; }
    sprintf(path, "%s/values_sign.bin", dir);
    scan_recorded(path, "secp521r1_schnorrsig_sign");

    if (!sp_setup()) return 1;
    run_on_fresh_stack(job_sp_sender);
    if (!api_ret) { printf("sender_create_outputs failed\n"); return 1; }
    sprintf(path, "%s/values_sp_sender.bin", dir);
    scan_recorded(path, "secp521r1_silentpayments_sender_create_outputs");

    /* outputs, to show that every build computed the same thing */
    /* (read before the context is re-blinded below) */
    if (!secp521r1_keypair_pub(ctx, &pub, &kp_out) || !secp521r1_ec_pubkey_serialize(ctx, pk33, &len, &pub, SECP521R1_EC_COMPRESSED)) return 1;
    printf("pubkey (compressed, first 16 bytes): ");
    for (i = 0; i < 16; i++) printf("%02x", pk33[i]);
    printf("\nsignature (first 16 and last 16 bytes): ");
    for (i = 0; i < 16; i++) printf("%02x", sig_out[i]);
    printf("..");
    for (i = 116; i < 132; i++) printf("%02x", sig_out[i]);
    printf("\nsilent payments output (first 16 bytes of the opaque pubkey): ");
    for (i = 0; i < 16; i++) printf("%02x", sp_out.data[i]);
    printf("\n");

    run_on_fresh_stack(job_randomize);
    if (!api_ret) { printf("context_randomize failed\n"); return 1; }
    sprintf(path, "%s/values_context_randomize.bin", dir);
    scan_recorded(path, "secp521r1_context_randomize");
    return 0;
}
