/* stack_use.c - how much stack public libsecp521r1 calls need, measured two ways. Written for this record.
 * Uses the public headers only and links against a library object compiled separately from the pinned source.
 *
 * Method "paint": in main, the region [sp - 128 KiB, sp - 512) is filled with 0xa5 by an inline loop (no call),
 *   one public call is made, and the lowest changed byte gives the depth below the caller's stack pointer.
 * Method "guard": the call runs in a thread on a stack this program mapped, with an inaccessible page below it.
 *   Before the call, the thread takes a pad of P bytes from its stack. The largest P with which the call still
 *   returns is found by bisection (each trial in a child process). The same is done for an empty function; the
 *   difference of the two pads is the stack the call needs. Nothing is subtracted for thread start-up or exit,
 *   because both pads are measured from the same frame.
 * x86 and x86-64 Linux only. Build with -pthread. */
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <pthread.h>
#include <alloca.h>
#include <sys/mman.h>
#include <sys/wait.h>
#include "secp521r1.h"
#include "secp521r1_extrakeys.h"
#include "secp521r1_schnorrsig.h"
#include "secp521r1_recovery.h"
#include "secp521r1_musig.h"

#define PAINT 131072L
#define STK (256 * 1024)
#if defined(__x86_64__)
#  define GET_SP(v) __asm__ __volatile__("mov %%rsp, %0" : "=r"(v))
#else
#  define GET_SP(v) __asm__ __volatile__("mov %%esp, %0" : "=r"(v))
#endif

static secp521r1_context *ctx;
static secp521r1_keypair kp;
static secp521r1_pubkey pk, pkb, pkout;
static const secp521r1_pubkey *pks[2];
static secp521r1_musig_keyagg_cache cache;
static secp521r1_ecdsa_signature es;
static secp521r1_ecdsa_recoverable_signature rs;
static unsigned char sk[66], skb[66], msg[32], msg64[64], sig[132], sig2[132];

enum { J_EMPTY, J_SCHNORR_VERIFY, J_SCHNORR_SIGN, J_ECDSA_VERIFY, J_ECDSA_RECOVER, J_MUSIG_AGG, J_ECDSA_SIGN, J_PUBKEY_CREATE, J_COUNT };
static const char *names[J_COUNT] = { "(empty function)", "secp521r1_schnorrsig_verify", "secp521r1_schnorrsig_sign", "secp521r1_ecdsa_verify",
    "secp521r1_ecdsa_recover", "secp521r1_musig_pubkey_agg (2 keys)", "secp521r1_ecdsa_sign", "secp521r1_ec_pubkey_create" };

__attribute__((noinline)) static int empty_job(void) { volatile char c = 1; return c; }
__attribute__((noinline)) static int run_job(int which) {
    switch (which) {
    case J_EMPTY: return empty_job();
    case J_SCHNORR_VERIFY: return secp521r1_schnorrsig_verify(ctx, sig, msg, 32, &pk);
    case J_SCHNORR_SIGN: return secp521r1_schnorrsig_sign(ctx, sig2, msg, 32, &kp, NULL);
    case J_ECDSA_VERIFY: return secp521r1_ecdsa_verify(ctx, &es, msg64, &pk);
    case J_ECDSA_RECOVER: return secp521r1_ecdsa_recover(ctx, &pkout, &rs, msg64);
    case J_MUSIG_AGG: return secp521r1_musig_pubkey_agg(ctx, &pkout, &cache, pks, 2);
    case J_ECDSA_SIGN: return secp521r1_ecdsa_sign(ctx, &es, msg64, sk, NULL, NULL);
    case J_PUBKEY_CREATE: return secp521r1_ec_pubkey_create(ctx, &pkout, sk);
    }
    return 0;
}

/* ---- method "paint" ---- */
static long paint_depth(int which, int *ret) {
    volatile unsigned char *sp; long k, low = -1;
    GET_SP(sp);
    for (k = 512; k < PAINT; k++) sp[-k] = 0xa5;
    *ret = run_job(which);
    for (k = PAINT - 1; k >= 512; k--) if (sp[-k] != 0xa5) { low = k; break; }
    return low;
}

/* ---- method "guard" ---- */
static volatile int g_which, g_ret; static volatile size_t g_pad;
static void *thr(void *arg) {
    volatile char *pad = (volatile char *)alloca(g_pad + 16); size_t i; (void)arg;
    for (i = 0; i < g_pad; i += 256) pad[i] = 1;
    pad[g_pad] = 1;
    g_ret = run_job(g_which);
    return NULL;
}
static int survives(int which, size_t pad) {
    pid_t pid = fork(); int st = 0;
    if (pid == 0) {
        pthread_t t; pthread_attr_t a;
        char *mem = (char *)mmap(NULL, STK + 4096, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
        if (mem == (char *)MAP_FAILED || mprotect(mem, 4096, PROT_NONE) != 0) _exit(3);
        pthread_attr_init(&a); pthread_attr_setstack(&a, mem + 4096, STK);
        g_which = which; g_pad = pad; g_ret = 0;
        if (pthread_create(&t, &a, thr, NULL) != 0) _exit(3);
        pthread_join(t, NULL); _exit(g_ret ? 0 : 2);
    }
    waitpid(pid, &st, 0);
    if (WIFEXITED(st) && WEXITSTATUS(st) == 3) { printf("set-up of a trial failed\n"); exit(1); }
    return WIFEXITED(st) && WEXITSTATUS(st) == 0;
}
static size_t max_pad(int which) { size_t lo = 0, hi = STK; while (hi - lo > 8) { size_t mid = (lo + hi) / 2; if (survives(which, mid)) lo = mid; else hi = mid; } return lo; }

int main(int argc, char **argv) {
    int i, r, guard = argc > 1 && strcmp(argv[1], "guard") == 0; unsigned char sig132[132]; int recid; size_t base = 0;
    for (i = 0; i < 66; i++) { sk[i] = (unsigned char)(i * 7 + 3); skb[i] = (unsigned char)(i * 5 + 9); }
    sk[0] = 0; skb[0] = 0;
    for (i = 0; i < 32; i++) msg[i] = (unsigned char)i;
    for (i = 0; i < 64; i++) msg64[i] = (unsigned char)(i * 3);
    ctx = secp521r1_context_create(SECP521R1_CONTEXT_NONE);
    r = secp521r1_keypair_create(ctx, &kp, sk) && secp521r1_keypair_pub(ctx, &pk, &kp) && secp521r1_ec_pubkey_create(ctx, &pkb, skb)
        && secp521r1_schnorrsig_sign(ctx, sig, msg, 32, &kp, NULL) && secp521r1_ecdsa_sign(ctx, &es, msg64, sk, NULL, NULL)
        && secp521r1_ecdsa_sign_recoverable(ctx, &rs, msg64, sk, NULL, NULL);
    (void)sig132; (void)recid;
    if (!r) { printf("set-up failed\n"); return 1; }
    pks[0] = &pk; pks[1] = &pkb;
    if (guard) { base = max_pad(J_EMPTY); printf("  method guard: largest pad with which the empty function returns: %lu of %d bytes\n", (unsigned long)base, STK); }
    for (i = 1; i < J_COUNT; i++) {
        if (guard) { size_t p = max_pad(i); printf("  guard  %-38s %6lu bytes\n", names[i], (unsigned long)(base - p)); }
        else { int ret = 0; long d = paint_depth(i, &ret); printf("  paint  %-38s %6ld bytes (returned %d)\n", names[i], d, ret); if (!ret) return 1; }
    }
    return 0;
}
