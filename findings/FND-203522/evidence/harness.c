#include <stddef.h>
#include <stdint.h>
#include "secp521r1.h"
/* minimal libc for a freestanding XScale image run under unicorn */
static unsigned char heap[8u<<20]; static size_t hp;
void *malloc(size_t n){ void *p; n=(n+15)&~(size_t)15; if(hp+n>sizeof heap) return 0; p=heap+hp; hp+=n; return p; }
void free(void *p){ (void)p; }
void *memcpy(void *d,const void *s,size_t n){ unsigned char *a=d; const unsigned char *b=s; while(n--) *a++=*b++; return d; }
void *memmove(void *d,const void *s,size_t n){ unsigned char *a=d; const unsigned char *b=s; if(a<b){while(n--) *a++=*b++;} else {a+=n;b+=n;while(n--) *--a=*--b;} return d; }
void *memset(void *d,int c,size_t n){ unsigned char *a=d; while(n--) *a++=(unsigned char)c; return d; }
int memcmp(const void *x,const void *y,size_t n){ const unsigned char *a=x,*b=y; for(;n;n--,a++,b++) if(*a!=*b) return *a-*b; return 0; }
int bcmp(const void *x,const void *y,size_t n){ return memcmp(x,y,n); }
void abort(void){ for(;;); }
void *stderr; int fprintf(void *f,const char *s,...){ (void)f;(void)s; return 0; }
volatile int mark_v; volatile unsigned result_v;
__attribute__((noinline)) void mark(int m){ mark_v=m; }
static void fill(unsigned char *k, unsigned seed){ int i; unsigned s=seed*2654435761u+1; memset(k,0,66); k[1]=0x01; for(i=2;i<66;i++){ s=s*1103515245u+12345u; k[i]=(unsigned char)(s>>16);} }
int main(void){
  secp521r1_context *ctx = secp521r1_context_create(SECP521R1_CONTEXT_NONE);
  unsigned char sk[66], msg[64]; secp521r1_ecdsa_signature sig; secp521r1_pubkey pk; unsigned s; int r=0;
  memset(msg,0x5a,64);
  for(s=1;s<=NKEYS;s++){
    fill(sk,s);
    mark(1000+s); r += secp521r1_ecdsa_sign(ctx,&sig,msg,sk,NULL,NULL);
    mark(2000+s); r += secp521r1_ec_pubkey_create(ctx,&pk,sk);
  }
  fill(sk,1); mark(1001); r += secp521r1_ecdsa_sign(ctx,&sig,msg,sk,NULL,NULL); /* repeat of key 1 */
  mark(9999); result_v=r; return r;
}
void __aeabi_unwind_cpp_pr0(void){} void __aeabi_unwind_cpp_pr1(void){}
void __aeabi_uldivmod(void){ for(;;); } /* only referenced by schnorr verify, not called */
