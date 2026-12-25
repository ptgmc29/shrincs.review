/* inserted at the top of a COPY of p521/src/modinv32_impl.h; every (int64_t)X * Y outside VERIFY_CHECK became L6MUL(X,Y) (32 sites), and the 4 products in p521_mul64 (scalar_impl.h:118-121) likewise. Predicate = the jbt .L2 in csky __muldi3 not taken (cmphs fails). */
#include <stdint.h>
static unsigned long l6_calls, l6_carry;
static int64_t L6MUL(int64_t a, int64_t b){ uint32_t ul=(uint32_t)a, vl=(uint32_t)b;
 uint32_t x0=(ul&0xffff)*(vl&0xffff), x1=(ul&0xffff)*(vl>>16), x2=(ul>>16)*(vl&0xffff);
 x1 += x0>>16; x1 += x2; l6_calls++; if (x1 < x2) l6_carry++; return a*b; }
