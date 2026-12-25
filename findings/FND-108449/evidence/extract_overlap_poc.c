/* Executed check of secp521r1_adaptor_extract with overlapping output, rbitcoin-org/libsecp521r1 5576d1da62415864b2046e0e208ad63f89d95258.
 * Build: make -C p521 (default flags) then: cc -O2 -Ip521/include extract_overlap_poc.c p521/build/libsecp521r1.a -o poc && ./poc */
#include <stdio.h>
#include <string.h>
#include "secp521r1.h"
#include "secp521r1_extrakeys.h"
#include "secp521r1_schnorrsig.h"
static int cbn; static void cb(const char *m, void *d){(void)d;(void)m;cbn++;}
int main(void){ secp521r1_context *ctx=secp521r1_context_create(SECP521R1_CONTEXT_NONE); unsigned char sk[66],t[66],msg[32],pre[132],sig[132],out[66],s2[132],p2[132]; secp521r1_keypair kp; secp521r1_pubkey T; int i,r;
 secp521r1_context_set_illegal_callback(ctx,cb,NULL);
 for(i=0;i<66;i++){sk[i]=(unsigned char)(0x11+3*i);t[i]=(unsigned char)(0x35+11*i);} sk[0]=0;t[0]=0; for(i=0;i<32;i++)msg[i]=(unsigned char)i;
 r=secp521r1_keypair_create(ctx,&kp,sk); r&=secp521r1_ec_pubkey_create(ctx,&T,t); r&=secp521r1_adaptor_presign(ctx,pre,msg,32,&kp,&T,NULL); r&=secp521r1_adaptor_adapt(ctx,sig,pre,t); printf("setup=%d\n",r);
 r=secp521r1_adaptor_extract(ctx,out,sig,pre,NULL); printf("disjoint, point NULL: ret=%d correct=%d\n",r,memcmp(out,t,66)==0);
 memcpy(s2,sig,132); r=secp521r1_adaptor_extract(ctx,s2+66,s2,pre,NULL); printf("out==sig+66, point NULL: ret=%d equals_t=%d\n",r,memcmp(s2+66,t,66)==0);
 memcpy(s2,sig,132); r=secp521r1_adaptor_extract(ctx,s2+66,s2,pre,&T); printf("out==sig+66, point given: ret=%d\n",r);
 memcpy(p2,pre,132); r=secp521r1_adaptor_extract(ctx,p2+66,sig,p2,NULL); printf("out==presig+66, point NULL: ret=%d equals_t=%d\n",r,memcmp(p2+66,t,66)==0);
 memcpy(s2,sig,132); memset(s2+66,0xff,66); r=secp521r1_adaptor_extract(ctx,out,s2,pre,NULL); printf("disjoint, s=0xff..: ret=%d\n",r);
 memcpy(s2,sig,132); memset(s2+66,0xff,66); r=secp521r1_adaptor_extract(ctx,s2+66,s2,pre,NULL); printf("out==sig+66, s=0xff.., point NULL: ret=%d\n",r);
 { unsigned char j1[132],j2[132]; memset(j1,7,132); memcpy(j2,j1,66); memset(j2+66,9,66); j1[66]=0;j2[66]=0; r=secp521r1_adaptor_extract(ctx,out,j1,j2,NULL); printf("disjoint, arbitrary non-signature bytes with equal R halves, point NULL: ret=%d\n",r); }
 printf("illegal callbacks=%d\n",cbn); return 0; }
