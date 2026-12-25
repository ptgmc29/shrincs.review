/* Freestanding PIC32MX (MIPS32 M4K) harness for the pinned libsecp521r1 single TU. The emulator writes
   op + two 66-byte big-endian inputs into inbuf, runs run_op(), and reads outbuf. No libc. */
#include "../lib/p521/src/secp521r1.c"
void *memset(void*d,int c,size_t n){unsigned char*p=d;while(n--)*p++=(unsigned char)c;return d;}
void *memcpy(void*d,const void*s,size_t n){unsigned char*p=d;const unsigned char*q=s;while(n--)*p++=*q++;return d;}
void *memmove(void*d,const void*s,size_t n){unsigned char*p=d;const unsigned char*q=s;if(p<q)while(n--)*p++=*q++;else{p+=n;q+=n;while(n--)*--p=*--q;}return d;}
int memcmp(const void*a,const void*b,size_t n){const unsigned char*p=a,*q=b;for(;n;n--,p++,q++)if(*p!=*q)return *p-*q;return 0;}
size_t strlen(const char*s){size_t n=0;while(s[n])n++;return n;}
void abort(void){for(;;);}
void free(void*p){(void)p;} void *malloc(size_t n){(void)n;return 0;}
FILE *stderr; int fprintf(FILE*f,const char*s,...){(void)f;(void)s;return 0;} int fputs(const char*s,FILE*f){(void)s;(void)f;return 0;}
unsigned char inbuf[1+66+66]; unsigned char outbuf[66];
void run_op(void){
  const unsigned char *a=inbuf+1,*b=inbuf+67; char op=(char)inbuf[0];
  if(op=='f'||op=='g'){ p521_fe fa,fb,fr; p521_fe_impl_set_bytes_mod(&fa,a); p521_fe_impl_set_bytes_mod(&fb,b);
      if(op=='f') p521_fe_impl_inv(&fr,&fa); else p521_fe_impl_mul(&fr,&fa,&fb);
      p521_fe_impl_normalize(&fr); p521_fe_impl_get_bytes(outbuf,&fr); }
  else { p521_scalar sa,sb,sr; int of; p521_scalar_set_b66(&sa,a,&of); p521_scalar_set_b66(&sb,b,&of);
    if(op=='m') p521_scalar_mul(&sr,&sa,&sb); else if(op=='i') p521_scalar_inverse(&sr,&sa); else p521_scalar_add(&sr,&sa,&sb);
    p521_scalar_get_b66(outbuf,&sr); }
  __asm__ volatile("break");
}
unsigned long long __udivdi3(unsigned long long a,unsigned long long b){(void)a;(void)b;for(;;);} /* stub: not reached in these ops */
