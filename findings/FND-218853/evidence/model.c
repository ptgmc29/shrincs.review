/* Host model: every int64 product in p521_modinv32 / update_de_30 / update_fg_30(_var) goes through a
   copy of GCC 14.2 libgcc2.c __muldi3 + longlong.h generic umul_ppmm (what nios2-elf links), counting how
   often the carry test `if (__x1 < __x2)` (compiled on nios2 as bgeu r2,r9,.L2 -> fall-through) fires. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
static unsigned long g_calls, g_carry;
typedef unsigned int UWtype; typedef unsigned short UHWtype;
static int64_t muldi3_copy(int64_t u, int64_t v) {
  UWtype ul32=(UWtype)(uint64_t)u, uh32=(UWtype)((uint64_t)u>>32), vl32=(UWtype)(uint64_t)v, vh32=(UWtype)((uint64_t)v>>32);
  UWtype x0,x1,x2,x3; UHWtype a=ul32&0xffff,b=ul32>>16,c=vl32&0xffff,d=vl32>>16;
  x0=(UWtype)a*c; x1=(UWtype)a*d; x2=(UWtype)b*c; x3=(UWtype)b*d;
  x1 += x0>>16; x1 += x2;
  g_calls++;
  if (x1 < x2) { x3 += 1u<<16; g_carry++; }
  UWtype w1 = x3 + (x1>>16), w0 = (x1<<16) + (x0&0xffff);
  w1 += ul32*vh32 + uh32*vl32;
  return (int64_t)(((uint64_t)w1<<32)|w0);
}
#define M64(a,b) muldi3_copy((int64_t)(a),(int64_t)(b))
#include "src/secp521r1.c"
int main(int argc,char**argv){
  int n = argc>1?atoi(argv[1]):20; srand(12345);
  printf("op,trial,muldi3_calls,carry_taken\n");
  for(int t=0;t<n;t++){
    unsigned char b[66]; int of; p521_scalar x,r,chk; p521_fe fa,fr,fc;
    for(int i=0;i<66;i++) b[i]=rand()&0xff; b[0]&=1;
    p521_scalar_set_b66(&x,b,&of);
    g_calls=g_carry=0; p521_scalar_inverse(&r,&x);
    unsigned long c1=g_calls,k1=g_carry;
    p521_scalar_mul(&chk,&r,&x);
    printf("scalar_inverse,%d,%lu,%lu,%s\n",t,c1,k1,p521_scalar_is_one(&chk)?"ok":"WRONG");
    { p521_scalar y; unsigned char b2[66]; for(int i=0;i<66;i++) b2[i]=rand()&0xff; b2[0]&=1; p521_scalar_set_b66(&y,b2,&of);
      g_calls=g_carry=0; p521_scalar_mul(&chk,&x,&y); printf("scalar_mul,%d,%lu,%lu,ok\n",t,g_calls,g_carry); }
    p521_fe_set_bytes_mod(&fa,b);
    g_calls=g_carry=0; p521_fe_inv(&fr,&fa);
    unsigned long c2=g_calls,k2=g_carry;
    p521_fe_mul(&fc,&fr,&fa); p521_fe_normalize(&fc);
    p521_fe one; p521_fe_set_int(&one,1);
    printf("fe_inv,%d,%lu,%lu,%s\n",t,c2,k2,p521_fe_equal(&fc,&one)?"ok":"WRONG");
  }
}
/* tables unused by inverse paths; zero stubs so the model links */
const p521_ge_storage p521_pre_g[ECMULT_TABLE_SIZE_G];
const p521_ge_storage p521_pre_g_261[ECMULT_TABLE_SIZE_G];
const p521_ge_storage p521_ecmult_gen_prec_table[COMB_BLOCKS][COMB_POINTS];
