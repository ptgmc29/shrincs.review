#include <stdio.h>
#include <string.h>
#include "assumptions.h"
#include "util.h"
#include "field_impl.h"
#include "scalar_impl.h"
static unsigned long long seed=11;
static void rnd(unsigned char*b){int i;for(i=0;i<66;i++){seed=seed*6364136223846793005ULL+1442695040888963407ULL;b[i]=(unsigned char)(seed>>56);} b[0]&=1;}
static void stats(const char*name, unsigned long*v,int n){unsigned long mn=~0UL,mx=0;int i,j,nd=0;for(i=0;i<n;i++){if(v[i]<mn)mn=v[i];if(v[i]>mx)mx=v[i];for(j=0;j<i;j++)if(v[j]==v[i])break;if(j==i)nd++;}printf("%s: %d secrets, carry fix-ups min=%lu max=%lu distinct=%d (calls per op %lu)\n",name,n,mn,mx,nd,l10_calls);}
int main(void){ unsigned char b[66],e[66]; int t,of=0; p521_scalar s,r,E; unsigned long v[200];
 rnd(e); p521_scalar_set_b66(&E,e,&of);
 for(t=0;t<200;t++){ rnd(b); p521_scalar_set_b66(&s,b,&of); l10_calls=0;l10_carry=0; p521_scalar_inverse(&r,&s); v[t]=l10_carry; }
 stats("p521_scalar_inverse (CT SafeGCD, modinv32)",v,200);
 for(t=0;t<200;t++){ rnd(b); p521_scalar_set_b66(&s,b,&of); l10_calls=0;l10_carry=0; p521_scalar_mul(&r,&s,&E); v[t]=l10_carry; }
 stats("p521_scalar_mul (secret * fixed)",v,200);
 for(t=0;t<200;t++){ p521_fe f,g; rnd(b); p521_fe_set_bytes_mod(&f,b); l10_calls=0;l10_carry=0; p521_fe_inv(&g,&f); v[t]=l10_carry; }
 stats("p521_fe_inv (CT, modinv32)",v,200);
 rnd(b); p521_scalar_set_b66(&s,b,&of); l10_carry=0; p521_scalar_inverse(&r,&s); printf("inverse k: fix-ups=%lu\n",l10_carry);
 b[40]^=1; p521_scalar_set_b66(&s,b,&of); l10_carry=0; p521_scalar_inverse(&r,&s); printf("inverse k with one bit flipped (byte 40): fix-ups=%lu\n",l10_carry);
 b[40]^=1; p521_scalar_set_b66(&s,b,&of); l10_carry=0; p521_scalar_inverse(&r,&s); printf("inverse k again: fix-ups=%lu (deterministic)\n",l10_carry);
 return 0;}
