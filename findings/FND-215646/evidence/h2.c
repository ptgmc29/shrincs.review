#include <stddef.h>
#include <stdint.h>
#include "../src/libsecp521r1/p521/src/secp521r1.c"
#include "../src/libsecp521r1/p521/src/precomputed_ecmult.c"
#include "../src/libsecp521r1/p521/src/precomputed_ecmult_gen.c"
unsigned char in_buf[66]; unsigned char out_buf[200]; int mode;
static unsigned char ctxbuf[1<<16] __attribute__((aligned(64)));
void entry(void) {
    secp521r1_context *ctx = secp521r1_context_preallocated_create(ctxbuf, SECP521R1_CONTEXT_NONE);
    secp521r1_pubkey pk; size_t len = 133;
    int ok = secp521r1_ec_pubkey_create(ctx, &pk, in_buf);
    out_buf[199] = (unsigned char)ok;
    secp521r1_ec_pubkey_serialize(ctx, out_buf, &len, &pk, SECP521R1_EC_UNCOMPRESSED);
    __asm__ volatile("ebreak");
}
