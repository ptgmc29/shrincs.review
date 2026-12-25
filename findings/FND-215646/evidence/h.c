#include <stdint.h>
#include <stddef.h>
#include "util.h"
#include "field_impl.h"
#include "scalar_impl.h"
unsigned char in_buf[66];
unsigned char out_buf[66];
int mode;
void entry(void) {
    if (mode == 0) {
        p521_scalar s, r; int of;
        p521_scalar_set_b66(&s, in_buf, &of);
        p521_scalar_inverse(&r, &s);
        p521_scalar_get_b66(out_buf, &r);
    } else {
        p521_fe a; p521_fe r;
        p521_fe_set_bytes_mod(&a, in_buf);
        p521_fe_inv(&r, &a);
        p521_fe_normalize(&r);
        p521_fe_get_bytes(out_buf, &r);
    }
    __asm__ volatile("ebreak");
}
void *memset(void *d, int c, size_t n){ unsigned char *p=d; while(n--) *p++=(unsigned char)c; return d;}
void *memcpy(void *d, const void *s, size_t n){ unsigned char *p=d; const unsigned char *q=s; while(n--) *p++=*q++; return d;}
int memcmp(const void *a, const void *b, size_t n){ const unsigned char *p=a,*q=b; for(;n;n--,p++,q++) if(*p!=*q) return *p-*q; return 0;}
void abort(void){ __asm__ volatile("ebreak"); for(;;); }
