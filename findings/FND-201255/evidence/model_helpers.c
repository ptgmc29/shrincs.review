/* rv32ia (no M) stand-ins for the libcalls: same results, plus the CRIS v8 helper cost of each call.
   On CRIS < v10, a DImode product is libgcc2 __muldi3 = __umulsidi3(ulo,vlo) + __Mul(ulo,vhi) + __Mul(uhi,vlo);
   an SImode product is __Mul. */
typedef unsigned int u32; typedef unsigned long long u64; typedef long long s64;
int cris_umulsidi3_cost(u32, u32, int); int cris_mul_cost(u32, u32);
unsigned long g_dcalls, g_scalls; unsigned long long g_cost; unsigned long g_short;
static u64 mul32(u32 a, u32 b) { u64 r = 0; u64 aa = a; int i; for (i = 0; i < 32; i++) if ((b >> i) & 1) r += aa << i; return r; }
s64 __muldi3(s64 u, s64 v) {
    u32 ulo = (u32)(u64)u, uhi = (u32)((u64)u >> 32), vlo = (u32)(u64)v, vhi = (u32)((u64)v >> 32);
    u64 lo = mul32(ulo, vlo); u32 hi = (u32)(lo >> 32) + (u32)mul32(ulo, vhi) + (u32)mul32(uhi, vlo);
    int c = cris_umulsidi3_cost(ulo, vlo, 1);
    g_dcalls++; g_cost += c + cris_mul_cost(ulo, vhi) + cris_mul_cost(uhi, vlo);
    if (c != 93) g_short++;
    return (s64)(((u64)hi << 32) | (u32)lo);
}
int __mulsi3(int a, int b) { g_scalls++; g_cost += cris_mul_cost((u32)a, (u32)b); return (int)(u32)mul32((u32)a, (u32)b); }

void m_reset(void) { g_dcalls = g_scalls = g_short = 0; g_cost = 0; }
unsigned long long m_cost(void) { return g_cost; }
unsigned long m_dcalls(void) { return g_dcalls; }
unsigned long m_scalls(void) { return g_scalls; }
unsigned long m_short(void) { return g_short; }
