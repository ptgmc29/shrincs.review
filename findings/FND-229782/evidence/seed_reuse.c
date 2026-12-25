/* seed_reuse: what one seed reused across ECDH sessions changes in 000002 (PIN-R4-anthropic-000002, code/small).
 * Written for TASK-964335. For P-384 and P-521 under three CPU words (portable 0, this core's word, Apple M2's word
 * FASTP_A64|DIT|PAIRS|TUNED), it checks:
 *  A. result: x is the same for seeds s1, s2, zero (the scale never changes the shared secret);
 *  B. what the work area holds after fastp_ecdh returns:
 *     B1 same d, P, seed twice: identical (a reused seed repeats the stored state bit for bit),
 *     B2 same P and seed, another d: number of 8-byte words that differ (what depends on the key),
 *     B3 same d and P, another seed: number of words that differ (what depends on the seed),
 *     B4 same d and seed, another P: number of words that differ;
 *  C. whether a word of the seed (either byte order) stays in the work area after fastp_ecdh, and after
 *     fastp_ecdh_prepared on a peer prepared with that seed (the call that reuses one seed by design);
 *  D. whether the seed can be worked out from what fastp_ecdh leaves: for every 8-byte offset, read 9 words as a
 *     field element v (little-endian words) and test whether v = rho^2 * x(Q) or rho^3 * y(Q) or rho * ... for the
 *     known peer point Q, by testing v == rho^e * coord mod p for the true rho (a known-answer scan: it reports where
 *     scaled copies of the peer's coordinates sit, which is what C.md L132 calls tables at the random scale).
 * Prints one line per check and a summary; exits 1 if A or B1 fails. */
#include "fastp.h"
#include "choices.h"
#include <stdint.h>
#include <stdio.h>
#include <string.h>

static uint64_t state = 0x243f6a8885a308d3u;
static uint64_t rnd(void) {
  state ^= state << 13, state ^= state >> 7, state ^= state << 17;
  return state;
}
static void fill(uint8_t *b, size_t n) {
  for (size_t i = 0; i < n; i++) b[i] = (uint8_t)rnd();
}

static fastp_curve storage;
static fastp_work work, saved;
static fastp_peer peer;

static size_t diff_words(const fastp_work *a, const fastp_work *b) {
  size_t n = 0;
  for (size_t i = 0; i < sizeof a->opaque / 8; i++) n += a->opaque[i] != b->opaque[i];
  return n;
}

#define seed_stays(w, s) seed_in((w), sizeof(fastp_work), (s))
static int seed_in(const void *w, size_t n, const uint8_t *seed) {
  int hits = 0;
  for (size_t at = 0; at + 8 <= n; at++)
    for (int j = 0; j < 4; j++) {
      uint64_t word, there;
      memcpy(&word, seed + 8 * j, 8), memcpy(&there, (const char *)w + at, 8);
      hits += there == word || there == __builtin_bswap64(word);
    }
  return hits;
}

/* ---- small multiprecision mod p for check D (9 x 64-bit words, little-endian) ---- */
typedef struct { uint64_t w[18]; } big;
static int bits_now;
static big P;
static int cmp(const big *a, const big *b) {
  for (int i = 17; i >= 0; i--)
    if (a->w[i] != b->w[i]) return a->w[i] < b->w[i] ? -1 : 1;
  return 0;
}
static void sub(big *a, const big *b) {
  unsigned __int128 br = 0;
  for (int i = 0; i < 18; i++) {
    unsigned __int128 t = (unsigned __int128)a->w[i] - b->w[i] - (uint64_t)br;
    a->w[i] = (uint64_t)t, br = (t >> 64) ? 1 : 0;
  }
}
static void mod(big *a) { /* a < 2^1152: shift-subtract */
  big m = P;
  int sh = 0;
  while (!(m.w[17] >> 63)) {
    for (int i = 17; i > 0; i--) m.w[i] = m.w[i] << 1 | m.w[i - 1] >> 63;
    m.w[0] <<= 1, sh++;
  }
  for (; sh >= 0; sh--) {
    if (cmp(a, &m) >= 0) sub(a, &m);
    for (int i = 0; i < 17; i++) m.w[i] = m.w[i] >> 1 | m.w[i + 1] << 63;
    m.w[17] >>= 1;
  }
}
static big mul(const big *a, const big *b) {
  big r = {{0}};
  for (int i = 0; i < 9; i++) {
    unsigned __int128 c = 0;
    for (int j = 0; j < 9; j++) {
      c += (unsigned __int128)a->w[i] * b->w[j] + r.w[i + j];
      r.w[i + j] = (uint64_t)c, c >>= 64;
    }
    r.w[i + 9] = (uint64_t)c;
  }
  mod(&r);
  return r;
}
static big from_be(const uint8_t *b, int size) {
  big r = {{0}};
  for (int i = 0; i < size; i++) r.w[(size - 1 - i) / 8] |= (uint64_t)b[i] << ((size - 1 - i) % 8 * 8);
  return r;
}

static void scan_scaled(const char *label, const fastp_work *w, const uint8_t *point, int size, const uint8_t *seed) {
  big rho = {{0}}, x = from_be(point, size), y = from_be(point + size, size), cand[6];
  for (int i = 0; i < 32; i++) rho.w[i / 8] |= (uint64_t)seed[31 - i] << (i % 8 * 8);
  rho.w[4] = 1;
  big r2 = mul(&rho, &rho), r3 = mul(&r2, &rho);
  cand[0] = mul(&r2, &x), cand[1] = mul(&r3, &y), cand[2] = mul(&rho, &x), cand[3] = rho, cand[4] = r2, cand[5] = r3;
  const char *name[6] = {"rho^2*x", "rho^3*y", "rho*x", "rho", "rho^2", "rho^3"};
  int found[6] = {0};
  for (size_t at = 0; at + 72 <= sizeof *w; at += 8) {
    big v = {{0}};
    memcpy(v.w, (const char *)w + at, 72);
    for (int k = 0; k < 6; k++) found[k] += !memcmp(v.w, cand[k].w, 72);
  }
  printf("  D %s: copies left in the work area:", label);
  for (int k = 0; k < 6; k++) printf(" %s=%d", name[k], found[k]);
  printf("\n");
}

int main(void) {
  unsigned list[CHOICES];
  int count = choices(list), failed = 0;
  unsigned words[3] = {0, fastp_cpu(), FASTP_A64 | FASTP_DIT | FASTP_PAIRS | FASTP_TUNED};
  (void)count, (void)list;
  for (int wi = 0; wi < 3; wi++)
    for (int bits = 384; bits <= 521; bits += 137) {
      int size = bits == 384 ? 48 : 66;
      bits_now = bits;
      memset(&P, 0, sizeof P);
      if (bits == 521) {
        for (int i = 0; i < 8; i++) P.w[i] = ~0ull;
        P.w[8] = 0x1ff;
      } else { /* p384 = 2^384 - 2^128 - 2^96 + 2^32 - 1 */
        P.w[0] = 0x00000000ffffffffull, P.w[1] = 0xffffffff00000000ull, P.w[2] = 0xfffffffffffffffeull;
        for (int i = 3; i < 6; i++) P.w[i] = ~0ull;
      }
      if (fastp_init(&storage, &work, bits, words[wi])) {
        printf("P-%d cpu %u: init refused\n", bits, words[wi]);
        continue;
      }
      uint8_t d1[66], d2[66], e[66], Q1[132], Q2[132], s1[32], s2[32], zero[32] = {0}, x1[66], x2[66], x3[66], x4[66];
      fill(d1, size), fill(d2, size), fill(e, size);
      d1[0] = d2[0] = e[0] = bits == 384 ? 0x7f : 0x01;
      fastp_public_key(&storage, &work, Q1, e);
      e[size - 1] ^= 1;
      fastp_public_key(&storage, &work, Q2, e);
      fill(s1, 32), fill(s2, 32);
      /* A */
      int a = fastp_ecdh(&storage, &work, x1, d1, Q1, s1) | fastp_ecdh(&storage, &work, x2, d1, Q1, s2) |
              fastp_ecdh(&storage, &work, x3, d1, Q1, zero) | fastp_ecdh(&storage, &work, x4, d1, Q1, s1);
      int same = !memcmp(x1, x2, size) && !memcmp(x1, x3, size) && !memcmp(x1, x4, size);
      printf("P-%d cpu %u: A status %d, x equal under s1, s2, zero, s1 again: %s\n", bits, words[wi], a, same ? "yes" : "NO");
      failed |= a || !same;
      /* B */
      fastp_ecdh(&storage, &work, x1, d1, Q1, s1), saved = work;
      fastp_ecdh(&storage, &work, x1, d1, Q1, s1);
      size_t b1 = diff_words(&saved, &work);
      fastp_ecdh(&storage, &work, x1, d2, Q1, s1);
      size_t b2 = diff_words(&saved, &work);
      fastp_ecdh(&storage, &work, x1, d1, Q1, s2);
      size_t b3 = diff_words(&saved, &work);
      fastp_ecdh(&storage, &work, x1, d1, Q2, s1);
      size_t b4 = diff_words(&saved, &work);
      printf("  B words differing from (d1,Q1,s1): same again %zu, other key %zu, other seed %zu, other point %zu (of %zu)\n",
             b1, b2, b3, b4, sizeof work.opaque / 8);
      failed |= b1 != 0;
      /* C */
      fastp_ecdh(&storage, &work, x1, d1, Q1, s1);
      int c1 = seed_stays(&work, s1);
      scan_scaled("after fastp_ecdh", &work, Q1, size, s1);
      memset(&work, 0, sizeof work);
      int p = fastp_prepare_peer(&storage, &work, &peer, Q1, s1);
      int c2 = seed_stays(&work, s1);
      memset(&work, 0, sizeof work);
      int q = fastp_ecdh_prepared(&storage, &work, x2, d1, &peer);
      int c3 = seed_stays(&work, s1);
      scan_scaled("after fastp_ecdh_prepared", &work, Q1, size, s1);
      int c4 = seed_in(&peer, sizeof peer, s1);
      printf("  C seed words left: after ecdh %d, after prepare_peer %d (status %d), after ecdh_prepared %d (status %d, x %s);"
             " inside the peer %d\n",
             c1, c2, p, c3, q, !memcmp(x1, x2, size) ? "equal" : "DIFFERS", c4);
    }
  printf("%s\n", failed ? "FAIL" : "done");
  return failed;
}
