/* Reproducer: p521_scalar_add (p521/src/scalar_impl.h:252-267) leaves
 * unzeroed compiler-spilled output and unreduced-sum secret words on the dead
 * stack after secp521r1_ec_seckey_tweak_add and secp521r1_hd_derive_priv return
 * under GCC -O3 (INT128 and INT64) and Clang -O2/-O3 (-DUSE_FORCE_WIDEMUL_INT64).
 *
 * Build against unmodified p521/src/secp521r1.c (separate TU) plus
 * precomputed_ecmult.c and precomputed_ecmult_gen.c. Strict C89 on x86_64 Linux.
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "secp521r1.h"
#include "secp521r1_hd.h"

/* NIST P-521 order n in little-endian 64-bit limbs (p521/src/curves/secp521r1.h:62). */
static const uint64_t P521_N[9] = {
    0xbb6fb71e91386409ULL, 0x3bb5c9b8899c47aeULL,
    0x7fcc0148f709a5d0ULL, 0x51868783bf2f966bULL,
    0xfffffffffffffffaULL, 0xffffffffffffffffULL,
    0xffffffffffffffffULL, 0xffffffffffffffffULL,
    0x00000000000001ffULL
};

static uint64_t g_rng = 0x9e3779b97f4a7c15ULL;
static uint64_t next_u64(void) {
    uint64_t z = (g_rng += 0x9e3779b97f4a7c15ULL);
    z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL;
    z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL;
    return z ^ (z >> 31);
}

static void fill_scalar_be(unsigned char out[66]) {
    int i;
    for (i = 0; i < 66; i++) {
        out[i] = (unsigned char)(next_u64() & 0xffu);
    }
    /* Keep strictly < n and non-zero with dense bytes. */
    out[0] &= 0x01u;
    if (out[0] == 0x01u && out[1] == 0xffu) out[1] = 0xfeu;
    out[65] |= 0x01u;
}

static void be66_to_le9(uint64_t d[9], const unsigned char b[66]) {
    int i, j;
    for (i = 0; i < 8; i++) {
        uint64_t v = 0;
        int base = 66 - 8 * (i + 1);
        for (j = 0; j < 8; j++) {
            v = (v << 8) | (uint64_t)b[base + j];
        }
        d[i] = v;
    }
    d[8] = ((uint64_t)b[0] << 8) | (uint64_t)b[1];
}

static int add_raw9(uint64_t raw[9], const uint64_t a[9], const uint64_t b[9]) {
    uint64_t carry = 0;
    int i;
    for (i = 0; i < 9; i++) {
        uint64_t s1 = a[i] + b[i];
        uint64_t c1 = (s1 < a[i]) ? 1ULL : 0ULL;
        uint64_t s2 = s1 + carry;
        uint64_t c2 = (s2 < s1) ? 1ULL : 0ULL;
        raw[i] = s2;
        carry = c1 + c2;
    }
    /* Check if raw >= n (wraps mod n). */
    for (i = 8; i >= 0; i--) {
        if (raw[i] > P521_N[i]) return 1;
        if (raw[i] < P521_N[i]) return 0;
    }
    return 1;
}

static int dense64(uint64_t w) {
    int nz = 0, i;
    for (i = 0; i < 8; i++) {
        if (((w >> (8 * i)) & 0xffULL) != 0ULL) nz++;
    }
    return nz >= 6;
}

/* Dedicated 256 KB stack switched via inline asm (x86_64 SysV ABI). */
#define STACK_SZ (256 * 1024)
static unsigned char g_stack[STACK_SZ + 64];

typedef void (*stack_fn)(void *arg);

static void run_on_poisoned_stack(stack_fn fn, void *arg) {
    unsigned char *top = (unsigned char *)((uintptr_t)(g_stack + STACK_SZ) & ~(uintptr_t)15);
    memset(g_stack, 0xa5, sizeof(g_stack));
    __asm__ __volatile__(
        "movq %%rsp, %%r12\n\t"
        "movq %%rdx, %%rsp\n\t"
        "call *%%rsi\n\t"
        "movq %%r12, %%rsp\n\t"
        : "+D"(arg), "+S"(fn), "+d"(top)
        :
        : "rax", "rcx", "r8", "r9", "r10", "r11", "r12", "cc", "memory"
    );
}

static int stack_contains_u64(uint64_t needle) {
    size_t off;
    if (!dense64(needle)) return 0;
    for (off = 0; off + 8 <= STACK_SZ; off += 8) {
        uint64_t v;
        memcpy(&v, g_stack + off, 8);
        if (v == needle) return 1;
    }
    return 0;
}

typedef struct {
    const secp521r1_context *ctx;
    unsigned char sec[66];
    unsigned char twk[66];
    int ret;
} tweak_arg;

static void call_tweak_add(void *p) {
    tweak_arg *a = (tweak_arg *)p;
    a->ret = secp521r1_ec_seckey_tweak_add(a->ctx, a->sec, a->twk);
}

typedef struct {
    const secp521r1_context *ctx;
    secp521r1_hd_xpriv parent;
    secp521r1_hd_xpriv child;
    uint32_t index;
    int ret;
} hd_arg;

static void call_hd_derive(void *p) {
    hd_arg *a = (hd_arg *)p;
    a->ret = secp521r1_hd_derive_priv(a->ctx, &a->child, &a->parent, a->index);
}

int main(int argc, char **argv) {
    int trials = (argc > 1) ? atoi(argv[1]) : 200;
    secp521r1_context *ctx = secp521r1_context_create(SECP521R1_CONTEXT_SIGN);
    int t, k;
    int twk_any_out = 0, twk_any_raw = 0, twk_word_out[8] = {0}, twk_word_raw[8] = {0};
    int twk_nowrap = 0, twk_w0_nowrap = 0, twk_w0_wrap = 0;
    int hd_h_any_out = 0, hd_h_any_raw = 0, hd_h_w4_raw = 0, hd_h_w4_out = 0;
    int hd_n_any_out = 0, hd_n_any_raw = 0, hd_n_w4_raw = 0, hd_n_w4_out = 0;

    if (!ctx) return 2;

    /* 1. secp521r1_ec_seckey_tweak_add */
    for (t = 0; t < trials; t++) {
        tweak_arg ta;
        uint64_t a_le[9], b_le[9], raw_le[9], out_le[9];
        int wraps, any_o = 0, any_r = 0;
        ta.ctx = ctx;
        fill_scalar_be(ta.sec);
        fill_scalar_be(ta.twk);
        be66_to_le9(a_le, ta.sec);
        be66_to_le9(b_le, ta.twk);
        wraps = add_raw9(raw_le, a_le, b_le);

        run_on_poisoned_stack(call_tweak_add, &ta);
        if (ta.ret != 1) continue;
        be66_to_le9(out_le, ta.sec);

        if (!wraps) twk_nowrap++;
        for (k = 0; k < 8; k++) {
            int ho = stack_contains_u64(out_le[k]);
            int hr = stack_contains_u64(raw_le[k]);
            if (ho) { twk_word_out[k]++; any_o = 1; }
            if (hr) { twk_word_raw[k]++; any_r = 1; }
            if (k == 0 && ho) {
                if (!wraps) twk_w0_nowrap++;
                else twk_w0_wrap++;
            }
        }
        if (any_o) twk_any_out++;
        if (any_r) twk_any_raw++;
    }

    /* 2. secp521r1_hd_derive_priv (hardened & normal) */
    for (t = 0; t < trials; t++) {
        int mode;
        for (mode = 0; mode < 2; mode++) {
            hd_arg ha;
            unsigned char seed[64], p_sec[66], c_sec[66];
            uint64_t p_le[9], c_le[9], raw4_alt[9];
            int i;
            for (i = 0; i < 64; i++) seed[i] = (unsigned char)(next_u64() & 0xffu);
            ha.ctx = ctx;
            if (!secp521r1_hd_master(ctx, &ha.parent, seed, 64)) continue;
            ha.index = mode ? (0x80000000u | (uint32_t)t) : (uint32_t)t;

            run_on_poisoned_stack(call_hd_derive, &ha);
            if (ha.ret != 1) continue;
            if (!secp521r1_hd_xpriv_seckey(ctx, p_sec, &ha.parent)) continue;
            if (!secp521r1_hd_xpriv_seckey(ctx, c_sec, &ha.child)) continue;
            be66_to_le9(p_le, p_sec);
            be66_to_le9(c_le, c_sec);
            /* If sum wrapped, unreduced sum = child + n; compute raw4_alt = child + n. */
            add_raw9(raw4_alt, c_le, P521_N);
            {
                int any_o = 0, any_r = 0;
                int w4o = stack_contains_u64(c_le[4]);
                int w4r = w4o || stack_contains_u64(raw4_alt[4]);
                for (k = 0; k < 8; k++) {
                    if (stack_contains_u64(c_le[k])) any_o = 1;
                    if (stack_contains_u64(c_le[k]) || stack_contains_u64(raw4_alt[k])) any_r = 1;
                }
                if (mode) {
                    if (any_o) hd_h_any_out++;
                    if (any_r) hd_h_any_raw++;
                    if (w4o) hd_h_w4_out++;
                    if (w4r) hd_h_w4_raw++;
                } else {
                    if (any_o) hd_n_any_out++;
                    if (any_r) hd_n_any_raw++;
                    if (w4o) hd_n_w4_out++;
                    if (w4r) hd_n_w4_raw++;
                }
            }
        }
    }

    printf("trials=%d\n", trials);
    printf("tweak_add: any_out=%d/%d any_raw=%d/%d nowrap=%d w0_nowrap=%d w0_wrap=%d\n",
           twk_any_out, trials, twk_any_raw, trials, twk_nowrap, twk_w0_nowrap, twk_w0_wrap);
    printf("tweak_add_out_words: [%d,%d,%d,%d,%d,%d,%d,%d]\n",
           twk_word_out[0], twk_word_out[1], twk_word_out[2], twk_word_out[3],
           twk_word_out[4], twk_word_out[5], twk_word_out[6], twk_word_out[7]);
    printf("tweak_add_raw_words: [%d,%d,%d,%d,%d,%d,%d,%d]\n",
           twk_word_raw[0], twk_word_raw[1], twk_word_raw[2], twk_word_raw[3],
           twk_word_raw[4], twk_word_raw[5], twk_word_raw[6], twk_word_raw[7]);
    printf("hd_hard: any_out=%d/%d any_raw=%d/%d w4_out=%d/%d w4_raw=%d/%d\n",
           hd_h_any_out, trials, hd_h_any_raw, trials, hd_h_w4_out, trials, hd_h_w4_raw, trials);
    printf("hd_norm: any_out=%d/%d any_raw=%d/%d w4_out=%d/%d w4_raw=%d/%d\n",
           hd_n_any_out, trials, hd_n_any_raw, trials, hd_n_w4_out, trials, hd_n_w4_raw, trials);

    secp521r1_context_destroy(ctx);
    return 0;
}
