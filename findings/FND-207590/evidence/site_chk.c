/* Which libcalls p521_ecmult_gen makes in the rv32 model: wide (a high word nonzero) __muldi3, 32x32 __muldi3, __mulsi3. */
#include <stdio.h>
#include "secp521r1.c"
typedef unsigned int u32; typedef unsigned long long u64; typedef long long s64;
static unsigned long n32, nwide, nsi;
static u64 mul32(u32 a, u32 b){ u64 r=0,aa=a; int i; for(i=0;i<32;i++) if((b>>i)&1) r+=aa<<i; return r; }
s64 __muldi3(s64 u, s64 v){ u32 ulo=(u32)(u64)u,uhi=(u32)((u64)u>>32),vlo=(u32)(u64)v,vhi=(u32)((u64)v>>32);
  u64 lo=mul32(ulo,vlo); u32 hi=(u32)(lo>>32)+(u32)mul32(ulo,vhi)+(u32)mul32(uhi,vlo); if(uhi|vhi) nwide++; else n32++; return (s64)(((u64)hi<<32)|(u32)lo); }
int __mulsi3(int a,int b){ nsi++; return (int)(u32)mul32((u32)a,(u32)b); }
int main(void){ secp521r1_context *ctx=secp521r1_context_create(SECP521R1_CONTEXT_NONE); unsigned char seed[32], sk[66]; p521_gej pj; p521_scalar s; int j,of;
  for(j=0;j<32;j++) seed[j]=(unsigned char)(j*7+1); secp521r1_context_randomize(ctx,seed);
  for(j=0;j<66;j++) sk[j]=(unsigned char)(j*13+7); sk[0]&=1; p521_scalar_set_b66(&s,sk,&of);
  n32=nwide=nsi=0; p521_ecmult_gen(&ctx->ecmult_gen_ctx,&pj,&s);
  printf("ecmult_gen libcalls: __muldi3 32x32 (both high words 0) %lu, __muldi3 wide %lu, __mulsi3 %lu\n", n32, nwide, nsi);
  return 0; }
