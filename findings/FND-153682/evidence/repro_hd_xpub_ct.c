#include <stdio.h>
#include <string.h>
#include <valgrind/memcheck.h>
#include "secp521r1.h"
#include "secp521r1_hd.h"

int main(void) {
    secp521r1_context *ctx = secp521r1_context_create(SECP521R1_CONTEXT_DECLASSIFY);
    unsigned char seed[64];
    secp521r1_hd_xpriv m, ch;
    secp521r1_hd_xpub mp, child_mp, chp, gchp;
    int ret, i;

    for (i = 0; i < 64; i++) seed[i] = (unsigned char)i;
    VALGRIND_MAKE_MEM_UNDEFINED(seed, sizeof(seed));

    ret = secp521r1_hd_master(ctx, &m, seed, sizeof(seed));
    VALGRIND_MAKE_MEM_DEFINED(&ret, sizeof(ret));
    if (!ret) return 1;

    ret = secp521r1_hd_xpub_from_xpriv(ctx, &mp, &m);
    VALGRIND_MAKE_MEM_DEFINED(&ret, sizeof(ret));
    if (!ret) return 2;

    /* Check Valgrind definedness of mp.data[16..79] (chain code) vs mp.data[80..145] (pubkey) */
    {
        unsigned char vbits[146];
        int undef_hdr = 0, undef_cc = 0, undef_pk = 0;
        VALGRIND_GET_VBITS(mp.data, vbits, 146);
        for (i = 0; i < 16; i++) if (vbits[i]) undef_hdr++;
        for (i = 16; i < 80; i++) if (vbits[i]) undef_cc++;
        for (i = 80; i < 146; i++) if (vbits[i]) undef_pk++;
        printf("After hd_xpub_from_xpriv(master): undef bytes hdr[0..15]=%d cc[16..79]=%d pk[80..145]=%d\n",
               undef_hdr, undef_cc, undef_pk);
    }

    /* Now derive normal public child directly from mp (without manual VALGRIND_MAKE_MEM_DEFINED(&mp)) */
    ret = secp521r1_hd_derive_pub(ctx, &child_mp, &mp, 0);
    printf("hd_derive_pub(master xpub, 0) ret=%d\n", ret);

    /* Also test hardened child -> xpub_from_xpriv -> derive_pub */
    ret = secp521r1_hd_derive_priv(ctx, &ch, &m, (unsigned int)SECP521R1_HD_HARDENED_BIT | 7U);
    VALGRIND_MAKE_MEM_DEFINED(&ret, sizeof(ret));
    if (!ret) return 3;

    ret = secp521r1_hd_xpub_from_xpriv(ctx, &chp, &ch);
    VALGRIND_MAKE_MEM_DEFINED(&ret, sizeof(ret));
    if (!ret) return 4;

    {
        unsigned char vbits[146];
        int undef_hdr = 0, undef_cc = 0, undef_pk = 0;
        VALGRIND_GET_VBITS(chp.data, vbits, 146);
        for (i = 0; i < 16; i++) if (vbits[i]) undef_hdr++;
        for (i = 16; i < 80; i++) if (vbits[i]) undef_cc++;
        for (i = 80; i < 146; i++) if (vbits[i]) undef_pk++;
        printf("After hd_xpub_from_xpriv(hardened child): undef bytes hdr[0..15]=%d cc[16..79]=%d pk[80..145]=%d\n",
               undef_hdr, undef_cc, undef_pk);
    }

    ret = secp521r1_hd_derive_pub(ctx, &gchp, &chp, 0);
    printf("hd_derive_pub(hardened xpub, 0) ret=%d\n", ret);

    secp521r1_context_destroy(ctx);
    return 0;
}
