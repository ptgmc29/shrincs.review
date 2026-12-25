/* Cycle model of Motorola M-CORE MULT applied to the pinned libsecp521r1
 * 21x25 / INT64 code (commit 5576d1da).
 *
 * Built twice:
 *  - against the instrumented copy (repro/inst, every int64 product rewritten
 *    by instrument.py into MC_MULU / MC_MULS) with -DINSTRUMENTED;
 *  - against the untouched pinned tree (pin/p521/src) without it.
 * Both print an output digest; equal digests show the rewrite kept the results.
 *
 * MC_MULU / MC_MULS evaluate the product the way libgcc's generic __muldi3
 * does on a 32-bit target with only a 32x32->32 multiply (libgcc2.c
 * L_muldi3 + longlong.h generic umul_ppmm): four 16x16 MULTs and two
 * 32x32 cross-term MULTs. Each MULT is charged the cycle count of the GNU
 * sim/mcore model (interp.c case 0x03): 1 + 2 + one per 2 bits of rs until
 * rs is 0, i.e. 3 + ceil(bitlen(rs)/2), 3..19.
 * Which operand GCC places in rs is a register-allocation choice (mulsi3 is
 * commutative), so both assignments are measured.
 * Mode "fixed" charges every MULT the same 19 cycles: the mutation that the
 * operand-dependence check must catch.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

static uint64_t mc_cycles, mc_mults;
static int mc_rs_first = 0, mc_fixed = 0;

static unsigned mc_cost(uint32_t rs) {
    unsigned t = 0;
    if (mc_fixed) return 19;
    while (rs) { t++; rs >>= 2; }
    return 3 + t;
}
static uint32_t MULT(uint32_t a, uint32_t b) {
    mc_cycles += mc_cost(mc_rs_first ? a : b);
    mc_mults++;
    return a * b;
}
static uint64_t mc_muldi3(uint64_t u, uint64_t v) {
    uint32_t ul = (uint32_t)u, uh = (uint32_t)(u >> 32);
    uint32_t vl = (uint32_t)v, vh = (uint32_t)(v >> 32);
    uint32_t x0 = MULT(ul & 0xffff, vl & 0xffff);
    uint32_t x1 = MULT(ul & 0xffff, vl >> 16);
    uint32_t x2 = MULT(ul >> 16, vl & 0xffff);
    uint32_t x3 = MULT(ul >> 16, vl >> 16);
    uint32_t w1, w0;
    x1 += x0 >> 16;
    x1 += x2;
    if (x1 < x2) x3 += 0x10000;
    w1 = x3 + (x1 >> 16);
    w0 = (x1 << 16) + (x0 & 0xffff);
    w1 += MULT(ul, vh) + MULT(uh, vl);
    return ((uint64_t)w1 << 32) | w0;
}
#define MC_MULU(x, y) mc_muldi3((uint64_t)(uint32_t)(x), (uint64_t)(uint32_t)(y))
#define MC_MULS(x, y) ((int64_t)mc_muldi3((uint64_t)(int64_t)(int32_t)(x), (uint64_t)(int64_t)(int32_t)(y)))

#include "assumptions.h"
#include "util.h"
#include "field_impl.h"
#include "scalar_impl.h"
#include "p521_testrand.h"

typedef struct { uint64_t min, max; int distinct; uint64_t seen[4096]; int nseen; } stat_t;
static void st_init(stat_t *s) { s->min = (uint64_t)-1; s->max = 0; s->distinct = 0; s->nseen = 0; }
static void st_add(stat_t *s, uint64_t v) {
    int i;
    if (v < s->min) s->min = v;
    if (v > s->max) s->max = v;
    for (i = 0; i < s->nseen; i++) if (s->seen[i] == v) return;
    if (s->nseen < 4096) s->seen[s->nseen++] = v;
    s->distinct++;
}
static uint64_t digest = 1469598103934665603ULL;
static void dig(const unsigned char *p, size_t n) { while (n--) { digest ^= *p++; digest *= 1099511628211ULL; } }

static void rand66(unsigned char *b, int top9) {
    int i;
    for (i = 0; i < 66; i++) b[i] = (unsigned char)p521_testrand32();
    if (top9) b[0] &= 0x01; /* keep below 2^521 */
}

int main(int argc, char **argv) {
    int n = argc > 1 ? atoi(argv[1]) : 200, i;
    const char *mode = argc > 2 ? argv[2] : "sim";
    stat_t s_mul, s_sqr, s_inv, s_sinv, s_smul;
    unsigned char seed[16] = {'m','c','o','r','e','-','m','u','l','t','-','9','6','0','2','1'};
    uint64_t m_mul = 0, m_sqr = 0, m_inv = 0, m_sinv = 0, m_smul = 0;
    if (!strcmp(mode, "rs-first")) mc_rs_first = 1;
    if (!strcmp(mode, "fixed")) mc_fixed = 1;
    p521_testrand_seed(seed);
    st_init(&s_mul); st_init(&s_sqr); st_init(&s_inv); st_init(&s_sinv); st_init(&s_smul);
    for (i = 0; i < n; i++) {
        unsigned char ba[66], bb[66], out[66];
        p521_fe a, b, r;
        p521_scalar k, x, sr;
        int of;
        uint64_t c0, m0;
        rand66(ba, 1); rand66(bb, 1);
        p521_fe_set_bytes_mod(&a, ba);
        p521_fe_set_bytes_mod(&b, bb);
        c0 = mc_cycles; m0 = mc_mults; p521_fe_mul(&r, &a, &b); st_add(&s_mul, mc_cycles - c0); m_mul = mc_mults - m0;
        p521_fe_normalize(&r); p521_fe_get_bytes(out, &r); dig(out, 66);
        c0 = mc_cycles; m0 = mc_mults; p521_fe_sqr(&r, &a); st_add(&s_sqr, mc_cycles - c0); m_sqr = mc_mults - m0;
        p521_fe_normalize(&r); p521_fe_get_bytes(out, &r); dig(out, 66);
        c0 = mc_cycles; m0 = mc_mults; p521_fe_inv(&r, &a); st_add(&s_inv, mc_cycles - c0); m_inv = mc_mults - m0;
        p521_fe_normalize(&r); p521_fe_get_bytes(out, &r); dig(out, 66);
        rand66(ba, 1); rand66(bb, 1);
        p521_scalar_set_b66(&k, ba, &of); p521_scalar_set_b66(&x, bb, &of);
        if (p521_scalar_is_zero(&k)) continue;
        c0 = mc_cycles; m0 = mc_mults; p521_scalar_inverse(&sr, &k); st_add(&s_sinv, mc_cycles - c0); m_sinv = mc_mults - m0;
        p521_scalar_get_b66(out, &sr); dig(out, 66);
        c0 = mc_cycles; m0 = mc_mults; p521_scalar_mul(&sr, &k, &x); st_add(&s_smul, mc_cycles - c0); m_smul = mc_mults - m0;
        p521_scalar_get_b66(out, &sr); dig(out, 66);
    }
    printf("mode=%s inputs=%d\n", mode, n);
#ifdef INSTRUMENTED
    printf("%-20s %8s %10s %10s %8s\n", "function", "MULTs", "min_cyc", "max_cyc", "distinct");
    printf("%-20s %8llu %10llu %10llu %8d\n", "p521_fe_mul", (unsigned long long)m_mul, (unsigned long long)s_mul.min, (unsigned long long)s_mul.max, s_mul.distinct);
    printf("%-20s %8llu %10llu %10llu %8d\n", "p521_fe_sqr", (unsigned long long)m_sqr, (unsigned long long)s_sqr.min, (unsigned long long)s_sqr.max, s_sqr.distinct);
    printf("%-20s %8llu %10llu %10llu %8d\n", "p521_fe_inv", (unsigned long long)m_inv, (unsigned long long)s_inv.min, (unsigned long long)s_inv.max, s_inv.distinct);
    printf("%-20s %8llu %10llu %10llu %8d\n", "p521_scalar_inverse", (unsigned long long)m_sinv, (unsigned long long)s_sinv.min, (unsigned long long)s_sinv.max, s_sinv.distinct);
    printf("%-20s %8llu %10llu %10llu %8d\n", "p521_scalar_mul", (unsigned long long)m_smul, (unsigned long long)s_smul.min, (unsigned long long)s_smul.max, s_smul.distinct);
    {
        int spread = s_mul.max > s_mul.min && s_sqr.max > s_sqr.min && s_inv.max > s_inv.min
                  && s_sinv.max > s_sinv.min && s_smul.max > s_smul.min;
        printf("CHECK operand-dependent MULT cycles in all five functions: %s\n", spread ? "PASS" : "FAIL");
        printf("digest %016llx\n", (unsigned long long)digest);
        return spread ? 0 : 1;
    }
#else
    printf("digest %016llx\n", (unsigned long long)digest);
    return 0;
#endif
}
