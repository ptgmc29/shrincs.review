/* L10-lm32-nomul-fe-mul: 21x25 field multiply/square and pubkey_create under the LatticeMico32 no-multiplier libgcc helper model.
   Built for rv32 without M so every int64 product is a __muldi3 libcall (as on lm32-elf GCC default multilib), counted by lm32_helper_model.c. */
#include <stdio.h>
#include <string.h>
#include "secp521r1.c"
extern unsigned long g_calls, g_ins, g_ins_swap;
static unsigned long long st = 0x9e3779b97f4a7c15ULL;
static unsigned char rb(void){ st ^= st << 13; st ^= st >> 7; st ^= st << 17; return (unsigned char)(st >> 24); }
static int rnd_fe(p521_fe *a){ unsigned char b[66]; int j; for (j=0;j<66;j++) b[j]=rb(); b[0]&=1; return p521_fe_set_bytes_limit(a,b); }
static volatile uint32_t g_sink; static void sink(const p521_fe *r){ int k; for(k=0;k<21;k++) g_sink ^= r->n[k]; }
__attribute__((noinline)) static void w_mul(p521_fe *r,const p521_fe *a,const p521_fe *b){ p521_fe_mul(r,a,b); }
__attribute__((noinline)) static void w_sqr(p521_fe *r,const p521_fe *a){ p521_fe_sqr(r,a); }
static void (*volatile fmul)(p521_fe*,const p521_fe*,const p521_fe*) = w_mul; static void (*volatile fsqr)(p521_fe*,const p521_fe*) = w_sqr;
#define MM(v,lo,hi) do{ if((v)<lo)lo=(v); if((v)>hi)hi=(v);}while(0)
static unsigned long w[400];
static int distinct(unsigned long *v, int n){ int i,j,d=0; for(i=0;i<n;i++){ for(j=0;j<i;j++) if(v[j]==v[i]) break; if(j==i) d++; } return d; }
int main(int argc, char **argv) {
    int n = argc > 1 ? atoi(argv[1]) : 40, i, j, cnt; unsigned long v[400], lo, hi, clo, chi; unsigned long long h = 1469598103934665603ULL;
    p521_fe a, x, r, a0;
    printf("# lm32 default-multilib helper-instruction model (helper insns per call from libgcc2.c __muldi3 + lm32/_mulsi3.c as assembled by GCC 13.3 cc1), library @5576d1da 21x25\n");
    /* 1) fe_mul, both operands random */
    lo=clo=~0UL; hi=chi=0; cnt=0;
    for (i=0;i<n*5 && cnt<400;i++){ if(!rnd_fe(&a)||!rnd_fe(&x)) continue; g_calls=g_ins=g_ins_swap=0; fmul(&r,&a,&x); sink(&r); w[cnt]=g_ins_swap; v[cnt++]=g_ins; MM(g_ins,lo,hi); MM(g_calls,clo,chi); }
    printf("SUMMARY fe_mul random a,b: n=%d calls %lu..%lu helper insns %lu..%lu distinct %d\n", cnt, clo,chi,lo,hi, distinct(v,cnt));
    { unsigned long a1=~0UL,b1=0; int q; for(q=0;q<cnt;q++){ MM(w[q],a1,b1);} printf("        operands swapped: helper insns %lu..%lu spread %lu distinct %d\n", a1,b1,b1-a1,distinct(w,cnt)); }
    /* 2) fe_mul, a fixed public value, b secret random */
    rnd_fe(&a0); lo=~0UL; hi=0; cnt=0;
    for (i=0;i<n*5 && cnt<400;i++){ if(!rnd_fe(&x)) continue; g_ins=g_ins_swap=0; fmul(&r,&a0,&x); sink(&r); w[cnt]=g_ins_swap; v[cnt++]=g_ins; MM(g_ins,lo,hi); }
    printf("SUMMARY fe_mul fixed a, secret b: n=%d helper insns %lu..%lu distinct %d\n", cnt, lo,hi, distinct(v,cnt));
    { unsigned long a1=~0UL,b1=0; int q; for(q=0;q<cnt;q++){ MM(w[q],a1,b1);} printf("        operands swapped: helper insns %lu..%lu spread %lu distinct %d\n", a1,b1,b1-a1,distinct(w,cnt)); }
    lo=~0UL; hi=0; cnt=0;
    for (i=0;i<n*5 && cnt<400;i++){ if(!rnd_fe(&x)) continue; g_ins=g_ins_swap=0; fmul(&r,&x,&a0); sink(&r); w[cnt]=g_ins_swap; v[cnt++]=g_ins; MM(g_ins,lo,hi); }
    printf("SUMMARY fe_mul secret a, fixed b: n=%d helper insns %lu..%lu distinct %d\n", cnt, lo,hi, distinct(v,cnt));
    { unsigned long a1=~0UL,b1=0; int q; for(q=0;q<cnt;q++){ MM(w[q],a1,b1);} printf("        operands swapped: helper insns %lu..%lu spread %lu distinct %d\n", a1,b1,b1-a1,distinct(w,cnt)); }
    /* 3) fe_sqr */
    lo=clo=~0UL; hi=chi=0; cnt=0;
    for (i=0;i<n*5 && cnt<400;i++){ if(!rnd_fe(&a)) continue; g_calls=g_ins=g_ins_swap=0; fsqr(&r,&a); sink(&r); w[cnt]=g_ins_swap; v[cnt++]=g_ins; MM(g_ins,lo,hi); MM(g_calls,clo,chi); }
    printf("SUMMARY fe_sqr random a: n=%d calls %lu..%lu helper insns %lu..%lu distinct %d\n", cnt, clo,chi,lo,hi, distinct(v,cnt));
    { unsigned long a1=~0UL,b1=0; int q; for(q=0;q<cnt;q++){ MM(w[q],a1,b1);} printf("        operands swapped: helper insns %lu..%lu spread %lu distinct %d\n", a1,b1,b1-a1,distinct(w,cnt)); }
    /* 4) correctness: (a*b)*c == a*(b*c), a*a == sqr(a) */
    { int bad=0; for(i=0;i<200;i++){ p521_fe b2,c2,t1,t2; rnd_fe(&a); rnd_fe(&b2); rnd_fe(&c2);
        p521_fe_mul(&t1,&a,&b2); p521_fe_mul(&t1,&t1,&c2); p521_fe_mul(&t2,&b2,&c2); p521_fe_mul(&t2,&a,&t2);
        if(!p521_fe_equal(&t1,&t2)) bad++; p521_fe_mul(&t1,&a,&a); p521_fe_sqr(&t2,&a); if(!p521_fe_equal(&t1,&t2)) bad++; }
      printf("CHECK field identities wrong=%d of 400\n", bad); }
    /* 5) pubkey_create: unblinded default context, then randomized context (fixed seed) */
    { int pass; for (pass=0; pass<2; pass++) {
        secp521r1_context *ctx = secp521r1_context_create(SECP521R1_CONTEXT_NONE); unsigned char seed[32]; unsigned long first=0;
        if (pass==1){ for(j=0;j<32;j++) seed[j]=(unsigned char)(j*7+1); if(!secp521r1_context_randomize(ctx,seed)) return 1; }
        lo=clo=~0UL; hi=chi=0; cnt=0;
        for (i=0;i<n;i++){ unsigned char sk[66], out[133]; size_t ol=133; secp521r1_pubkey pk;
          for(j=0;j<66;j++) sk[j]=rb(); sk[0]&=1;
          g_calls=g_ins=g_ins_swap=0; if(!secp521r1_ec_pubkey_create(ctx,&pk,sk)) continue;
          { unsigned long ci=g_ins, cc=g_calls; w[cnt]=g_ins_swap; v[cnt++]=ci; MM(ci,lo,hi); MM(cc,clo,chi);
          if (i<3) printf("pubkey_create ctx=%s sk=%02x%02x%02x.. calls=%lu helper_insns=%lu\n", pass?"randomized":"default", sk[0],sk[1],sk[2], cc, ci);
          if (i==0){ first=ci; g_ins=0; secp521r1_ec_pubkey_create(ctx,&pk,sk); printf("  same key again (same blind state): helper_insns=%lu (%s)\n", g_ins, g_ins==first?"repeatable":"differs"); } }
          secp521r1_ec_pubkey_serialize(ctx,out,&ol,&pk,SECP521R1_EC_UNCOMPRESSED); for(j=0;j<(int)ol;j++){ h^=out[j]; h*=1099511628211ULL; }
        }
        printf("SUMMARY pubkey_create ctx=%s: keys=%d __muldi3 calls %lu..%lu helper insns %lu..%lu spread %lu distinct %d\n", pass?"randomized":"default", cnt, clo,chi, lo,hi, hi-lo, distinct(v,cnt));
    { unsigned long a1=~0UL,b1=0; int q; for(q=0;q<cnt;q++){ MM(w[q],a1,b1);} printf("        operands swapped: helper insns %lu..%lu spread %lu distinct %d\n", a1,b1,b1-a1,distinct(w,cnt)); }
        secp521r1_context_destroy(ctx); } }
    /* 6) p521_ecmult_gen alone (only field mul/sqr products on this path), randomized context, fixed blind, secret scalar varies */
    { secp521r1_context *ctx = secp521r1_context_create(SECP521R1_CONTEXT_NONE); unsigned char seed[32]; p521_gej pj; p521_scalar s; int of;
      for(j=0;j<32;j++) seed[j]=(unsigned char)(j*7+1); if(!secp521r1_context_randomize(ctx,seed)) return 1;
      lo=clo=~0UL; hi=chi=0; cnt=0;
      for (i=0;i<n;i++){ unsigned char sk[66]; for(j=0;j<66;j++) sk[j]=rb(); sk[0]&=1; p521_scalar_set_b66(&s,sk,&of);
        g_calls=g_ins=g_ins_swap=0; p521_ecmult_gen(&ctx->ecmult_gen_ctx,&pj,&s); { volatile uint32_t q = pj.x.n[0]; (void)q; }
        { unsigned long ci=g_ins, cc=g_calls; w[cnt]=g_ins_swap; v[cnt++]=ci; MM(ci,lo,hi); MM(cc,clo,chi); } }
      printf("SUMMARY ecmult_gen ctx=randomized fixed blind: scalars=%d __muldi3 calls %lu..%lu helper insns %lu..%lu spread %lu distinct %d\n", cnt, clo,chi,lo,hi,hi-lo,distinct(v,cnt));
      { unsigned long a1=~0UL,b1=0; int q; for(q=0;q<cnt;q++){ MM(w[q],a1,b1);} printf("        operands swapped: helper insns %lu..%lu spread %lu distinct %d\n", a1,b1,b1-a1,distinct(w,cnt)); }
      /* one secret scalar, one bit flipped */
      { unsigned char sk[66]; unsigned long c0,c1; for(j=0;j<66;j++) sk[j]=(unsigned char)(j*13+7); sk[0]&=1;
        p521_scalar_set_b66(&s,sk,&of); g_ins_swap=0; p521_ecmult_gen(&ctx->ecmult_gen_ctx,&pj,&s); c0=g_ins_swap;
        sk[40]^=0x10; p521_scalar_set_b66(&s,sk,&of); g_ins_swap=0; p521_ecmult_gen(&ctx->ecmult_gen_ctx,&pj,&s); c1=g_ins_swap;
        printf("ecmult_gen one scalar bit flipped (swapped operand order): %lu -> %lu (%+ld)\n", c0, c1, (long)c1-(long)c0); }
      secp521r1_context_destroy(ctx); }
    printf("PUBKEY_HASH %016llx\n", h);
    return 0;
}
