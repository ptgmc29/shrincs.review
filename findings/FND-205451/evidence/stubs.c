/* Freestanding libc stubs for the emulated harness (not timed: the trace counts only multiply instructions). */
#include <stddef.h>
void *memset(void *d, int c, size_t n){ unsigned char *p=d; while(n--) *p++=(unsigned char)c; return d; }
void *memcpy(void *d, const void *s, size_t n){ unsigned char *p=d; const unsigned char *q=s; while(n--) *p++=*q++; return d; }
void *memmove(void *d, const void *s, size_t n){ unsigned char *p=d; const unsigned char *q=s; if(p<q){while(n--) *p++=*q++;} else {p+=n;q+=n;while(n--) *--p=*--q;} return d; }
int memcmp(const void *a, const void *b, size_t n){ const unsigned char *p=a,*q=b; for(;n;n--,p++,q++) if(*p!=*q) return *p-*q; return 0; }
int bcmp(const void *a, const void *b, size_t n){ return memcmp(a,b,n); }
void abort(void){ for(;;); }
void *stderr; int fprintf(void *f, const char *s, ...){ (void)f;(void)s; return 0; }
void *malloc(size_t n){ (void)n; return 0; } void free(void *p){ (void)p; }

void _start(void){ for(;;); }
unsigned long long __udivdi3(unsigned long long a, unsigned long long b){ (void)a;(void)b; for(;;); } unsigned long long __umoddi3(unsigned long long a, unsigned long long b){ (void)a;(void)b; for(;;); }
