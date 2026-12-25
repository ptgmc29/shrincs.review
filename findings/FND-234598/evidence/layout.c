// n1 evidence: one program, built twice. Build A uses the pinned scripts/faest headers unmodified.
// Build B uses a copy of relations.h in which the variant's witness lists the call under k before J
// (same statement, same witness length, same constraints). Both begin the witness with k.
//   layout sign FORM FILE    derive the wallet and address of variant.out (seed 00..1f, z 20..3f), sign 32 zero bytes
//   layout verify FORM FILE  read key and signature, verify
//   layout self FORM         a witness with one bit changed must be refused by the same build
#include <openssl/aes.h>
#include "voleith.h"
static u8 sig[MAX_SIGNATURE];
int main(int argc, char **argv) {
  if (argc < 3) return 2;
  primitives_init(), relations_init();
  int em = atoi(argv[2]);
  scheme *s = scheme_new(RELATIONS + 2 + em, 17, 8, em ? 105 : 108);
  u8 seed[32], in[60] = "xpub/address", out[80], key[96], sec[48], text[32] = {0}, rho[16], d[8];
  witness w = {0};
  FOR(i, 32) seed[i] = i, in[28 + i] = 32 + i;
  FOR(i, 16) rho[i] = 0xa0 + i;
  variant_keygen(seed, sec);
  AES_KEY k;
  AES_set_encrypt_key(sec, 128, &k), AES_encrypt(sec + 32, in + 12, &k);  // X = AES_k(salt)
  HASH(out, 80, 0, {in, 60});                                              // (J, r1, r2, h1, h2) = H(X, z)
  memcpy(sec + 16, out, 16), sec[16] &= ~3, memcpy(key, out + 16, 64);
  s->rel->run(em, &w, sec, key);
  const span msg = {text, 32};
  if (!strcmp(argv[1], "sign")) {
    sign(s, sig, &w, key, msg, rho, 0);
    HASH(d, 8, 0, {sig, s->size});
    FILE *f = fopen(argv[3], "wb");
    fwrite(key, 1, 96, f), fwrite(sig, 1, s->size, f), fclose(f);
    printf("%s signed: %d bytes, address key ", s->rel->name, s->size);
    FOR(i, 96) printf("%02x", key[i]);
    printf(", first 8 bytes of SHAKE128(signature, 0x00) ");
    FOR(i, 8) printf("%02x", d[i]);
    printf(", own verify %d\n", verify(s, sig, key, msg));
  } else if (!strcmp(argv[1], "verify")) {
    u8 other[96];
    FILE *f = fopen(argv[3], "rb");
    if (!f || fread(other, 1, 96, f) != 96 || fread(sig, 1, s->size, f) != (size_t)s->size) return 3;
    fclose(f);
    printf("%s: address key equals this build's own %d, verify %d\n", s->rel->name, !memcmp(other, key, 96), verify(s, sig, other, msg));
  } else {
    int refused = 0, tried = 0;
    for (int bit = 0; bit < 8 * w.len; bit += 97) {
      witness bad = w;
      bad.w[bit / 8] ^= 1 << bit % 8, tried++;
      sign(s, sig, &bad, key, msg, rho, 0), refused += !verify(s, sig, key, msg);
    }
    printf("%s: %d of %d signatures from a witness with one bit changed refused by this build\n", s->rel->name, refused, tried);
  }
  return 0;
}
