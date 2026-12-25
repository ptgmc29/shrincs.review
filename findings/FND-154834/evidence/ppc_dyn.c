#include <stdio.h>
#include <string.h>
#define SECP521R1_STATIC
#define USE_FORCE_WIDEMUL_INT64 1
#define ENABLE_MODULE_EXTRAKEYS 1
#define ENABLE_MODULE_SCHNORRSIG 1
#include "secp521r1.c"

int main(int argc, char **argv) {
    secp521r1_context *ctx = secp521r1_context_create(SECP521R1_CONTEXT_NONE);
    unsigned char sig132[132], presig[132], t_sk[66], out_sk[66];
    int mode = (argc > 1) ? argv[1][0] - '0' : 0;
    int r;

    memset(presig, 0, sizeof(presig));
    memset(sig132, 0, sizeof(sig132));
    memset(t_sk, 0, sizeof(t_sk));
    t_sk[65] = 0; /* invalid adaptor_secret66 (0) -> valid == 0 in BOTH adapt cases! */

    if (mode == 0) {
        /* adaptor_adapt case A: overflow == 0, adaptor_secret66 == 0 (invalid) -> returns 0 */
        presig[131] = 1;
        r = secp521r1_adaptor_adapt(ctx, sig132, presig, t_sk);
        printf("adapt_no_ov_bad_sk=%d\n", r);
    } else if (mode == 1) {
        /* adaptor_adapt case B: overflow == 1 (z = 0xff^66 >= n), adaptor_secret66 == 0 (invalid) -> returns 0 */
        memset(presig + 66, 0xff, 66);
        r = secp521r1_adaptor_adapt(ctx, sig132, presig, t_sk);
        printf("adapt_ov_bad_sk=%d\n", r);
    } else if (mode == 2) {
        /* adaptor_extract case A: ov1 == 0, ov2 == 0, s == z -> t == 0 -> returns 0 */
        sig132[131] = 5; presig[131] = 5;
        r = secp521r1_adaptor_extract(ctx, out_sk, sig132, presig, NULL);
        printf("extract_no_ov_zero_t=%d\n", r);
    } else if (mode == 3) {
        /* adaptor_extract case B: ov1 == 1 (s = 0xff^66 >= n), ov2 == 0 -> returns 0 */
        memset(sig132 + 66, 0xff, 66); presig[131] = 5;
        r = secp521r1_adaptor_extract(ctx, out_sk, sig132, presig, NULL);
        printf("extract_ov1=%d\n", r);
    }
    secp521r1_context_destroy(ctx);
    return 0;
}
