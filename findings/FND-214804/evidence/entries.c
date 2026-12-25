/* Entry range of the k-step divstep matrix under the period-three rule of
   07-inversion.md L150-154 (blob 742d091b), and of go/division.go threes()
   (blob 1a825b0f, L139-150), ported line by line below.
   Matrix convention (L54): 2^k (f',g') = (u v; q r)(f,g).
   Build: cc -O2 -o entries entries.c ; run: ./entries [mutant]           */
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
typedef __int128 i128;
typedef struct { int64_t u, v, q, r; } mat;

static int MUT = 0;          /* 1: halve also negates f (control mutant)   */
static int SIGNS[3] = {-1, -1, +1}, INCS[3] = {0, 1, 1};

/* Port of go/division.go L139-150 (threes), phase offset added so a batch
   can start at any j mod 3; phase 0 is exactly the Go function.          */
static mat threes(int64_t f, int64_t g, int64_t *cp, int n, int phase) {
  mat t = {1, 0, 0, 1}; int64_t c = *cp;
  for (int i0 = 0; i0 < n; i0++) {
    int i = i0 + phase;
    int64_t odd = -(g & 1), plus = (int64_t)(i % 3 / 2 * 2 - 1);
    int64_t swap = odd & ~(c >> 63);
    int64_t nf = f ^ ((f ^ g) & swap), ng = (g + (plus * f & odd)) >> 1;
    f = nf; g = ng;
    int64_t nu = 2 * (t.u ^ ((t.u ^ t.q) & swap)), nq = t.q + (plus * t.u & odd);
    int64_t nv = 2 * (t.v ^ ((t.v ^ t.r) & swap)), nr = t.r + (plus * t.v & odd);
    t.u = nu; t.q = nq; t.v = nv; t.r = nr;
    int64_t inc = i % 3 < 1 ? i % 3 : 1;
    c = (-c & swap) | ((c + inc) & ~swap);
  }
  *cp = c; return t;
}

/* Decision-level reference: every sequence of halve/add/swap the counter
   allows. Row update: halve f'=f,g'=g/2; add g'=(g+sf)/2; swap f'=g,
   g'=(g+sf)/2. Rows scaled by 2^step.                                     */
typedef struct { int64_t minE[4], maxE[4], maxRow; long seqs; int negTight, posTightU, posTightV, gTight; } stats;
static int K;
static void rec(int step, int phase, int64_t c, mat t, stats *s) {
  if (step == K) {
    int64_t e[4] = {t.u, t.v, t.q, t.r}, P = (int64_t)1 << K;
    for (int i = 0; i < 4; i++) { if (e[i] < s->minE[i]) s->minE[i] = e[i]; if (e[i] > s->maxE[i]) s->maxE[i] = e[i]; if (e[i] == -P) s->negTight = 1; }
    if (t.u == P) s->posTightU = 1;
    if (t.v == P) s->posTightV = 1;
    if (llabs(t.q) == P || llabs(t.r) == P) s->gTight = 1;
    int64_t r1 = llabs(t.u) + llabs(t.v), r2 = llabs(t.q) + llabs(t.r);
    if (r1 > s->maxRow) s->maxRow = r1; if (r2 > s->maxRow) s->maxRow = r2;
    s->seqs++; return;
  }
  int j = (step + phase) % 3; int64_t sg = SIGNS[j], a = INCS[j];
  /* even g: halve */
  { mat n = {2 * t.u, 2 * t.v, t.q, t.r}; if (MUT) { n.u = -n.u; n.v = -n.v; } rec(step + 1, phase, c + a, n, s); }
  if (c < 0) { mat n = {2 * t.u, 2 * t.v, t.q + sg * t.u, t.r + sg * t.v}; rec(step + 1, phase, c + a, n, s); }
  else       { mat n = {2 * t.q, 2 * t.r, t.q + sg * t.u, t.r + sg * t.v}; rec(step + 1, phase, -c, n, s); }
}
static uint64_t rs = 88172645463325252ULL;
static uint64_t rnd(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }

int main(int argc, char **argv) {
  if (argc > 1 && !strcmp(argv[1], "mutant")) MUT = 1;
  printf("rule: s=(%d,%d,%d) a=(%d,%d,%d) mutant=%d\n", SIGNS[0], SIGNS[1], SIGNS[2], INCS[0], INCS[1], INCS[2], MUT);
  int bad = 0;
  /* A. exhaustive over all allowed decision sequences, k = 1..20, every
        phase and every start counter that can behave differently.        */
  for (K = 1; K <= 20; K++) {
    stats s; memset(&s, 0, sizeof s);
    for (int i = 0; i < 4; i++) { s.minE[i] = INT64_MAX; s.maxE[i] = INT64_MIN; }
    for (int ph = 0; ph < 3; ph++) for (int64_t c0 = -K - 2; c0 <= K + 2; c0++) rec(0, ph, c0, (mat){1, 0, 0, 1}, &s);
    int64_t P = (int64_t)1 << K;
    int ok = s.maxRow <= P && !s.negTight && s.minE[0] > -P && s.minE[1] > -P && !s.gTight && s.posTightU && s.posTightV;
    if (!ok) bad = 1;
    if (K % 4 == 0 || K <= 2 || !ok)
      printf("k=%2d seqs=%ld maxRowL1=%lld (2^k=%lld) u in[%lld,%lld] v in[%lld,%lld] q in[%lld,%lld] r in[%lld,%lld] -2^k:%s +2^k u:%s v:%s |q|or|r|=2^k:%s %s\n",
        K, s.seqs, (long long)s.maxRow, (long long)P, (long long)s.minE[0], (long long)s.maxE[0], (long long)s.minE[1], (long long)s.maxE[1],
        (long long)s.minE[2], (long long)s.maxE[2], (long long)s.minE[3], (long long)s.maxE[3],
        s.negTight ? "YES" : "no", s.posTightU ? "yes" : "no", s.posTightV ? "yes" : "no", s.gTight ? "YES" : "no", ok ? "OK" : "VIOLATION");
  }
  if (MUT) { printf("RESULT: %s\n", bad ? "check flags the mutant (expected)" : "mutant NOT caught"); return 0; }
  /* B. the Go port on every concrete input of k<=10 low bits gives only
        matrices inside the bound; and it equals the identity
        2^k f' = u f + v g on full random 60-bit values.                   */
  for (int k = 1; k <= 10; k++) for (int ph = 0; ph < 3; ph++) for (int64_t c0 = -k - 2; c0 <= k + 2; c0++)
    for (int64_t f = 1; f < (1 << k); f += 2) for (int64_t g = 0; g < (1 << k); g++) {
      int64_t c = c0; mat t = threes(f, g, &c, k, ph); int64_t P = (int64_t)1 << k;
      if (llabs(t.u) + llabs(t.v) > P || llabs(t.q) + llabs(t.r) > P || t.u == -P || t.v == -P || llabs(t.q) == P || llabs(t.r) == P) { bad = 1; printf("port violation k=%d\n", k); }
    }
  printf("B: Go threes() port, all odd f and all g below 2^k, k=1..10, 3 phases, all start counters: %s\n", bad ? "VIOLATION" : "inside (-2^k,2^k], row L1 <= 2^k");
  long idfail = 0, hit48 = 0; int64_t mx = 0, mn = 0;
  for (int it = 0; it < 2000000; it++) {
    int64_t f = (int64_t)(rnd() >> 4) | 1, g = (int64_t)(rnd() >> 4);
    if (it % 1000 == 0) g = 0; /* g = 0: the batches after convergence */
    int64_t c = (int64_t)(rnd() % 200) - 100, c1 = c; mat t = threes(f & ((1LL << 48) - 1), g & ((1LL << 48) - 1), &c1, 48, 0);
    /* full-value identity with the same decisions: run the rule on f,g */
    i128 F = f, G = g; int64_t cc = c;
    for (int i = 0; i < 48; i++) { int j = i % 3; int64_t sg = SIGNS[j], a = INCS[j];
      if (!(G & 1)) { G >>= 1; cc += a; } else if (cc < 0) { G = (G + sg * F) / 2; cc += a; } else { i128 o = F; F = G; G = (G + sg * o) / 2; cc = -cc; } }
    if ((F << 48) != (i128)t.u * f + (i128)t.v * g || (G << 48) != (i128)t.q * f + (i128)t.r * g || cc != c1) idfail++;
    int64_t e[4] = {t.u, t.v, t.q, t.r}; for (int i = 0; i < 4; i++) { if (e[i] > mx) mx = e[i]; if (e[i] < mn) mn = e[i]; }
    if (t.u == (1LL << 48)) hit48++;
  }
  printf("B2: 2,000,000 random 60-bit f,g (every 1000th g=0), 48 steps as division.go divideGeneric: identity failures=%ld, max entry=%lld (2^48=%lld), min entry=%lld, u=+2^48 in %ld runs\n",
         idfail, (long long)mx, 1LL << 48, (long long)mn, hit48);
  if (idfail || mx > (1LL << 48) || mn <= -(1LL << 48)) bad = 1;
  /* C. IFMA batch 26+25: the 25-step inner batch started with the 26-step
        marker gives 2*M25, so the batch matrix is 2*M51 (L113, L314).     */
  long hit52 = 0, neg52 = 0; i128 mx52 = 0, mn52 = 0;
  for (int it = 0; it < 1000000; it++) {
    int64_t f = (int64_t)(rnd() >> 12) | 1, g = it % 500 ? (int64_t)(rnd() >> 12) : 0, c = (int64_t)(rnd() % 120) - 60;
    int64_t c1 = c; mat a = threes(f & ((1 << 26) - 1), g & ((1 << 26) - 1), &c1, 26, 0);
    i128 F = ((i128)a.u * f + (i128)a.v * g) >> 26, G = ((i128)a.q * f + (i128)a.r * g) >> 26;
    mat b = threes((int64_t)(F & ((1 << 25) - 1)), (int64_t)(G & ((1 << 25) - 1)), &c1, 25, 26 % 3);
    i128 U = 2 * ((i128)b.u * a.u + (i128)b.v * a.q), V = 2 * ((i128)b.u * a.v + (i128)b.v * a.r);
    i128 Q = 2 * ((i128)b.q * a.u + (i128)b.r * a.q), R = 2 * ((i128)b.q * a.v + (i128)b.r * a.r);
    i128 e[4] = {U, V, Q, R}, P = (i128)1 << 52;
    for (int i = 0; i < 4; i++) { if (e[i] > mx52) mx52 = e[i]; if (e[i] < mn52) mn52 = e[i]; if (e[i] == P) hit52++; if (e[i] == -P) neg52++; }
  }
  printf("C: 1,000,000 random 26+25 batches (every 500th g=0): doubled entries max=%lld min=%lld (2^52=%lld); entry=+2^52 in %ld, entry=-2^52 in %ld\n",
         (long long)mx52, (long long)mn52, 1LL << 52, hit52, neg52);
  if (mx52 > ((i128)1 << 52) || mn52 <= -((i128)1 << 52) || neg52) bad = 1;
  /* D. representations. IFMA: multiplier m = e mod 2^52 and, if e<0, a
        masked subtraction of x one limb up (L314). Go: 2^W + e with a
        correction of x one limb up (division.go L19, L106, L134).          */
  i128 x = ((i128)1 << 51) + 12345; int64_t P52 = 1LL << 52;
  int64_t cand[3] = {P52, -P52, P52 - 1};
  for (int i = 0; i < 3; i++) { int64_t e = cand[i]; uint64_t m = (uint64_t)e & (P52 - 1); i128 got = (i128)m * x - (e < 0 ? x << 52 : 0);
    printf("D1: IFMA form, entry %s: %s\n", i == 0 ? "+2^52" : i == 1 ? "-2^52" : "2^52-1", got == (i128)e * x ? "exact" : "WRONG (entry not representable)"); }
  for (int W = 48; W <= 51; W += 3) for (int sgn = 1; sgn >= -1; sgn -= 2) {
    int ok = 1; int64_t es[3] = {1LL << W, -(1LL << W) + 1, 0};
    for (int i = 0; i < 3; i++) { int64_t e = es[i]; uint64_t m = (uint64_t)((1LL << W) + sgn * e) & (P52 - 1);
      i128 got = sgn * ((i128)m * x - (x << W)); if (got != (i128)e * x) ok = 0; }
    printf("D2: offset form 2^W %c u, W=%d, entries {+2^W, -2^W+1, 0}: %s\n", sgn > 0 ? '+' : '-', W, ok ? "exact" : "WRONG at u=+2^W (2^(W+1) cleared by the 52-bit mask)");
  }
  printf("RESULT: %s\n", bad ? "FAIL" : "PASS");
  return bad;
}
