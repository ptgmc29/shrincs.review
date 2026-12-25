#include <stdio.h>
#include "include/shrincs.h"
#include "src/params.h"

int main(void) {
    printf("{\n");
    printf("  \"N\": %d,\n", N);
    printf("  \"WOTS_C_CHAIN_BITS\": %d,\n", WOTS_C_CHAIN_BITS);
    printf("  \"WOTS_C_CHAIN_COUNT\": %d,\n", WOTS_C_CHAIN_COUNT);
    printf("  \"WOTS_C_CHAIN_MAX\": %d,\n", WOTS_C_CHAIN_MAX);
    printf("  \"WOTS_C_CONSTANT_SUM\": %d,\n", WOTS_C_CONSTANT_SUM);
    printf("  \"COUNTER_BYTES\": %d,\n", COUNTER_BYTES);
    printf("  \"COUNTER_COUNT\": %d,\n", COUNTER_COUNT);
    printf("  \"SHRINCS_WOTS_PK_BYTES\": %d,\n", SHRINCS_WOTS_PK_BYTES);
    printf("  \"SHRINCS_WOTS_SK_SEED_BYTES\": %d,\n", SHRINCS_WOTS_SK_SEED_BYTES);
    printf("  \"SHRINCS_WOTS_PK_SEED_BYTES\": %d,\n", SHRINCS_WOTS_PK_SEED_BYTES);
    printf("  \"SHRINCS_WOTS_MSG_BYTES\": %d,\n", SHRINCS_WOTS_MSG_BYTES);
    printf("  \"SHRINCS_WOTS_SIG_BYTES\": %d\n", SHRINCS_WOTS_SIG_BYTES);
    printf("}\n");
    return 0;
}
