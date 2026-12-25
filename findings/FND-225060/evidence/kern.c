/* Reduced unit: the pinned 21x25 field kernels and the 32-bit branch of p521_mul64, unmodified text via #include. */
#include <stdint.h>
#define SECP256K1_WIDEMUL_INT64 1
#define SECP256K1_INLINE inline
#include "curves/secp521r1_field_mul.h"
void k_fe_mul(uint32_t *r, const uint32_t *a, const uint32_t *b) { p521_fe_mul_inner(r, a, b); }
void k_fe_sqr(uint32_t *r, const uint32_t *a) { p521_fe_sqr_inner(r, a); }
/* p521_mul64, 32-bit branch, copied from p521/src/scalar_impl.h lines 116-124 */
void k_mul64(uint64_t *hi, uint64_t *lo, uint64_t a, uint64_t b) {
    uint32_t a0 = (uint32_t)a, a1 = (uint32_t)(a >> 32);
    uint32_t b0 = (uint32_t)b, b1 = (uint32_t)(b >> 32);
    uint64_t p00 = (uint64_t)a0 * b0;
    uint64_t p01 = (uint64_t)a0 * b1;
    uint64_t p10 = (uint64_t)a1 * b0;
    uint64_t p11 = (uint64_t)a1 * b1;
    uint64_t mid = (p00 >> 32) + (p01 & 0xffffffffULL) + (p10 & 0xffffffffULL);
    *lo = (p00 & 0xffffffffULL) | (mid << 32);
    *hi = p11 + (p01 >> 32) + (p10 >> 32) + (mid >> 32);
}
/* modinv32 product shape, p521/src/modinv32_impl.h lines 308-309 */
void k_de(int64_t *cd, int64_t *ce, int32_t u, int32_t v, int32_t q, int32_t r, int32_t di, int32_t ei) {
    *cd = (int64_t)u * di + (int64_t)v * ei;
    *ce = (int64_t)q * di + (int64_t)r * ei;
}
