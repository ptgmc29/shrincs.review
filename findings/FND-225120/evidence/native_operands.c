#include "fastp.h"
#include <stdio.h>
#include <string.h>
#include <stdint.h>
uint64_t __real_fastp_add(uint64_t *w, const uint64_t *x, const uint64_t *y);
int on; 
uint64_t __wrap_fastp_add(uint64_t *w, const uint64_t *x, const uint64_t *y){
  if(on){ unsigned __int128 s=(unsigned __int128)x[0]+y[0]; printf("  WADD x0=%016llx y0=%016llx carry0=%d\n",(unsigned long long)x[0],(unsigned long long)y[0],(int)(s>>64)); }
  return __real_fastp_add(w,x,y);
}
int main(void){
  static fastp_work w; static fastp_curve c;
  if (fastp_init(&c,&w,521,0)) return 1;
  uint8_t d[66], pt[132];
  for(int t=0;t<3;t++){ memset(d,0,66); if(t==0)d[65]=2; else if(t==1)d[65-8]=1; else {for(int i=0;i<66;i++)d[i]=i*37+11; d[0]&=1;}
    printf("case %d\n",t); on=1; int r=fastp_public_key(&c,&w,pt,d); on=0; printf("  ret %d\n",r);}
  uint8_t k[66],sig[132],dig[64]="x"; memset(k,0,66); k[65-8]=1; 
  printf("sign\n"); on=1; int r=fastp_sign(&c,&w,sig,d,k,dig,64); on=0; printf(" ret %d\n",r);
  return 0; }
