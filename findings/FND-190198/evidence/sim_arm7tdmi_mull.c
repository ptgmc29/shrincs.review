/* ARM7TDMI MULL cycle model hooked into the pin's p521_fe_mul_inner (21x25, SECP256K1_WIDEMUL_INT64).
   For every 32x32->64 product, the multiplier operand Rs is a[i] (from clang arm7tdmi asm: umlal r7,r3,r6,r5 with r5=a[i]).
   ARM DDI 0210C s6.20: m=1 if Rs[31:8] all 0 or 1, 2 if Rs[31:16] ..., 3 if Rs[31:24] ..., else 4; MLAL = S+(m+2)I. */
#include <stdio.h>
#include <stdint.h>
static unsigned long long sim_m, sim_n, sim_hist[5];
static int mval(uint32_t x){ int32_t s=(int32_t)x;
  if ((s>>8)==0||(s>>8)==-1) return 1; if ((s>>16)==0||(s>>16)==-1) return 2; if ((s>>24)==0||(s>>24)==-1) return 3; return 4; }
#define P521_SIM_MULL(x) do { int m_ = mval((uint32_t)(x)); sim_m += m_; sim_n++; sim_hist[m_]++; } while (0)
#include "secp521r1.c"
#include <string.h>
#include <stdlib.h>
static void key(unsigned char *k, unsigned seed){ int i; unsigned s=seed*2654435761u+1; memset(k,0,66); k[0]=0; k[1]=0x01; for(i=2;i<66;i++){ s=s*1103515245u+12345u; k[i]=(unsigned char)(s>>16);} }
int main(void){
  secp521r1_context *ctx = secp521r1_context_create(SECP521R1_CONTEXT_NONE); { unsigned char seed[32]={9}; if (getenv("RANDOMIZE")) { if(!secp521r1_context_randomize(ctx,seed)) return 1; printf("context randomized\n"); } }
  unsigned char sk[66], sig[132], msg[32]={1,2,3}, aux[32]={0}; secp521r1_keypair kp; unsigned s; int r;
  printf("key  | fe_mul products | sum m (extra I-cycles over m=0) | m=1 m=2 m=3 m=4\n");
  for (s=1; s<=8; s++) {
    int rep;
    for (rep=0; rep<2; rep++) {
      key(sk,s); sim_m=sim_n=0; memset(sim_hist,0,sizeof sim_hist);
      r = secp521r1_keypair_create(ctx,&kp,sk); printf("k%u r%d keypair_create only | %llu | %llu | %llu %llu %llu %llu\n", s, rep, sim_n, sim_m, sim_hist[1],sim_hist[2],sim_hist[3],sim_hist[4]); sim_m=sim_n=0; memset(sim_hist,0,sizeof sim_hist); r &= secp521r1_schnorrsig_sign(ctx,sig,msg,32,&kp,aux);
      printf("k%u r%d schnorrsig_sign ok=%d | %llu | %llu | %llu %llu %llu %llu\n", s, rep, r, sim_n, sim_m, sim_hist[1],sim_hist[2],sim_hist[3],sim_hist[4]);
    }
  }
  /* single field multiply, same public b, two secret a values */
  { p521_fe a1,a2,b,o; unsigned char x[66]; int i;
    memset(x,0,66); x[65]=7; p521_fe_set_bytes_mod(&b,x);
    memset(x,0,66); x[0]=0x01; for(i=1;i<66;i++) x[i]=0x00; x[65]=0x05; p521_fe_set_bytes_mod(&a1,x);
    memset(x,0xff,66); x[0]=0x01; x[65]=0xfd; p521_fe_set_bytes_mod(&a2,x);
    sim_m=0; p521_fe_mul(&o,&a1,&b); printf("one fe_mul, a = 2^520+5 : sum m = %llu\n", sim_m);
    sim_m=0; p521_fe_mul(&o,&a2,&b); printf("one fe_mul, a = 2^521-3 : sum m = %llu\n", sim_m);
  }
  secp521r1_context_destroy(ctx); return 0; }
