/* The pinned library in its own translation unit; harness.c sees only these opaque wrappers,
   so the counters (read through opaque calls in model_helpers.c) cannot be read stale. */
#include "secp521r1.c"
void w_scalar_set_b66(p521_scalar *k, const unsigned char *b, int *of) { p521_scalar_set_b66(k, b, of); }
int w_scalar_is_zero(const p521_scalar *k) { return p521_scalar_is_zero(k); }
void w_scalar_inverse(p521_scalar *r, const p521_scalar *k) { p521_scalar_inverse(r, k); }
void w_scalar_mul(p521_scalar *r, const p521_scalar *a, const p521_scalar *b) { p521_scalar_mul(r, a, b); }
int w_scalar_is_one(const p521_scalar *a) { p521_scalar one; p521_scalar_set_int(&one, 1); return p521_scalar_eq(a, &one); }
int w_fe_set(p521_fe *a, const unsigned char *b) { return p521_fe_set_bytes_limit(a, b) && !p521_fe_normalizes_to_zero(a); }
void w_fe_inv(p521_fe *r, const p521_fe *a) { p521_fe_inv(r, a); }
void w_fe_mul(p521_fe *r, const p521_fe *a, const p521_fe *b) { p521_fe_mul(r, a, b); }
int w_fe_is_one(const p521_fe *a) { p521_fe t = *a, one; p521_fe_set_int(&one, 1); p521_fe_normalize(&t); return p521_fe_equal(&t, &one); }

_Static_assert(sizeof(p521_scalar) <= 512 && sizeof(p521_fe) <= 512, "storage");
