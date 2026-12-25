/* 07-inversion.md L318 (blob 742d091b): "For batches of W steps and limbs
   of W<=51 bits it represents an entry u by 2^W +- u and corrects by the
   sum of the two operands, one limb higher." go/division.go (blob 1a825b0f)
   uses the plus sign with W=48: setMatrix L19 stores t.u + 1<<48, madd
   L133-136 keeps the low 52 bits of each operand (the IFMA multiplier).
   This program takes the entry u=+2^W that a W-step batch really produces
   (threes() of division.go L139-150 on g=0, the batches after convergence)
   and checks, for W=48..51 and both signs, whether the stored multiplier
   fits the 52 bits and the corrected product equals u*x.                 */
#include <stdio.h>
#include <stdint.h>
typedef __int128 i128;
typedef struct { int64_t u, v, q, r; } mat;
static mat threes(int64_t f, int64_t g, int64_t c, int n) {   /* division.go L139-150 */
  mat t = {1, 0, 0, 1};
  for (int i = 0; i < n; i++) {
    int64_t odd = -(g & 1), plus = (int64_t)(i % 3 / 2 * 2 - 1), swap = odd & ~(c >> 63);
    int64_t nf = f ^ ((f ^ g) & swap), ng = (g + (plus * f & odd)) >> 1; f = nf; g = ng;
    int64_t nu = 2 * (t.u ^ ((t.u ^ t.q) & swap)), nq = t.q + (plus * t.u & odd);
    int64_t nv = 2 * (t.v ^ ((t.v ^ t.r) & swap)), nr = t.r + (plus * t.v & odd);
    t.u = nu; t.q = nq; t.v = nv; t.r = nr;
    c = (-c & swap) | ((c + (int64_t)(i % 3 < 1 ? i % 3 : 1)) & ~swap);
  }
  return t;
}
static const uint64_t M52 = (1ULL << 52) - 1;
static void madd(uint64_t x, uint64_t y, uint64_t *lo, uint64_t *hi) {  /* division.go L133-136 */
  unsigned __int128 p = (unsigned __int128)(x & M52) * (y & M52); *lo = (uint64_t)p & M52; *hi = (uint64_t)(p >> 52);
}
int main(void) {
  int fails = 0, controls_ok = 1;
  for (int W = 48; W <= 51; W++) {
    mat t = threes(0x123456789abcdLL & ((1LL << W) - 1) | 1, 0, 5, W);   /* g = 0 */
    mat t2 = threes(0x0fedcba987655LL & ((1LL << W) - 1), 0x3a5a5a5a5a5a5LL & ((1LL << W) - 1), -3, W);
    int64_t es[2] = {t.u, t2.v};
    for (int sgn = 1; sgn >= -1; sgn -= 2) {
      int ok = 1;
      for (int k = 0; k < 2; k++) {
        int64_t u = es[k]; uint64_t x = 0x8000000000001ULL | (0x5555555555555ULL & M52);   /* a 52-bit limb */
        uint64_t stored = (uint64_t)((1LL << W) + sgn * u), lo, hi;
        madd(stored, x, &lo, &hi);
        i128 prod = ((i128)hi << 52) + lo, got = sgn * (prod - ((i128)x << W));
        int fits = stored <= M52, exact = got == (i128)u * (i128)x;
        if (!exact) ok = 0;
        printf("W=%d form 2^W %c u  u=%lld%s  stored=%llu (%s 52 bits)  corrected product %s\n", W, sgn > 0 ? '+' : '-', (long long)u,
               u == (1LL << W) ? " (=+2^W, g=0 batch)" : "", (unsigned long long)stored, fits ? "fits" : "EXCEEDS", exact ? "exact" : "WRONG");
      }
      if (W == 51 && sgn > 0) { if (!ok) fails++; } else if (!ok) controls_ok = 0;
    }
  }
  printf("RESULT: plus form at W=51 %s; controls (W<=50 both signs, W=51 minus) %s\n",
         fails ? "FAILS: the +2^51 entry of a 51-step batch is stored as 2^52, which the 52-bit multiplier clears" : "exact",
         controls_ok ? "exact" : "NOT exact");
  return (fails && controls_ok) ? 0 : 1;
}
