/* Bare-metal MC68000 harness: one translation unit with the pinned libsecp521r1 (portable 21x25/INT64 backend).
   Input at IN (op byte + 66-byte a + 66-byte b), output at OUT, done flag written to DONE. No libc. */
#include <stddef.h>
#include "secp521r1.c"
#define IN   ((volatile unsigned char *)0x00E00000)
#define OUT  ((volatile unsigned char *)0x00E00400)
#define DONE (*(volatile unsigned long *)0x00EFFF00)
void *memset(void*d,int c,size_t n){unsigned char*p=d;while(n--)*p++=(unsigned char)c;return d;}
void *memcpy(void*d,const void*s,size_t n){unsigned char*p=d;const unsigned char*q=s;while(n--)*p++=*q++;return d;}
void *memmove(void*d,const void*s,size_t n){unsigned char*p=d;const unsigned char*q=s;if(p<q)while(n--)*p++=*q++;else{p+=n;q+=n;while(n--)*--p=*--q;}return d;}
int memcmp(const void*a,const void*b,size_t n){const unsigned char*p=a,*q=b;for(;n;n--,p++,q++)if(*p!=*q)return *p-*q;return 0;}
size_t strlen(const char*s){size_t n=0;while(s[n])n++;return n;}
void abort(void){DONE=0xDEAD;for(;;);}
static unsigned char heap[262144]; static size_t hp;
void free(void*p){(void)p;} void *malloc(size_t n){void*r=heap+hp;hp+=(n+7)&~(size_t)7;if(hp>sizeof heap)abort();return r;}
FILE *stderr; int fprintf(FILE*f,const char*s,...){(void)f;(void)s;return 0;} int fputs(const char*s,FILE*f){(void)s;(void)f;return 0;}
void _start(void){
  unsigned char a[66],b[66],r[133]; int i,of; unsigned char op=IN[0];
  for(i=0;i<66;i++){a[i]=IN[1+i];b[i]=IN[67+i];}
  for(i=0;i<133;i++)r[i]=0;
  if(op=='m'||op=='q'){ p521_fe fa,fb,fr; p521_fe_impl_set_bytes_mod(&fa,a); p521_fe_impl_set_bytes_mod(&fb,b);
      DONE=1; /* timing window start */
      if(op=='m') p521_fe_impl_mul(&fr,&fa,&fb); else p521_fe_impl_sqr(&fr,&fa);
      DONE=2; /* timing window end */
      p521_fe_impl_normalize(&fr); p521_fe_impl_get_bytes(r,&fr); }
  else if(op=='s'||op=='i'){ p521_scalar sa,sb,sr;
      p521_scalar_set_b66(&sa,a,&of); p521_scalar_set_b66(&sb,b,&of);
      DONE=1;
      if(op=='s') p521_scalar_mul(&sr,&sa,&sb); else p521_scalar_inverse(&sr,&sa);
      DONE=2;
      p521_scalar_get_b66(r,&sr); }
  else if(op=='g'){ static secp521r1_context *ctx; secp521r1_pubkey pk; size_t len=133;
      if(!ctx) ctx=secp521r1_context_create(SECP521R1_CONTEXT_NONE);
      DONE=1;
      if(!secp521r1_ec_pubkey_create(ctx,&pk,a)) r[0]=0xEE;
      DONE=2;
      if(r[0]!=0xEE) (void)secp521r1_ec_pubkey_serialize(ctx,r,&len,&pk,SECP521R1_EC_UNCOMPRESSED); }
  for(i=0;i<133;i++)OUT[i]=r[i];
  DONE=3; for(;;);
}
