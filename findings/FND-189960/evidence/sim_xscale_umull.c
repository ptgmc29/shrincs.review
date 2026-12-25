/* Intel XScale UMULL/UMLAL resource-latency model hooked into the pin's p521_mul64 (SECP256K1_WIDEMUL_INT64 path,
   used by p521_mul_acc / p521_scalar_mul on 32-bit targets).
   From clang -mcpu=xscale asm of p521_mul_acc: umull r6,lr,r1,r2 / umlal lr,r10,r1,r3 / umull r9,r6,r0,r3 / umull lr,r1,r0,r2
   with r2:r3 = a[i] (lo:hi) and r0:r1 = b[j]: the multiplier operand Rs (Rm field) is a0 twice and a1 twice.
   Intel XScale Core Developer's Manual 273473-002, s10.4.4 Table 10-6: UMULL/UMLAL (S=0) take 1 more cycle of result
   and resource latency when Rs[31:15] != 0, and 1 more when Rs[31:27] != 0 (classes 0,1,2 below). */
#include <stdio.h>
#include <stdint.h>
static unsigned long long sim_c, sim_n, sim_hist[3];
static int cls(uint32_t x){ if ((x>>15)==0) return 0; if ((x>>27)==0) return 1; return 2; }
#define P521_SIM_MULL(x) do { int c_ = cls((uint32_t)(x)); sim_c += c_; sim_n++; sim_hist[c_]++; } while (0)
#include "secp521r1.c"
#include <string.h>
static void fill(unsigned char *k, unsigned seed){ int i; unsigned s=seed*2654435761u+1; memset(k,0,66); k[1]=0x01; for(i=2;i<66;i++){ s=s*1103515245u+12345u; k[i]=(unsigned char)(s>>16);} }
#define RST() do { sim_c=sim_n=0; memset(sim_hist,0,sizeof sim_hist); } while (0)
#define PR(l) printf("%s | products %llu | sum class (extra cycles) %llu | class0 %llu class1 %llu class2 %llu\n", l, sim_n, sim_c, sim_hist[0], sim_hist[1], sim_hist[2])
int main(void){
  secp521r1_context *ctx = secp521r1_context_create(SECP521R1_CONTEXT_NONE);
  unsigned char sk[66], msg[64]; secp521r1_ecdsa_signature sig; unsigned s; int r; char lab[80];
  memset(msg, 0x5a, 64);
  printf("model: XScale extra multiplier cycles in p521_mul64 products (fe_mul and modinv32 not counted)\n");
  for (s=1; s<=8; s++) { int rep; for (rep=0; rep<2; rep++) {
    fill(sk,s); RST(); r = secp521r1_ecdsa_sign(ctx,&sig,msg,sk,NULL,NULL);
    sprintf(lab, "key%u rep%d ecdsa_sign ok=%d", s, rep, r); PR(lab); } }
  /* one p521_scalar_mul, fixed public b, two secret a values */
  { p521_scalar a, b, o; unsigned char x[66]; int ov; int i;
    memset(x,0,66); for(i=2;i<66;i++) x[i]=(unsigned char)(0x80|i); p521_scalar_set_b66(&b,x,&ov);
    for (s=0; s<3; s++) {
      memset(x,0,66); x[1]=0x01;
      for(i=2;i<66;i++) x[i]= (s==0)? 0xff : (s==1)? (unsigned char)(0x37*i) : (((i-2)%4)==0 ? 0x00 : 0xa5);
      p521_scalar_set_b66(&a,x,&ov); RST(); p521_scalar_mul(&o,&a,&b);
      sprintf(lab, "one scalar_mul, a pattern %u", s); PR(lab); }
  }
  secp521r1_context_destroy(ctx); return 0; }
