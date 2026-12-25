#include <stdio.h>
#include <string.h>
#include "assumptions.h"
#include "util.h"
#include "field_impl.h"
#include "scalar_impl.h"
static unsigned long long seed=11;
static void rnd(unsigned char*b){int i;for(i=0;i<66;i++){seed=seed*6364136223846793005ULL+1442695040888963407ULL;b[i]=(unsigned char)(seed>>56);} b[0]&=1;}
int main(void){ unsigned char b[66],e[66]; int t,of=0; p521_scalar s,r,E; unsigned long mn=~0UL,mx=0,v[100];int nd=0,i,j;
 rnd(e); p521_scalar_set_b66(&E,e,&of);
 for(t=0;t<100;t++){ rnd(b); p521_scalar_set_b66(&s,b,&of); l6_calls=0;l6_carry=0; p521_scalar_mul(&r,&s,&E);
   if(t<5)printf("scalar_mul secret#%d calls=%lu fixups=%lu\n",t,l6_calls,l6_carry);
   v[t]=l6_carry; if(l6_carry<mn)mn=l6_carry; if(l6_carry>mx)mx=l6_carry; }
 for(i=0;i<100;i++){for(j=0;j<i;j++)if(v[j]==v[i])break; if(j==i)nd++;}
 printf("scalar_mul (secret d * fixed e), 100 secrets: fixups min=%lu max=%lu distinct=%d\n",mn,mx,nd);
 mn=~0UL;mx=0;nd=0;
 for(t=0;t<100;t++){ rnd(b); p521_scalar_set_b66(&s,b,&of); l6_calls=0;l6_carry=0; p521_scalar_inverse(&r,&s); v[t]=l6_carry; if(l6_carry<mn)mn=l6_carry; if(l6_carry>mx)mx=l6_carry;}
 for(i=0;i<100;i++){for(j=0;j<i;j++)if(v[j]==v[i])break; if(j==i)nd++;}
 printf("scalar_inverse, 100 secrets: calls=%lu fixups min=%lu max=%lu distinct=%d\n",l6_calls,mn,mx,nd);
 rnd(b); p521_scalar_set_b66(&s,b,&of); l6_carry=0; p521_scalar_inverse(&r,&s); printf("inverse k: fixups=%lu\n",l6_carry);
 b[40]^=1; p521_scalar_set_b66(&s,b,&of); l6_carry=0; p521_scalar_inverse(&r,&s); printf("inverse k xor bit(byte40): fixups=%lu\n",l6_carry);
 b[40]^=1; p521_scalar_set_b66(&s,b,&of); l6_carry=0; p521_scalar_inverse(&r,&s); printf("inverse k again (deterministic): fixups=%lu\n",l6_carry);
 return 0;}
