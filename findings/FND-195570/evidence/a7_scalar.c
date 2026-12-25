/* ARM7TDMI (ARM DDI 0210C s6.20) cycle model for the UMULL/UMLAL in p521_mul_acc, using the Rs operands the
   pinned code gets on -mcpu=arm7tdmi -marm: clang 22 -O2/-Os Rs = a_lo, a_hi, a_hi, a_lo per (i,j);
   arm-none-eabi-gcc 13.2 -O2 Rs = b_lo, a_lo, b_lo, b_hi. m = 1 if Rs[31:8]==0, 2 if Rs[31:16]==0,
   3 if Rs[31:24]==0, else 4 (unsigned long multiply: only the all-zero case). Only the m-dependent I cycles
   are summed (constant S and +1/+2 I omitted). Logs every p521_mul_acc call made inside signing. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include "secp521r1.h"
#include "secp521r1_extrakeys.h"
#include "secp521r1_schnorrsig.h"
static unsigned m7(uint32_t x){ if(!(x>>8))return 1; if(!(x>>16))return 2; if(!(x>>24))return 3; return 4; }
static int logon=0;
void a7_log(const uint64_t *a, int an, const uint64_t *b, int bn){
  int i,j; unsigned long cl=0,gc=0; if(!logon) return;
  for(i=0;i<an;i++) for(j=0;j<bn;j++){
    uint32_t al=(uint32_t)a[i], ah=(uint32_t)(a[i]>>32), bl=(uint32_t)b[j], bh=(uint32_t)(b[j]>>32);
    cl+=m7(al)+m7(ah)+m7(ah)+m7(al); gc+=m7(bl)+m7(al)+m7(bl)+m7(bh); }
  printf("ACC an=%d bn=%d clang=%lu gcc=%lu a=",an,bn,cl,gc); for(i=an-1;i>=0;i--) printf("%016llx",(unsigned long long)a[i]);
  printf(" b="); for(j=bn-1;j>=0;j--) printf("%016llx",(unsigned long long)b[j]); printf("\n");
}
static unsigned long long s=0x9e3779b97f4a7c15ULL; static unsigned char rb(void){s^=s<<13;s^=s>>7;s^=s<<17;return (unsigned char)(s>>11);}
static void hex(const char*t,const unsigned char*p,int n){int i; printf("%s",t); for(i=0;i<n;i++) printf("%02x",p[i]); printf("\n");}
int main(int argc,char**argv){
  int N=argc>1?atoi(argv[1]):100,i,j;
  secp521r1_context*ctx=secp521r1_context_create(SECP521R1_CONTEXT_NONE);
  unsigned char k[66],m[64],c132[132],aux[32]; secp521r1_ecdsa_signature sig; secp521r1_keypair kp;
  for(i=0;i<N;i++){
    do{ for(j=0;j<66;j++) k[j]=rb(); k[0]&=1; }while(!secp521r1_ec_seckey_verify(ctx,k));
    for(j=0;j<64;j++) m[j]=rb();
    printf("ECDSA %d\n",i); hex("d=",k,66); hex("m=",m,64);
    logon=1; if(!secp521r1_ecdsa_sign(ctx,&sig,m,k,NULL,NULL)) return 2; logon=0;
    secp521r1_ecdsa_signature_serialize_compact(ctx,c132,&sig); hex("sig=",c132,132);
    if(!secp521r1_keypair_create(ctx,&kp,k)) return 3;
    for(j=0;j<32;j++) aux[j]=rb();
    printf("SCHNORR %d\n",i);
    logon=1; if(!secp521r1_schnorrsig_sign(ctx,c132,m,64,&kp,aux)) return 4; logon=0;
    hex("ssig=",c132,132);
  }
  return 0;}
