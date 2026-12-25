#include <stdint.h>
typedef unsigned __int128 u128_t;

volatile uint64_t g_calls = 0;
volatile uint64_t g_signed_steps = 0;
volatile uint64_t g_unsigned_steps = 0;
volatile int g_counting = 0;

static inline uint64_t steps_unsigned(uint64_t rs1) {
    if (rs1 == 0) return 1;
    int msb = 63 - __builtin_clzll(rs1);
    return (uint64_t)(msb / 2 + 1);
}

static inline uint64_t steps_signed(uint64_t rs1) {
    uint64_t x = ((int64_t)rs1 < 0) ? ~rs1 : rs1;
    if (x == 0) return 1;
    int msb = 63 - __builtin_clzll(x);
    return (uint64_t)(msb / 2 + 1);
}

#ifdef __sparc__
/* Exact 6 MULX rs1 operands from sparc64-linux-gnu-gcc 12.2.0 libgcc.a _muldi3.o <__multi3>:
 *   0x0c: mulx %g4, %g1, %i1   rs1 = (uint32_t)v_lo
 *   0x14: mulx %g3, %g4, %g5   rs1 = (uint32_t)(u_lo >> 32)
 *   0x30: mulx %g4, %i5, %g4   rs1 = (uint32_t)u_lo
 *   0x34: mulx %g3, %i5, %i5   rs1 = (uint32_t)(u_lo >> 32)
 *   0x5c: mulx %g1, %i2, %g1   rs1 = u_lo
 *   0x60: mulx %i0, %i3, %i0   rs1 = u_hi
 */
u128_t __multi3(u128_t u, u128_t v) {
    uint64_t u_lo = (uint64_t)u;
    uint64_t u_hi = (uint64_t)(u >> 64);
    uint64_t v_lo = (uint64_t)v;
    uint64_t v_hi = (uint64_t)(v >> 64);

    if (g_counting) {
        uint64_t r0 = (uint32_t)v_lo;
        uint64_t r1 = (uint32_t)(u_lo >> 32);
        uint64_t r2 = (uint32_t)u_lo;
        uint64_t r3 = r1;
        uint64_t r4 = u_lo;
        uint64_t r5 = u_hi;
        g_calls++;
        g_unsigned_steps += steps_unsigned(r0) + steps_unsigned(r1) + steps_unsigned(r2)
                          + steps_unsigned(r3) + steps_unsigned(r4) + steps_unsigned(r5);
        g_signed_steps   += steps_signed(r0)   + steps_signed(r1)   + steps_signed(r2)
                          + steps_signed(r3)   + steps_signed(r4)   + steps_signed(r5);
    }

    uint64_t a0 = (uint32_t)u_lo, a1 = u_lo >> 32;
    uint64_t b0 = (uint32_t)v_lo, b1 = v_lo >> 32;
    uint64_t p00 = a0 * b0;
    uint64_t p01 = a0 * b1;
    uint64_t p10 = a1 * b0;
    uint64_t p11 = a1 * b1;
    uint64_t mid = (p00 >> 32) + (uint32_t)p01 + (uint32_t)p10;
    uint64_t lo = (mid << 32) | (uint32_t)p00;
    uint64_t hi = p11 + (p01 >> 32) + (p10 >> 32) + (mid >> 32) + (u_lo * v_hi) + (u_hi * v_lo);
    return ((u128_t)hi << 64) | lo;
}
#endif
