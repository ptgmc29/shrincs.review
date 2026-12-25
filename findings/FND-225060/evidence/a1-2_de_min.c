#include <stdint.h>
void de(int64_t *cd, int64_t *ce, int32_t u, int32_t v, int32_t q, int32_t r, int32_t di, int32_t ei) {
    *cd = (int64_t)u * di + (int64_t)v * ei;
    *ce = (int64_t)q * di + (int64_t)r * ei;
}
