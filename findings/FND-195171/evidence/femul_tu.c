/* Wrapper TU: compiles the pinned 21x25 field multiply exactly as written
   (libsecp521r1 5576d1da p521/src/curves/secp521r1_field_mul.h). */
#include <stdint.h>
#define SECP256K1_WIDEMUL_INT64 1
#define SECP256K1_INLINE inline
#include "curves/secp521r1_field_mul.h"
void fe_mul_ext(uint32_t *r, const uint32_t *a, const uint32_t *b) { p521_fe_mul_inner(r, a, b); }
void fe_sqr_ext(uint32_t *r, const uint32_t *a) { p521_fe_sqr_inner(r, a); }
