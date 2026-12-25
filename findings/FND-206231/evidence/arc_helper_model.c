/* Instruction counts of GCC 13.3 libgcc ARC helpers for -mcpu=em4/em (no MPY, no barrel shifter, no NORM),
   lib1funcs.S as assembled (see *.dis): __muldi3 = 21 own insns + __umulsidi3(a_lo,b_lo) + __mulsi3(a_lo,b_hi)
   + __mulsi3(b_lo,a_hi). Control flow depends only on r0 of each helper. Checked against arcinterp.py.
   Products are computed without '*' so this file can replace __muldi3/__mulsi3 on rv32 (no M). */
typedef unsigned int u32; typedef unsigned long long u64;
unsigned long g_calls, g_ins, g_ins_swap;
unsigned cnt_umulsidi3(u32 a) {
    unsigned c = 4; int bit;
    if (a & 1) goto add;
looptst: c += 2; if (a == 0) goto done;
loop: c += 3; bit = (a >> 1) & 1; a >>= 1; if (!bit) goto looptst; c += 1;
add: c += 3; if (a != 0) goto loop;
done: return c + 3;
}
unsigned cnt_mulsi3(u32 a) { u32 r = a >> 1; unsigned it = 0; do { r >>= 3; it++; } while (r); return 5 + 8 * it; }
unsigned cnt_muldi3(u64 a, u64 b) { u32 al = (u32)a, ah = (u32)(a >> 32), bl = (u32)b; (void)ah; return 21 + cnt_umulsidi3(al) + cnt_mulsi3(al) + cnt_mulsi3(bl); }
static u64 mul_noasm(u64 a, u64 b) { u64 r = 0; while (b) { if (b & 1) r += a; a <<= 1; b >>= 1; } return r; }
#ifndef NO_OVERRIDE
long long __muldi3(long long a, long long b) {
    g_calls++; g_ins += cnt_muldi3((u64)a, (u64)b); g_ins_swap += cnt_muldi3((u64)b, (u64)a);
    return (long long)mul_noasm((u64)a, (u64)b);
}
int __mulsi3(int a, int b) { g_ins += cnt_mulsi3((u32)a); g_ins_swap += cnt_mulsi3((u32)b); return (int)(u32)mul_noasm((u32)a, (u32)b); }
#endif
