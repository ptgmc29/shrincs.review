#include <stdio.h>
#include <string.h>
#include "secp521r1.h"
#include "secp521r1_hd.h"

int main(void) {
    secp521r1_context *ctx = secp521r1_context_create(SECP521R1_CONTEXT_SIGN | SECP521R1_CONTEXT_VERIFY);
    unsigned char seed[32];
    union {
        secp521r1_hd_xpriv xpriv;
        unsigned char buf[146];
    } u_priv;
    union {
        secp521r1_hd_xpub xpub;
        unsigned char buf[146];
    } u_pub;
    unsigned char saved_priv[146], saved_pub[146];
    int r1, r2, r3, r4;

    memset(seed, 0x42, sizeof(seed));
    if (!secp521r1_hd_master(ctx, &u_priv.xpriv, seed, sizeof(seed))) return 1;
    if (!secp521r1_hd_xpub_from_xpriv(ctx, &u_pub.xpub, &u_priv.xpriv)) return 2;
    if (!secp521r1_hd_xpriv_serialize(ctx, saved_priv, &u_priv.xpriv)) return 3;
    if (!secp521r1_hd_xpub_serialize(ctx, saved_pub, &u_pub.xpub)) return 4;

    /* 1. In-place parse: valid serialized bytes wiped to 0 by memset before memcpy into tmp */
    memcpy(u_priv.buf, saved_priv, 146);
    r1 = secp521r1_hd_xpriv_parse(ctx, &u_priv.xpriv, u_priv.buf);
    printf("in-place hd_xpriv_parse returned %d (expected 1 if aliasing safe), first4=%02x%02x%02x%02x\n",
           r1, u_priv.buf[0], u_priv.buf[1], u_priv.buf[2], u_priv.buf[3]);

    memcpy(u_pub.buf, saved_pub, 146);
    r2 = secp521r1_hd_xpub_parse(ctx, &u_pub.xpub, u_pub.buf);
    printf("in-place hd_xpub_parse returned %d (expected 1 if aliasing safe), first4=%02x%02x%02x%02x\n",
           r2, u_pub.buf[0], u_pub.buf[1], u_pub.buf[2], u_pub.buf[3]);

    /* 2. Restore valid structs and invoke overlapping serialize (memcpy UB -> ASan abort) */
    if (!secp521r1_hd_xpriv_parse(ctx, &u_priv.xpriv, saved_priv)) return 5;
    if (!secp521r1_hd_xpub_parse(ctx, &u_pub.xpub, saved_pub)) return 6;

#ifdef TEST_OVERLAP_XPRIV_SER
    r3 = secp521r1_hd_xpriv_serialize(ctx, u_priv.buf, &u_priv.xpriv);
    printf("in-place hd_xpriv_serialize returned %d\n", r3);
#endif
#ifdef TEST_OVERLAP_XPUB_SER
    r4 = secp521r1_hd_xpub_serialize(ctx, u_pub.buf, &u_pub.xpub);
    printf("in-place hd_xpub_serialize returned %d\n", r4);
#endif

    secp521r1_context_destroy(ctx);
    return 0;
}
