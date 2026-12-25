/* Instruction-level model of GCC 13.3.0 libgcc/config/xtensa/lib1funcs.S
 * __umulsidi3 for an Xtensa core with MUL16 and MUL32 but no MUL32_HIGH
 * (LX106 / ESP8266), windowed ABI, little endian, and of libgcc2.c __muldi3
 * (which calls __umulsidi3 through longlong.h's __builtin_umulsidi3).
 * Each bgeu that sees a carry falls through to one extra addi.
 * Counters: calls, executed helper instructions, carries (fall-throughs). */
#ifndef XT_HELPERS_H
#define XT_HELPERS_H
#include <stdint.h>
extern unsigned long long xt_calls, xt_insns, xt_carries;
#ifndef XT_MUTANT
#define XT_MUTANT 0
#endif
static uint64_t xt_umulsidi3(uint32_t a2, uint32_t a3) {
    uint32_t a2h = a2 >> 16, a3h = a3 >> 16;          /* srli, srli          */
    uint32_t a6, a11, a9, wh;
    unsigned n = 1 /*entry*/ + 2;
    a6  = (a2 & 0xffff) * (a3h & 0xffff);             /* mul16u pp1          */
    a11 = (a2h & 0xffff) * (a3 & 0xffff);             /* mul16u pp2          */
    a9 = 0;                                           /* movi                */
    a6 += a11;                                        /* add                 */
    n += 5;                                           /* 2 mul16u, movi, add, bgeu */
    if (!(a6 >= a11)) { a9 += 1; n += 1; xt_carries++; } /* bgeu 1f; addi    */
    a9 = (uint32_t)((((uint64_t)a9 << 32) | a6) >> 16); /* ssai 16; src      */
    n += 2;
    a11 = (a2 & 0xffff) * (a3 & 0xffff);              /* mul16u pp0          */
    a6 <<= 16;                                        /* sll                 */
    a6 += a11;                                        /* add                 */
    n += 4;                                           /* mul16u, sll, add, bgeu */
    if (!(a6 >= a11)) { if (!XT_MUTANT) a9 += 1; n += 1; xt_carries++; }
    wh = (a2h & 0xffff) * (a3h & 0xffff);             /* mul16u pp3          */
    wh += a9;                                         /* add                 */
    n += 4;                                           /* mul16u, add, mov, retw */
    xt_calls++; xt_insns += n;
    return ((uint64_t)wh << 32) | a6;
}
/* libgcc2.c __muldi3: w = __umulsidi3(lo,lo); w.high += lo*hi + hi*lo (mull). */
static int64_t xt_muldi3(int64_t u, int64_t v) {
    uint32_t ul = (uint32_t)u, uh = (uint32_t)((uint64_t)u >> 32);
    uint32_t vl = (uint32_t)v, vh = (uint32_t)((uint64_t)v >> 32);
    uint64_t w = xt_umulsidi3(ul, vl);
    uint32_t hi = (uint32_t)(w >> 32) + (ul * vh + uh * vl);
    return (int64_t)(((uint64_t)hi << 32) | (uint32_t)w);
}
#define P521_MULS(x, y) xt_muldi3((int64_t)(x), (int64_t)(y))
#define P521_MULU(x, y) xt_umulsidi3((uint32_t)(x), (uint32_t)(y))
#endif
