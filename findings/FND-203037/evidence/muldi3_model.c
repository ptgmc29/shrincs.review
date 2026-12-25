/* Exact C of libgcc2.c L_muldi3 + generic umul_ppmm (GCC 13.3 include/longlong.h:1659-1684),
   which is what mcore libgcc links (longlong.h has no mcore section; t-mcore asm helpers are div/mod only).
   Instrumented: count calls and how often the carry branch (mcore asm: cmphs r7,r6 ; jbt .L2) falls through. */
typedef unsigned int u32; typedef unsigned long long u64; typedef long long s64;
unsigned long g_muldi3_calls, g_carry_taken;
s64 __muldi3(s64 u, s64 v) {
    u32 ulo = (u32)(u64)u, uhi = (u32)((u64)u >> 32), vlo = (u32)(u64)v, vhi = (u32)((u64)v >> 32);
    u32 x0, x1, x2, x3, ul = ulo & 0xffff, uh = ulo >> 16, vl = vlo & 0xffff, vh = vlo >> 16, w1, w0;
    g_muldi3_calls++;
    x0 = ul * vl; x1 = ul * vh; x2 = uh * vl; x3 = uh * vh;
    x1 += x0 >> 16;
    x1 += x2;
    if (x1 < x2) { x3 += 0x10000u; g_carry_taken++; }
    w1 = x3 + (x1 >> 16);
    w0 = (x1 << 16) + (x0 & 0xffff);
    w1 += ulo * vhi + uhi * vlo;
    return (s64)(((u64)w1 << 32) | w0);
}
