#include <stddef.h>
void *memset(void *d, int c, size_t n){ unsigned char *p=d; while(n--) *p++=(unsigned char)c; return d;}
void *memcpy(void *d, const void *s, size_t n){ unsigned char *p=d; const unsigned char *q=s; while(n--) *p++=*q++; return d;}
void *memmove(void *d, const void *s, size_t n){ unsigned char *p=d; const unsigned char *q=s; if(p<q){while(n--)*p++=*q++;} else {p+=n;q+=n;while(n--)*--p=*--q;} return d;}
int memcmp(const void *a, const void *b, size_t n){ const unsigned char *p=a,*q=b; for(;n;n--,p++,q++) if(*p!=*q) return *p-*q; return 0;}
size_t strlen(const char *s){size_t n=0; while(s[n]) n++; return n;}
void abort(void){ __asm__ volatile("ebreak"); for(;;); }
void *malloc(size_t n){ (void)n; return 0; } void free(void *p){ (void)p; }
void *stderr; int fprintf(void *f, const char *fmt, ...){ (void)f; (void)fmt; return 0; }
int fputs(const char *s, void *f){(void)s;(void)f;return 0;}
