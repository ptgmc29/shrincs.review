/* Freestanding ColdFire (MCF5208) harness: links the pinned libsecp521r1 single TU and calls internal constant-time scalar
   functions on inputs read from stdin. No libc: Linux m68k syscalls via trap #0. */
#include "../lib/p521/src/secp521r1.c"
static long sys3(long n,long a,long b,long c){register long d0 __asm__("d0")=n;register long d1 __asm__("d1")=a;register long d2 __asm__("d2")=b;register long d3 __asm__("d3")=c;
  __asm__ volatile("trap #0":"+d"(d0):"d"(d1),"d"(d2),"d"(d3):"memory");return d0;}
void *memset(void*d,int c,size_t n){unsigned char*p=d;while(n--)*p++=(unsigned char)c;return d;}
void *memcpy(void*d,const void*s,size_t n){unsigned char*p=d;const unsigned char*q=s;while(n--)*p++=*q++;return d;}
void *memmove(void*d,const void*s,size_t n){unsigned char*p=d;const unsigned char*q=s;if(p<q)while(n--)*p++=*q++;else{p+=n;q+=n;while(n--)*--p=*--q;}return d;}
int memcmp(const void*a,const void*b,size_t n){const unsigned char*p=a,*q=b;for(;n;n--,p++,q++)if(*p!=*q)return *p-*q;return 0;}
size_t strlen(const char*s){size_t n=0;while(s[n])n++;return n;}
void abort(void){sys3(1,134,0,0);for(;;);}
void free(void*p){(void)p;} void *malloc(size_t n){(void)n;return 0;}
FILE *stderr; int fprintf(FILE*f,const char*s,...){(void)f;(void)s;return 0;} int fputs(const char*s,FILE*f){(void)s;(void)f;return 0;}
static void out(const unsigned char *b,int n){static const char h[]="0123456789abcdef";char o[300];int i;for(i=0;i<n;i++){o[2*i]=h[b[i]>>4];o[2*i+1]=h[b[i]&15];}o[2*n]='\n';sys3(4,1,(long)o,2*n+1);}
static int hx(char c){return c<='9'?c-'0':c-'a'+10;}
void _start(void){
  static char in[600]; unsigned char a[66],b[66],r[66]; int i,n=0,k;
  while(n<4+132*2+2){k=sys3(3,0,(long)in+n,600-n);if(k<=0)break;n+=k;}
  /* in: op char, space, 132 hex (a), space, 132 hex (b) */
  for(i=0;i<66;i++){a[i]=hx(in[2+2*i])*16+hx(in[3+2*i]);b[i]=hx(in[135+2*i])*16+hx(in[136+2*i]);}
  { p521_scalar sa,sb,sr; int of;
    p521_scalar_set_b66(&sa,a,&of); p521_scalar_set_b66(&sb,b,&of);
    if(in[0]=='m') p521_scalar_mul(&sr,&sa,&sb);
    else if(in[0]=='i') p521_scalar_inverse(&sr,&sa);
    else if(in[0]=='a') p521_scalar_add(&sr,&sa,&sb);
    else if(in[0]=='f'||in[0]=='g'){ p521_fe fa,fb,fr; p521_fe_impl_set_bytes_mod(&fa,a); p521_fe_impl_set_bytes_mod(&fb,b);
      if(in[0]=='f') p521_fe_impl_inv(&fr,&fa); else p521_fe_impl_mul(&fr,&fa,&fb);
      p521_fe_impl_normalize(&fr); p521_fe_impl_get_bytes(r,&fr); out(r,66); sys3(1,0,0,0); }
    else sr=sa;
    p521_scalar_get_b66(r,&sr); out(r,66); }
  sys3(1,0,0,0); for(;;);
}
