#include <stdlib.h>
#include "model.h"
unsigned long long g_cnt[NKIND][2][NSITE], g_muldi3[NSITE], g_mulsi3[NSITE], g_carry[NSITE];

/* libgcc/config/microblaze/mulsi3.S L44-74, one counter step per executed instruction. */
static unsigned long mb_mulsi3(uint32_t r5, uint32_t r6, uint32_t *res) {
    uint32_t r3, r4, r7; unsigned long c = 0;
    r3 = 0; c++;                                        /* L46  add   r3,r0,r0 */
    c++; if (r5 == 0) { c += 2; *res = 0; return c; }   /* L47  BEQI  r5 -> L72 rtsd, L73 addi (delay slot) */
    c++; if (r6 == 0) { c += 2; *res = 0; return c; }   /* L48  BEQI  r6 -> L72, L73 */
    c++;                                                /* L49  BGEId r5,$L_R5_Pos */
    r4 = r5 ^ r6; c++;                                  /* L50  XOR   r4,r5,r6 (delay slot, always runs) */
    if ((int32_t)r5 < 0) { r5 = 0u - r5; c++; }         /* L51  RSUBI r5,r5,0 */
    c++;                                                /* L53  BGEI  r6,$L_R6_Pos */
    if ((int32_t)r6 < 0) { r6 = 0u - r6; c++; }         /* L54  RSUBI r6,r6,0 */
    c++;                                                /* L56  bri   $L1 */
    for (;;) {
        r7 = r6 & 1u; r6 >>= 1; c += 2;                 /* L60  srl r6,r6 ; L61 addc r7,r0,r0 */
        c++;                                            /* L62  beqi  r7,$L2 */
        if (r7 == 0) { r5 += r5; c++; continue; }       /* L58  add   r5,r5,r5 */
        c++;                                            /* L63  bneid r6,$L2 */
        r3 += r5; c++;                                  /* L64  add   r3,r3,r5 (delay slot, always runs) */
        if (r6 != 0) { r5 += r5; c++; continue; }       /* L58 */
        break;
    }
    c++;                                                /* L65  blti  r4,$L_NegateResult */
    if ((int32_t)r4 < 0) r3 = 0u - r3;                  /* L69-70 rtsd ; rsub r3,r3,r0 (delay slot) */
    c += 2;                                             /* L66-67 or L69-70: rtsd and its delay slot */
    *res = r3; return c;
}
static unsigned bitlen(uint32_t x) { unsigned n = 0; while (x) { n++; x >>= 1; } return n; }
/* libgcc/config/lm32/_mulsi3.c L29-48: if (a == 0) return 0; while (b != 0) {...; b >>= 1;} */
static unsigned long lm32_iters(uint32_t a, uint32_t b) { return a == 0 ? 0 : bitlen(b); }
/* libgcc/config/nios2/lib2-mul.c L27-42: cnt = a; while (cnt) {...; cnt >>= 1;} */
static unsigned long nios2_iters(uint32_t a, uint32_t b) { (void)b; return bitlen(a); }

uint32_t model_mulsi3(int site, uint32_t a, uint32_t b) {
    uint32_t r0, r1;
    g_mulsi3[site]++;
    g_cnt[0][0][site] += mb_mulsi3(a, b, &r0); g_cnt[0][1][site] += mb_mulsi3(b, a, &r1);
    if (r0 != a * b || r1 != a * b) abort();
    g_cnt[1][0][site] += lm32_iters(a, b);  g_cnt[1][1][site] += lm32_iters(b, a);
    g_cnt[2][0][site] += nios2_iters(a, b); g_cnt[2][1][site] += nios2_iters(b, a);
    return a * b;
}
/* libgcc/libgcc2.c L528-538 (__muldi3) with include/longlong.h L1661-1683 (plain-C umul_ppmm), W_TYPE_SIZE 32. */
uint64_t model_muldi3(int site, uint64_t u, uint64_t v) {
    uint32_t ulo = (uint32_t)u, uhi = (uint32_t)(u >> 32), vlo = (uint32_t)v, vhi = (uint32_t)(v >> 32);
    uint32_t ul = ulo & 0xffffu, uh = ulo >> 16, vl = vlo & 0xffffu, vh = vlo >> 16;
    uint32_t x0, x1, x2, x3, w0, w1; uint64_t w;
    g_muldi3[site]++;
    x0 = model_mulsi3(site, ul, vl);            /* __x0 = (UWtype) __ul * __vl; */
    x1 = model_mulsi3(site, ul, vh);            /* __x1 = (UWtype) __ul * __vh; */
    x2 = model_mulsi3(site, uh, vl);            /* __x2 = (UWtype) __uh * __vl; */
    x3 = model_mulsi3(site, uh, vh);            /* __x3 = (UWtype) __uh * __vh; */
    x1 += x0 >> 16;
    x1 += x2;
    if (x1 < x2) { x3 += 0x10000u; g_carry[site]++; }
    w1 = x3 + (x1 >> 16);
    w0 = ((x1 & 0xffffu) << 16) + (x0 & 0xffffu);
    w1 += model_mulsi3(site, ulo, vhi) + model_mulsi3(site, uhi, vlo);   /* libgcc2.c L534-535 */
    w = ((uint64_t)w1 << 32) | w0;
    if (w != u * v) abort();
    return w;
}
