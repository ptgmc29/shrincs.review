#include <stdio.h>
#include <string.h>
#include "secp521r1.h"
#include "secp521r1_hd.h"

int main(void) {
    secp521r1_context *ctx = secp521r1_context_create(SECP521R1_CONTEXT_NONE);
    unsigned char seed[64];
    secp521r1_hd_xpriv orig_xpriv;
    secp521r1_hd_xpub expected_xpub, trunc_expected_xpub;
    unsigned char buf[146 + 146];
    int i, ret;

    for (i = 0; i < 64; i++) seed[i] = (unsigned char)(i + 1);
    if (!secp521r1_hd_master(ctx, &orig_xpriv, seed, sizeof(seed))) return 1;
    if (!secp521r1_hd_xpub_from_xpriv(ctx, &expected_xpub, &orig_xpriv)) return 2;

    /* Test shifted overlap k = 145 (zeroes low byte of scalar) and k = 82 (zeroes low 64 bytes of scalar!) */
    for (int k_idx = 0; k_idx < 2; k_idx++) {
        int k = (k_idx == 0) ? 145 : 82;
        secp521r1_hd_xpriv *xp_in;
        secp521r1_hd_xpub *xpub_out;
        secp521r1_hd_xpriv trunc_xpriv = orig_xpriv;

        /* Ensure orig_xpriv scalar has nonzero high byte before offset k and nonzero tail at >= k */
        if (orig_xpriv.data[80] == 0 && orig_xpriv.data[81] == 0) {
            trunc_xpriv.data[81] = 0x42;
            orig_xpriv.data[81] = 0x42;
            secp521r1_hd_xpub_from_xpriv(ctx, &expected_xpub, &orig_xpriv);
        }
        memset(trunc_xpriv.data + k, 0, (size_t)(146 - k));
        if (!secp521r1_hd_xpub_from_xpriv(ctx, &trunc_expected_xpub, &trunc_xpriv)) {
            printf("k=%d: trunc_xpriv invalid\n", k);
            continue;
        }

        memset(buf, 0, sizeof(buf));
        memcpy(buf, orig_xpriv.data, 146);
        xp_in = (secp521r1_hd_xpriv *)(buf);
        xpub_out = (secp521r1_hd_xpub *)(buf + k);

        ret = secp521r1_hd_xpub_from_xpriv(ctx, xpub_out, xp_in);
        int matches_orig = (memcmp(xpub_out->data + 80, expected_xpub.data + 80, 66) == 0);
        int matches_trunc = (memcmp(xpub_out->data + 80, trunc_expected_xpub.data + 80, 66) == 0);
        printf("k=%d: ret=%d matches_orig_pubkey=%d matches_truncated_scalar_pubkey=%d\n",
               k, ret, matches_orig, matches_trunc);
    }

    secp521r1_context_destroy(ctx);
    return 0;
}
