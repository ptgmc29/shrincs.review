/* Exact executed-instruction counts of the pre-v10 CRIS libgcc helpers, per operand pair.
   Tables come from cris_sim.py, which runs the preprocessed text of libgcc/config/cris/umulsidi3.S and
   mulsi3.S (GCC 13.3.0) instruction by instruction; check_cost.py confirms this C equals the interpreter.
   V8 selects the __CRIS_arch_version >= 8 variant of umulsidi3 (swapw/addu.w: one instruction shorter
   on the full-width paths). */
typedef unsigned int u32;
int cris_umulsidi3_cost(u32 u, u32 v, int v8) {
    u32 mn = u < v ? u : v, mx = u < v ? v : u;
    if (mn <= 0xffff) {
        if (mx <= 0xffff) return 29;
        if (mn == 0) return 15;
        if ((mx & 0xffff) == 0) return 39;
        return 55;
    }
    if ((v & 0xffff) == 0) return ((u & 0xffff) == 0 ? 47 : 62) - v8;
    return ((u & 0xffff) == 0 ? 63 : 94) - v8;
}
int cris_mul_cost(u32 u, u32 v) {
    u32 mn = u < v ? u : v, mx = u < v ? v : u;
    if (mn <= 0xffff) return mx <= 0xffff ? 28 : 49;
    return 65;
}
