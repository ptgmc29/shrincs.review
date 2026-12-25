/* L10-cris-umulsidi3-fe-mul: rv32 (no M) stand-in for libgcc __muldi3/__mulsi3 that returns the exact product and adds
   the CRIS v8 helper-instruction cost of the call. On CRIS < v10, libgcc2 __muldi3(u,v) = __umulsidi3(ulo,vlo)
   + __Mul(ulo,vhi) + __Mul(uhi,vlo) (cris_muldi3_libgcc.c); costs per operand pair from cris_cost.c (checked
   against cris_sim.py, the instruction-by-instruction run of libgcc/config/cris/umulsidi3.S and mulsi3.S).
   g_ins: arguments in the order the rv32 libcall receives them; g_ins_swap: the two operands exchanged. */
typedef unsigned int u32; typedef unsigned long long u64; typedef long long s64;
int cris_umulsidi3_cost(u32, u32, int); int cris_mul_cost(u32, u32);
unsigned long g_calls, g_ins, g_ins_swap, g_short;
#ifndef NO_OVERRIDE
static u64 mul32(u32 a, u32 b) { u64 r = 0; u64 aa = a; int i; for (i = 0; i < 32; i++) if ((b >> i) & 1) r += aa << i; return r; }
static unsigned long cost(u32 ulo, u32 uhi, u32 vlo, u32 vhi) {
    return (unsigned long)(cris_umulsidi3_cost(ulo, vlo, 1) + cris_mul_cost(ulo, vhi) + cris_mul_cost(uhi, vlo)); }
s64 __muldi3(s64 u, s64 v) {
    u32 ulo = (u32)(u64)u, uhi = (u32)((u64)u >> 32), vlo = (u32)(u64)v, vhi = (u32)((u64)v >> 32);
    u64 lo = mul32(ulo, vlo); u32 hi = (u32)(lo >> 32) + (u32)mul32(ulo, vhi) + (u32)mul32(uhi, vlo);
    unsigned long c = cost(ulo, uhi, vlo, vhi);
    g_calls++; g_ins += c; g_ins_swap += cost(vlo, vhi, ulo, uhi); if (c != 191) g_short++;
    return (s64)(((u64)hi << 32) | (u32)lo);
}
int __mulsi3(int a, int b) { g_calls++; g_ins += cris_mul_cost((u32)a, (u32)b); g_ins_swap += cris_mul_cost((u32)b, (u32)a); return (int)(u32)mul32((u32)a, (u32)b); }
#endif
