#include <stdio.h>
#define NO_OVERRIDE
#include "lm32_helper_model.c"
int main(void){ unsigned long long u,v; unsigned t; long n=0,bad=0; char l[256]; int first=1;
 while (fgets(l,sizeof l,stdin)) { if (sscanf(l,"%llx %llx %u",&u,&v,&t)!=3) continue; n++;
  if (cnt_muldi3(u,v)!=t) { bad++; if (first) { printf("first mismatch u=%llx v=%llx interp=%u model=%u\n",u,v,t,cnt_muldi3(u,v)); first=0; } } }
 printf("model vs interpreter: %ld pairs, %ld mismatches\n", n, bad); return 0; }
