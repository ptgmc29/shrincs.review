/* L6: emulation entry points (no CSR use) for the pinned library, rv32emc. */
#include <stddef.h>
#include <string.h>
#include "assumptions.h"
#include "util.h"
#include "field_impl.h"
#include "scalar_impl.h"
void *memset(void *d, int c, size_t n){ unsigned char *p=d; while(n--) *p++=(unsigned char)c; return d; }
void *memcpy(void *d, const void *s, size_t n){ unsigned char *p=d; const unsigned char *q=s; while(n--) *p++=*q++; return d; }
int memcmp(const void *a, const void *b, size_t n){ const unsigned char *p=a,*q=b; for(;n;n--,p++,q++) if(*p!=*q) return *p-*q; return 0; }
#define IN  ((unsigned char *)0x20080000)
#define OUT ((unsigned char *)0x20081000)
void em_scalar_inverse(void){ p521_scalar s, si; int of; p521_scalar_set_b66(&s, IN, &of); p521_scalar_inverse(&si, &s); p521_scalar_get_b66(OUT, &si); }
void em_fe_inv(void){ p521_fe a, r; p521_fe_set_bytes_mod(&a, IN); p521_fe_inv(&r, &a); p521_fe_normalize(&r); p521_fe_get_bytes(OUT, &r); }
void em_fe_mul(void){ p521_fe a, b, r; p521_fe_set_bytes_mod(&a, IN); p521_fe_set_bytes_mod(&b, IN+66); p521_fe_mul(&r, &b, &a); p521_fe_normalize(&r); p521_fe_get_bytes(OUT, &r); }
