#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "include/secp521r1.h"
#include "include/secp521r1_hd.h"

int main(void) {
    secp521r1_context *ctx = secp521r1_context_create(SECP521R1_CONTEXT_SIGN);
    unsigned char seed[65];
    secp521r1_hd_xpriv xp;
    memset(seed, 0x42, sizeof(seed));
    int r31 = secp521r1_hd_master(ctx, &xp, seed, 31);
    int r32 = secp521r1_hd_master(ctx, &xp, seed, 32);
    int r64 = secp521r1_hd_master(ctx, &xp, seed, 64);
    int r65 = secp521r1_hd_master(ctx, &xp, seed, 65);
    printf("hd_master_seedlen: len31=%d len32=%d len64=%d len65=%d\n", r31, r32, r64, r65);
    assert(r31 == 0 && r32 == 1 && r64 == 1 && r65 == 0);
    secp521r1_context_destroy(ctx);
    return 0;
}
