#include <stddef.h>
void *memcpy(void*d,const void*s,size_t n){unsigned char*a=d;const unsigned char*b=s;while(n--)*a++=*b++;return d;}
void *memset(void*d,int c,size_t n){unsigned char*a=d;while(n--)*a++=(unsigned char)c;return d;}
void *memmove(void*d,const void*s,size_t n){unsigned char*a=d;const unsigned char*b=s;if(a<b)while(n--)*a++=*b++;else{a+=n;b+=n;while(n--)*--a=*--b;}return d;}
int memcmp(const void*x,const void*y,size_t n){const unsigned char*a=x,*b=y;for(;n;n--,a++,b++)if(*a!=*b)return *a-*b;return 0;}
void abort(void){for(;;);}
/* constant-time 64x64->64 multiply from 32-bit hardware mul (16-bit split for the high parts) */
static unsigned mulhu32(unsigned a,unsigned b){unsigned al=a&0xffff,ah=a>>16,bl=b&0xffff,bh=b>>16;unsigned ll=al*bl,lh=al*bh,hl=ah*bl,hh=ah*bh;unsigned mid=(ll>>16)+(lh&0xffff)+(hl&0xffff);return hh+(lh>>16)+(hl>>16)+(mid>>16);}
unsigned long long __muldi3(unsigned long long a,unsigned long long b){unsigned al=(unsigned)a,ah=(unsigned)(a>>32),bl=(unsigned)b,bh=(unsigned)(b>>32);unsigned lo=al*bl;unsigned hi=mulhu32(al,bl)+al*bh+ah*bl;return ((unsigned long long)hi<<32)|lo;}
struct FILE; void *stderr; int fprintf(void*f,const char*s,...){return 0;}
int __modsi3(int a,int b){return a-(a/b)*b;} int __divsi3(int a,int b){unsigned ua=a<0?-a:a,ub=b<0?-b:b,q=0;int i;for(i=31;i>=0;i--)if((ua>>i)>=ub){ua-=ub<<i;q|=1u<<i;}return ((a<0)^(b<0))?-(int)q:(int)q;}
int __ctzsi2(unsigned x){int n=0;if(!x)return 32;while(!(x&1)){x>>=1;n++;}return n;} unsigned long long __udivdi3(unsigned long long a,unsigned long long b){unsigned long long q=0;int i;for(i=63;i>=0;i--)if((a>>i)>=b){a-=b<<i;q|=1ULL<<i;}return q;}
void *malloc(size_t n){return 0;} void free(void*p){} void *calloc(size_t a,size_t b){return 0;} void *realloc(void*p,size_t n){return 0;} size_t strlen(const char*s){size_t n=0;while(s[n])n++;return n;} int printf(const char*s,...){return 0;}
