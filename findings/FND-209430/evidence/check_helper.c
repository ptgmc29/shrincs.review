/* Checks the __umulsidi3/__muldi3 model against exact C products and shows
 * that the executed-instruction count depends on the operand values. */
#include <stdio.h>
#include "xt_helpers.h"
unsigned long long xt_calls, xt_insns, xt_carries;
static uint64_t s = 0x9e3779b97f4a7c15ULL;
static uint64_t rnd(void) { s ^= s << 13; s ^= s >> 7; s ^= s << 17; return s; }
int main(void) {
    unsigned long i, bad = 0, n = 0, hist[3] = {0,0,0};
    uint32_t edge[] = {0,1,2,0xffff,0x10000,0x7fffffff,0x80000000u,0xffffffffu,0x3fffffff,0xc0000001u,0x1ffffff};
    unsigned a, b;
    for (a = 0; a < sizeof edge/4; a++) for (b = 0; b < sizeof edge/4; b++) {
        uint64_t r = xt_umulsidi3(edge[a], edge[b]); n++;
        if (r != (uint64_t)edge[a] * edge[b]) bad++;
    }
    for (i = 0; i < 2000000; i++) {
        uint32_t x = (uint32_t)rnd(), y = (uint32_t)rnd();
        unsigned long long c0 = xt_carries;
        int64_t sx = (int32_t)rnd(), sy = (int32_t)rnd();
        if (xt_umulsidi3(x, y) != (uint64_t)x * y) bad++;
        hist[xt_carries - c0]++;
        if (xt_muldi3(sx, sy) != sx * sy) bad++;
        n += 2;
    }
    printf("pairs checked: %lu, mismatches: %lu\n", n, bad);
    printf("__umulsidi3 carries per call over 2,000,000 random pairs: 0:%lu 1:%lu 2:%lu\n", hist[0], hist[1], hist[2]);
    { unsigned long long i0; xt_insns = 0; xt_umulsidi3(3, 5); i0 = xt_insns; xt_insns = 0;
      xt_umulsidi3(0xffffffffu, 0xffffffffu);
      printf("insns: 3*5 -> %llu, 0xffffffff*0xffffffff -> %llu\n", i0, xt_insns); }
    return bad != 0;
}
