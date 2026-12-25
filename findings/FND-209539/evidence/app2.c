#include "secp521r1.h"
#include "secp521r1_preallocated.h"
#include "secp521r1_hd.h"
static unsigned char ctxbuf[1024] __attribute__((aligned(16)));
unsigned char sk[66], tw[66], seed[32]; secp521r1_pubkey pk; secp521r1_hd_xpriv m, ch;
int main(void){ secp521r1_context *c = secp521r1_context_preallocated_create(ctxbuf, SECP521R1_CONTEXT_NONE);
  sk[65]=7; tw[65]=3;
  if (!secp521r1_ec_pubkey_create(c, &pk, sk)) return 1;
  if (!secp521r1_ec_seckey_tweak_mul(c, sk, tw)) return 2;
  if (!secp521r1_hd_master(c, &m, seed, 32)) return 3;
  if (!secp521r1_hd_derive_priv(c, &ch, &m, 0x80000000UL)) return 4;
  return 0; }
