#include <stdio.h>
#define NO_OVERRIDE
#include "arc_helper_model.c"
int main(void){ unsigned long long a,b; unsigned t,u,m1,m2; long n=0,bad=0; char l[256];
 while (fgets(l,sizeof l,stdin)) { if (sscanf(l,"%llx %llx %u %u %u %u",&a,&b,&t,&u,&m1,&m2)!=6) continue; n++;
  if (cnt_muldi3(a,b)!=t || cnt_umulsidi3((u32)a)!=u || cnt_mulsi3((u32)a)!=m1 || cnt_mulsi3((u32)b)!=m2) bad++; }
 printf("model vs interpreter: %ld pairs, %ld mismatches\n", n, bad); return 0; }
