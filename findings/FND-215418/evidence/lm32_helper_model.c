/* L10-lm32-nomul-fe-mul. Instruction counts of GCC 13.3 libgcc helpers for lm32-elf, DEFAULT multilib (no multiplier,
   no barrel shifter), as cc1 assembles them at -O2 (muldi3.s, mulsi3.s); checked pair by pair against lm32interp.py.
   __muldi3(u,v) [big-endian u=(r1,r2), v=(r3,r4)] = 89 own insns (+2 when the umul_ppmm carry 'bgeu' falls through)
     + __mulsi3(ul,vl) + __mulsi3(uh,vl) + __mulsi3(uh,vh) + __mulsi3(ul,vh)       (16-bit halves of the low words)
     + __mulsi3(u.lo, v.hi) + __mulsi3(v.lo, u.hi) + 4x __lshrsi3(.,16) + 1x __ashlsi3(.,16) (24 insns each, value-free).
   __mulsi3(a,b) (config/lm32/_mulsi3.c): a==0 -> 4; b==0 -> 5; else 5 + 5*bitlen(b) + popcount(b).
   Products are computed without '*' so this file can replace __muldi3/__mulsi3 on rv32 without M. */
typedef unsigned int u32; typedef unsigned long long u64;
unsigned long g_calls, g_ins, g_ins_swap;
static unsigned bitlen(u32 b) { unsigned n = 0; while (b) { n++; b >>= 1; } return n; }
static unsigned popc(u32 b) { unsigned n = 0; while (b) { n += b & 1; b >>= 1; } return n; }
unsigned cnt_mulsi3(u32 a, u32 b) { if (a == 0) return 4; if (b == 0) return 5; return 5 + 5 * bitlen(b) + popc(b); }
unsigned cnt_muldi3(u64 u, u64 v) {
    u32 ulo = (u32)u, uhi = (u32)(u >> 32), vlo = (u32)v, vhi = (u32)(v >> 32);
    u32 ul = ulo & 0xffff, uh = ulo >> 16, vl = vlo & 0xffff, vh = vlo >> 16;
    u32 x0, x1, x2, x3; unsigned c;
    x0 = 0; x1 = 0; x2 = 0; x3 = 0;
    { u64 t; t = (u64)0; (void)t; }
    /* umul_ppmm generic: x0=ul*vl, x1=ul*vh, x2=uh*vl, x3=uh*vh; x1 += x0>>16; x1 += x2; carry if x1 < x2 */
    { u32 p0 = 0, p1 = 0, p2 = 0; u32 i;
      for (i = 0; i < 16; i++) { if ((vl >> i) & 1) { p0 += ul << i; p2 += uh << i; } if ((vh >> i) & 1) p1 += ul << i; }
      x0 = p0; x1 = p1; x2 = p2; (void)x3; }
    x1 += x0 >> 16; x1 += x2;
    c = 89 + (x1 < x2 ? 2 : 0) + 5 * 24;
    c += cnt_mulsi3(ul, vl) + cnt_mulsi3(uh, vl) + cnt_mulsi3(uh, vh) + cnt_mulsi3(ul, vh);
    c += cnt_mulsi3(ulo, vhi) + cnt_mulsi3(vlo, uhi);
    return c;
}
static u64 mul_noasm(u64 a, u64 b) { u64 r = 0; while (b) { if (b & 1) r += a; a <<= 1; b >>= 1; } return r; }
#ifndef NO_OVERRIDE
long long __muldi3(long long a, long long b) {
    g_calls++; g_ins += cnt_muldi3((u64)a, (u64)b); g_ins_swap += cnt_muldi3((u64)b, (u64)a);
    return (long long)mul_noasm((u64)a, (u64)b);
}
int __mulsi3(int a, int b) { g_ins += cnt_mulsi3((u32)a, (u32)b); g_ins_swap += cnt_mulsi3((u32)b, (u32)a); return (int)(u32)mul_noasm((u32)a, (u32)b); }
#endif
