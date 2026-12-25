/* Isolates p521_fe_impl_normalize (21x25) as one external function for -S inspection. */
#include "field_impl.h"
void wrap_normalize(p521_fe *r) { p521_fe_impl_normalize(r); }
