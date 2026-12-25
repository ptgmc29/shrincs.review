#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include "p521/include/secp521r1.h"

/* Clean-room public-API stack probe against unmodified rbitcoin-org/libsecp521r1
 * commit 5576d1da62415864b2046e0e208ad63f89d95258.
 * Build:
 *   gcc -O3 -g -I$REPO -I$REPO/src -I$REPO/include -I$REPO/p521/include -I$REPO/p521/src \
 *     repro_fe_cmov_vflag.c $REPO/p521/src/secp521r1.c \
 *     $REPO/p521/src/precomputed_ecmult.c $REPO/p521/src/precomputed_ecmult_gen.c \
 *     -o repro_fe_cmov_O3
 */

__attribute__((noinline))
static void paint_stack(void) {
    volatile unsigned char buf[12288];
    for (size_t i = 0; i < sizeof(buf); i++) buf[i] = 0xAA;
}

__attribute__((noinline))
static void read_stack(unsigned char out[12288]) {
    volatile unsigned char buf[12288];
    for (size_t i = 0; i < sizeof(buf); i++) out[i] = buf[i];
}

__attribute__((noinline))
static int call_tweak_mul(const secp521r1_context *ctx, secp521r1_pubkey *pk, const unsigned char tweak[66]) {
    return secp521r1_ec_pubkey_tweak_mul(ctx, pk, tweak);
}

__attribute__((noinline))
static int call_pubkey_create(const secp521r1_context *ctx, secp521r1_pubkey *pk, const unsigned char seckey[66]) {
    return secp521r1_ec_pubkey_create(ctx, pk, seckey);
}

int main(void) {
    secp521r1_context *ctx = secp521r1_context_create(SECP521R1_CONTEXT_NONE);
    unsigned char g_sk[66] = {0};
    g_sk[65] = 1;
    secp521r1_pubkey pk_base, pk;
    if (!secp521r1_ec_pubkey_create(ctx, &pk_base, g_sk)) return 1;

    static unsigned char s1[12288], s2[12288], st[12288];

    /* Detect the 4-slot volatile region in secp521r1_ec_pubkey_tweak_mul (q=1 vs q=17) */
    unsigned char t1[66] = {0}, t17[66] = {0};
    t1[65] = 1; t17[65] = 17;
    pk = pk_base; paint_stack(); if (!call_tweak_mul(ctx, &pk, t1)) return 2; read_stack(s1);
    pk = pk_base; paint_stack(); if (!call_tweak_mul(ctx, &pk, t17)) return 2; read_stack(s2);

    size_t tm_base = 0;
    int found_tm = 0;
    for (size_t i = 0; i + 16 <= sizeof(s1); i += 4) {
        uint32_t a[4], b[4];
        for (int j = 0; j < 4; j++) {
            memcpy(&a[j], s1 + i + 4 * j, 4);
            memcpy(&b[j], s2 + i + 4 * j, 4);
        }
        if (a[0] == 0 && a[1] == 0 && a[2] == 0 && a[3] == 0 &&
            b[0] == 1 && b[1] == 1 && b[2] == 1 && b[3] == 1) {
            tm_base = i; found_tm = 1; break;
        }
    }
    printf("=== secp521r1_ec_pubkey_tweak_mul (found_4slot_vflag=%d base=%zu) ===\n", found_tm, tm_base);
    if (found_tm) {
        unsigned int qs[] = {1, 3, 15, 17, 31, 33, 35, 63};
        for (size_t idx = 0; idx < sizeof(qs) / sizeof(qs[0]); idx++) {
            unsigned char t[66] = {0};
            t[65] = (unsigned char)qs[idx];
            pk = pk_base;
            paint_stack();
            if (!call_tweak_mul(ctx, &pk, t)) return 3;
            read_stack(st);
            uint32_t w[4];
            for (int j = 0; j < 4; j++) memcpy(&w[j], st + tm_base + 4 * j, 4);
            printf("  q=%2u: neg(0x390)=%u vflag_neg(0x394)=%u vflag_x(0x398)=%u vflag_y(0x39c)=%u\n",
                   qs[idx], w[0], w[1], w[2], w[3]);
        }
    }

    /* Detect the 3-slot volatile vflag region in secp521r1_ec_pubkey_create (k=1 vs k=2) */
    unsigned char ka[66] = {0}, kb[66] = {0};
    ka[65] = 1; kb[65] = 2;
    paint_stack(); if (!call_pubkey_create(ctx, &pk, ka)) return 4; read_stack(s1);
    paint_stack(); if (!call_pubkey_create(ctx, &pk, kb)) return 4; read_stack(s2);

    printf("=== secp521r1_ec_pubkey_create ===\n");
    for (size_t i = 0; i + 4 <= sizeof(s1); i += 4) {
        uint32_t v1, v2;
        memcpy(&v1, s1 + i, 4);
        memcpy(&v2, s2 + i, 4);
        if ((v1 == 0 && v2 == 1) || (v1 == 1 && v2 == 0)) {
            printf("  0/1 surviving slot offset %zu: k=1 -> %u, k=2 -> %u\n", i, v1, v2);
        }
    }

    secp521r1_context_destroy(ctx);
    return 0;
}
