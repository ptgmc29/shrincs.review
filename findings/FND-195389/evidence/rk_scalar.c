/* Logs, for every p521_scalar_mul(r, a, b) call, the s_mul cycles of the 81 MULs of its first p521_mul_acc
   on Rocket MulDiv (mulUnroll=8, mulEarlyOut): riscv64 clang -O2 puts b->d[j] in rs1 (9 MULs per word),
   riscv64 gcc 13 -O2 puts a->d[i] in rs1 (9 MULs per word). Also logs the full a and b. */
#include <stdio.h>
#include <string.h>
#include <stdint.h>
#include <stdlib.h>
#include "secp521r1.h"
#include "secp521r1_extrakeys.h"
#include "secp521r1_schnorrsig.h"
unsigned long long rk_cyc, rk_calls, rk_eout;
static unsigned rk_lat(uint64_t x){int c; for(c=1;c<7;c++) if((x>>(8*c))==0) return c+1; return 8;}
static int logon=0;
void rk_scmul_log(const uint64_t *a, const uint64_t *b){
  int i; unsigned cl=0,gc=0; if(!logon) return;
  for(i=0;i<9;i++){cl+=9*rk_lat(b[i]); gc+=9*rk_lat(a[i]);}
  printf("MUL clang=%u gcc=%u a=",cl,gc); for(i=8;i>=0;i--) printf("%016llx",(unsigned long long)a[i]);
  printf(" b="); for(i=8;i>=0;i--) printf("%016llx",(unsigned long long)b[i]); printf("\n");
}
static unsigned long long s=0x9e3779b97f4a7c15ULL; static unsigned char rb(void){s^=s<<13;s^=s>>7;s^=s<<17;return (unsigned char)(s>>11);}
static void hex(const char*t,const unsigned char*p,int n){int i; printf("%s",t); for(i=0;i<n;i++) printf("%02x",p[i]); printf("\n");}
int main(int argc,char**argv){
  int N=argc>1?atoi(argv[1]):200, i,j;
  secp521r1_context*ctx=secp521r1_context_create(SECP521R1_CONTEXT_NONE);
  unsigned char k[66], m[64], c132[132]; secp521r1_ecdsa_signature sig; secp521r1_keypair kp; unsigned char aux[32];
  for(i=0;i<N;i++){
    do{ for(j=0;j<66;j++) k[j]=rb(); k[0]&=1; }while(!secp521r1_ec_seckey_verify(ctx,k));
    for(j=0;j<64;j++) m[j]=rb();
    printf("ECDSA %d\n",i); hex("d=",k,66); hex("m=",m,64);
    logon=1; if(!secp521r1_ecdsa_sign(ctx,&sig,m,k,NULL,NULL)) return 2; logon=0;
    secp521r1_ecdsa_signature_serialize_compact(ctx,c132,&sig); hex("sig=",c132,132);
    if(!secp521r1_keypair_create(ctx,&kp,k)) return 3;
    for(j=0;j<32;j++) aux[j]=rb();
    printf("SCHNORR %d\n",i);
    logon=1; if(!secp521r1_schnorrsig_sign(ctx,c132,m,64,&kp,aux)) { logon=0; printf("schnorr api mismatch\n"); }
    logon=0;
  }
  return 0;}
