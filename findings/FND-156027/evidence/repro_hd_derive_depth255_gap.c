#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "include/secp521r1.h"
#include "include/secp521r1_hd.h"

int main(void) {
    secp521r1_context *ctx = secp521r1_context_create(SECP521R1_CONTEXT_SIGN);
    unsigned char seed[64] = {0};
    secp521r1_hd_xpriv xp, ch_priv;
    secp521r1_hd_xpub pub, ch_pub;
    assert(secp521r1_hd_master(ctx, &xp, seed, 64) == 1);
    assert(secp521r1_hd_xpub_from_xpriv(ctx, &pub, &xp) == 1);
    xp.data[7] = 255;
    pub.data[7] = 255;
    int rp = secp521r1_hd_derive_priv(ctx, &ch_priv, &xp, 0);
    int rpub = secp521r1_hd_derive_pub(ctx, &ch_pub, &pub, 0);
    printf("hd_derive_depth255: priv=%d pub=%d\n", rp, rpub);
    assert(rp == 0 && rpub == 0);
    secp521r1_context_destroy(ctx);
    return 0;
}
