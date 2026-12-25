/*
 * Paired stack-reuse probe for pinned mit-plv/fiat-crypto fiat-c/src/p448_solinas_32.c
 * (commit 321c4f02cdf48c55be224410468810315a126455, blob 6cb486f5e4c4b6eae3939761af8522f70a72d49d).
 *
 * Build:
 *   gcc -std=c11 -O2 -fno-stack-protector -I<dir-with-p448_solinas_32.c> probe_carry_mul.c -o probe
 *
 * Secret inputs live strictly in static storage, never on the caller stack.
 * Both CONTROL (omitting wrap_carry_mul) and TARGET (calling wrap_carry_mul)
 * poison a 4096-byte stack frame with 0xA5, execute the call, and scan the
 * reused stack frame for raw 64-bit zero-extended limbs and direct pairwise
 * limb products arg1[i] * arg2[j].
 */
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include "p448_solinas_32.c"

static fiat_p448_loose_field_element SECRET_A = {
    0x0a1b2c31u, 0x0b2c3d42u, 0x0c3d4e53u, 0x0d4e5f64u,
    0x0e5f6075u, 0x0f607186u, 0x01718297u, 0x028293a8u,
    0x0393a4b9u, 0x04a4b5cau, 0x05b5c6dbu, 0x06c6d7ecu,
    0x07d7e8fdu, 0x08e8f90eu, 0x09f90a1fu, 0x0a0a1b20u
};

static fiat_p448_loose_field_element SECRET_B = {
    0x0f1e2d3cu, 0x0e2d3c4bu, 0x0d3c4b5au, 0x0c4b5a69u,
    0x0b5a6978u, 0x0a697887u, 0x09788796u, 0x088796a5u,
    0x0796a5b4u, 0x06a5b4c3u, 0x05b4c3d2u, 0x04c3d2e1u,
    0x03d2e1f0u, 0x02e1f00fu, 0x01f00f1eu, 0x0e0f1e2du
};

static fiat_p448_tight_field_element OUT_BUF;
static uint8_t CAPTURED[4096];

__attribute__((noinline, noipa))
static void poison_stack(void) {
    volatile uint8_t buf[4096];
    for (size_t i = 0; i < sizeof(buf); i++) {
        buf[i] = 0xA5u;
    }
}

__attribute__((noinline, noipa))
static void wrap_carry_mul(fiat_p448_tight_field_element out1,
                           const fiat_p448_loose_field_element arg1,
                           const fiat_p448_loose_field_element arg2) {
    fiat_p448_carry_mul(out1, arg1, arg2);
}

__attribute__((noinline, noipa))
static void nop_target(void) {
    __asm__ volatile("" ::: "memory");
}

__attribute__((noinline, noipa))
static void capture_stack(void) {
    volatile uint8_t buf[4096];
    for (size_t i = 0; i < sizeof(buf); i++) {
        CAPTURED[i] = buf[i];
    }
}

static size_t count_u64_hits(uint64_t needle) {
    size_t hits = 0;
    for (size_t i = 0; i + 8 <= sizeof(CAPTURED); i += 8) {
        uint64_t v = 0;
        memcpy(&v, &CAPTURED[i], 8);
        if (v == needle) hits++;
    }
    return hits;
}

static void report_scan(const char *label) {
    size_t non_poison = 0;
    for (size_t i = 0; i < sizeof(CAPTURED); i++) {
        if (CAPTURED[i] != 0xA5u) non_poison++;
    }

    size_t limb_a_distinct = 0, limb_b_distinct = 0;
    size_t prod_hits = 0, distinct_prods = 0;

    for (size_t i = 0; i < 16; i++) {
        if (count_u64_hits((uint64_t)SECRET_A[i]) > 0) limb_a_distinct++;
        if (count_u64_hits((uint64_t)SECRET_B[i]) > 0) limb_b_distinct++;
    }
    for (size_t i = 0; i < 16; i++) {
        for (size_t j = 0; j < 16; j++) {
            uint64_t p = (uint64_t)SECRET_A[i] * (uint64_t)SECRET_B[j];
            size_t h = count_u64_hits(p);
            if (h > 0) {
                prod_hits += h;
                distinct_prods++;
            }
        }
    }

    printf("[%s] non_poison_bytes=%zu limb_a_distinct=%zu/16 limb_b_distinct=%zu/16 "
           "direct_prod_hits=%zu(distinct=%zu)\n",
           label, non_poison, limb_a_distinct, limb_b_distinct,
           prod_hits, distinct_prods);
}

int main(void) {
    poison_stack();
    nop_target();
    capture_stack();
    report_scan("CONTROL");

    poison_stack();
    wrap_carry_mul(OUT_BUF, SECRET_A, SECRET_B);
    capture_stack();
    report_scan("TARGET ");

    printf("OUT_BUF:");
    for (size_t i = 0; i < 16; i++) printf(" %08x", OUT_BUF[i]);
    printf("\n");
    return 0;
}
