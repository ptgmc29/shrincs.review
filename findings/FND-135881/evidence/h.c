/* Harness (not upstream code): exercises p521_fe_impl_mul_int_unchecked the
 * way callers do -- through the p521_fe_mul_int macro with literal 2,3,4,8. */
#include "field_impl.h"
void mi_var(p521_fe *r, int a) { p521_fe_impl_mul_int_unchecked(r, a); }
void mi2(p521_fe *r) { p521_fe_mul_int(r, 2); }
void mi3(p521_fe *r) { p521_fe_mul_int(r, 3); }
void mi4(p521_fe *r) { p521_fe_mul_int(r, 4); }
void mi8(p521_fe *r) { p521_fe_mul_int(r, 8); }
