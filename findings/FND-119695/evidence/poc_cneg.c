/* poc_cneg.c - p521_scalar_cond_negate of rbitcoin-org/libsecp521r1
 * (5576d1da62415864b2046e0e208ad63f89d95258), p521/src/scalar_impl.h lines 537-544.
 *
 * The flag is marked "secret" for Valgrind (undefined), the function is called, and its two
 * results (the scalar and the returned sign) are marked public again afterwards. Any
 * "Conditional jump or move depends on uninitialised value(s)" report between those points
 * is a place where the generated code decides something from the flag.
 *
 * Build:  cc -g <level> -std=gnu99 -w -DECMULT_WINDOW_SIZE=13 -DVALGRIND -Ip521/include -Ip521/src -Isrc \
 *            poc_cneg.c p521/src/precomputed_ecmult.c p521/src/precomputed_ecmult_gen.c -o poc_cneg
 * Run:    valgrind -q --error-exitcode=42 ./poc_cneg
 * The program also prints the results, so the arithmetic can be compared between builds. */
#include "secp521r1.c"
#include <stdio.h>

int main(void) {
    static const unsigned char in[66] = { 0x00, 0x17, 0x2a, 0x3c, 0x4d, 0x5e, 0x6f, 0x70, 0x81, 0x92 };
    int flagv, ok = 1;
    for (flagv = 0; flagv <= 1; flagv++) {
        p521_scalar a, want; unsigned char out[66]; int flag = flagv, ret, i;
        p521_scalar_set_b66(&a, in, NULL);
        want = a; if (flagv) p521_scalar_negate(&want, &want);
        SECP256K1_CHECKMEM_UNDEFINE(&flag, sizeof(flag));      /* the flag is secret from here ... */
        ret = p521_scalar_cond_negate(&a, flag);
        SECP256K1_CHECKMEM_DEFINE(&a, sizeof(a));              /* ... to here */
        SECP256K1_CHECKMEM_DEFINE(&ret, sizeof(ret));
        p521_scalar_get_b66(out, &a);
        ok &= p521_scalar_eq(&a, &want) && ret == (flagv ? -1 : 1);
        printf("flag %d: returned %2d, scalar ", flagv, ret);
        for (i = 0; i < 6; i++) printf("%02x", out[i]);
        printf("...");
        for (i = 60; i < 66; i++) printf("%02x", out[i]);
        printf("\n");
    }
    printf("arithmetic %s\n", ok ? "correct" : "WRONG");
    return ok ? 0 : 1;
}
