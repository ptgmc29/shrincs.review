#include <stdint.h>
#include <stdio.h>
void fe_mul_ext(uint32_t *r, const uint32_t *a, const uint32_t *b);
void fe_sqr_ext(uint32_t *r, const uint32_t *a);
#include "inputs.h"
int main(){for(int k=0;k<12;k++){uint32_t r[21],s=0;fe_mul_ext(r,IN_A[k],IN_B[k]);for(int i=0;i<21;i++)s^=r[i];uint32_t t=s;t^=t>>16;t^=t>>8;
 uint32_t q[21],u=0;fe_sqr_ext(q,IN_A[k]);for(int i=0;i<21;i++)u^=q[i];uint32_t v=u;v^=v>>16;v^=v>>8;printf("%d mul=%08x code=%u sqr code=%u\n",k,s,t&0x7f,v&0x7f);}return 0;}
