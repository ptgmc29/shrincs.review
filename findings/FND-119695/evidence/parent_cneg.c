/* parent_cneg.c - the same check on the parent library's secp256k1_scalar_cond_negate
 * (src/scalar_4x64_impl.h / scalar_8x32_impl.h in the same checkout), for comparison. */
#include "secp256k1.c"
#include <stdio.h>
int main(void) {
    int flagv, ok = 1;
    for (flagv = 0; flagv <= 1; flagv++) {
        secp256k1_scalar a, want; int flag = flagv, ret;
        secp256k1_scalar_set_int(&a, 0x172a3c4d);
        want = a; if (flagv) secp256k1_scalar_negate(&want, &want);
        SECP256K1_CHECKMEM_UNDEFINE(&flag, sizeof(flag));
        ret = secp256k1_scalar_cond_negate(&a, flag);
        SECP256K1_CHECKMEM_DEFINE(&a, sizeof(a));
        SECP256K1_CHECKMEM_DEFINE(&ret, sizeof(ret));
        ok &= secp256k1_scalar_eq(&a, &want) && ret == (flagv ? -1 : 1);
        printf("flag %d: returned %2d\n", flagv, ret);
    }
    printf("arithmetic %s\n", ok ? "correct" : "WRONG");
    return ok ? 0 : 1;
}
