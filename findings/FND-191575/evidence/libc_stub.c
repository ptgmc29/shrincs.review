#include <stddef.h>
void *memcpy(void *d, const void *s, size_t n){unsigned char*a=d;const unsigned char*b=s;while(n--)*a++=*b++;return d;}
void *memmove(void *d, const void *s, size_t n){unsigned char*a=d;const unsigned char*b=s;if(a<b){while(n--)*a++=*b++;}else{a+=n;b+=n;while(n--)*--a=*--b;}return d;}
void *memset(void *d, int c, size_t n){unsigned char*a=d;while(n--)*a++=(unsigned char)c;return d;}
int memcmp(const void *x, const void *y, size_t n){const unsigned char*a=x,*b=y;for(;n;n--,a++,b++)if(*a!=*b)return *a-*b;return 0;}
void abort(void){for(;;);} void *malloc(size_t n){(void)n;return 0;} void free(void*p){(void)p;}
void *stderr; int fprintf(void*f,const char*s,...){(void)f;(void)s;return 0;}
void __stack_chk_fail(void){for(;;);}
unsigned long long __udivdi3(unsigned long long a, unsigned long long b){unsigned long long q=0,r=0;int i;for(i=63;i>=0;i--){r=(r<<1)|((a>>i)&1);if(r>=b){r-=b;q|=1ULL<<i;}}return q;}
int __ctzsi2(unsigned x){int n=0;while(!(x&1)&&n<32){x>>=1;n++;}return n;}
