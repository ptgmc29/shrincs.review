#include "p521_impl.h"

/* Force out-of-line emission of the static constant-time zero test. */
int (*volatile h_p521_normalizes_to_zero)(const p521_fe *) = p521_fe_impl_normalizes_to_zero;
