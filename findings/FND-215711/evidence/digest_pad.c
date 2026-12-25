/* Signs and verifies with the pinned portable C P-521 (fastp_sign/fastp_verify, cpu 0) using
 * a 64-byte digest h, h with two leading zero bytes (66), and h with two trailing zero bytes (66).
 * Control: h with one leading zero byte (65 bytes, 8*65 <= 521, no shift).
 * Also boundary digests: 64 x 0xff, 66 x 0xff (leftmost 521 bits >= n), 66 zero bytes. */
#include <stdio.h>
#include <string.h>
#include "fastp.h"
static fastp_curve C; static fastp_work W;
static void hex(const char *t, const uint8_t *b, int n) { printf("%s ", t); for (int i = 0; i < n; i++) printf("%02x", b[i]); printf("\n"); }
int main(void) {
  printf("init %d\n", fastp_init(&C, &W, 521, 0));
  uint8_t d[66] = {0}, k[66] = {0}, pub[133], h[64], lead[66] = {0}, lead65[65] = {0}, trail[66] = {0}, ff64[64], ff66[66], z66[66] = {0};
  d[65] = 7; d[30] = 0x5a; k[65] = 11; k[10] = 0x33;
  for (int i = 0; i < 64; i++) h[i] = (uint8_t)(i * 37 + 1);
  memcpy(lead + 2, h, 64); memcpy(lead65 + 1, h, 64); memcpy(trail, h, 64);
  memset(ff64, 0xff, 64); memset(ff66, 0xff, 66);
  printf("public %d\n", fastp_public_key(&C, &W, pub, d));
  struct { const char *name; const uint8_t *g; size_t n; } D[] = {
    {"h64", h, 64}, {"lead66", lead, 66}, {"trail66", trail, 66}, {"ff64", ff64, 64}, {"ff66", ff66, 66}, {"zero66", z66, 66}, {"lead65", lead65, 65}};
  uint8_t sig[7][132];
  for (int i = 0; i < 7; i++) {
    int r = fastp_sign(&C, &W, sig[i], d, k, D[i].g, D[i].n);
    printf("sign %-8s -> %d\n", D[i].name, r); hex("  s", sig[i] + 66, 66);
  }
  for (int i = 0; i < 7; i++)
    for (int j = 0; j < 7; j++)
      printf("verify sig(%s) with digest %s -> %d\n", D[i].name, D[j].name, fastp_verify(&C, &W, pub, D[j].g, D[j].n, sig[i]));
  printf("sig(h64)==sig(lead66): %s\n", memcmp(sig[0], sig[1], 132) ? "no" : "yes");
  printf("sig(h64)==sig(trail66): %s\n", memcmp(sig[0], sig[2], 132) ? "no" : "yes");
  printf("sig(h64)==sig(lead65): %s\n", memcmp(sig[0], sig[6], 132) ? "no" : "yes");
  /* h >> 7 as a 64-byte big-endian digest: what the 66-byte leading-zero form should mean */
  uint8_t h7[64]; unsigned carry = 0;
  for (int i = 0; i < 64; i++) { h7[i] = (uint8_t)((carry << 1) | (h[i] >> 7)); carry = h[i] & 0x7f; }
  uint8_t s7[132]; fastp_sign(&C, &W, s7, d, k, h7, 64);
  printf("sig(lead66)==sig(h>>7 as 64 bytes): %s\n", memcmp(sig[1], s7, 132) ? "no" : "yes");
  return 0;
}
