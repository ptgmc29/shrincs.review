/* Second-key check for FND-110830: the tweak_add case with a different key and tweak.
 * Uses only the public header and the archive built by the library's Makefile:
 *   make -C p521 B=<dir> CFLAGS=-O3 <dir>/libsecp521r1.a
 *   gcc -O2 -w -Ip521/include kw_second_key.c <dir>/libsecp521r1.a -o kw && ./kw
 * It fills 192 KB of stack below main with 0xA5, makes the call, copies the region and searches it for each of
 * the eight full 64-bit words of the key. */
#include <stdio.h>
#include <string.h>
#include <stdint.h>
#include "secp521r1.h"
#define DEPTH (192 * 1024)
static unsigned char g_copy[DEPTH];
static void opaque(void *p) { __asm__ __volatile__("" : : "r"(p) : "memory"); }
__attribute__((noinline)) static void poison(void) { volatile unsigned char buf[DEPTH]; size_t i; for (i = 0; i < DEPTH; i++) buf[i] = 0xA5; opaque((void *)buf); }
__attribute__((noinline)) static void capture(void) { unsigned char buf[DEPTH]; opaque(buf); memcpy(g_copy, buf, DEPTH); opaque(g_copy); }
static uint64_t kwd[8];
static int words(void) { int w, n = 0; size_t off; for (w = 0; w < 8; w++) for (off = 0; off + 8 <= DEPTH; off++) if (memcmp(g_copy + off, &kwd[w], 8) == 0) { n++; break; } return n; }
int main(void) { secp521r1_context *ctx = secp521r1_context_create(SECP521R1_CONTEXT_NONE); static unsigned char sk66[66], s2[66], tw[66]; int i, j, r; uint64_t x = 0x9E3779B97F4A7C15ULL;
  for (i = 0; i < 66; i++) { x ^= x << 13; x ^= x >> 7; x ^= x << 17; sk66[i] = (unsigned char)x; tw[i] = (unsigned char)(x >> 8); } sk66[0] = 0; tw[0] = 0;
  for (i = 0; i < 8; i++) { uint64_t v = 0; for (j = 0; j < 8; j++) v = (v << 8) | sk66[66 - 8 * (i + 1) + j]; kwd[i] = v; }
  poison(); r = secp521r1_ec_seckey_verify(ctx, sk66); capture(); printf("seckey_verify ret=%d key words: %d of 8\n", r, words());
  memcpy(s2, sk66, 66); poison(); r = secp521r1_ec_seckey_negate(ctx, s2); capture(); printf("seckey_negate ret=%d key words: %d of 8\n", r, words());
  memcpy(s2, sk66, 66); poison(); r = secp521r1_ec_seckey_tweak_add(ctx, s2, tw); capture(); printf("seckey_tweak_add ret=%d key words: %d of 8\n", r, words());
  return 0; }
