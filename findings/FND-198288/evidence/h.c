#include "secp521r1.c"
#include "inputs.h"
volatile unsigned sink;
#ifdef HOST
#include <stdio.h>
int main(void){int s;for(s=0;s<NIN;s++){p521_scalar a,r;unsigned char o[66];int ov,i;unsigned h=0;p521_scalar_set_b66(&a,IN[s],&ov);p521_scalar_inverse(&r,&a);p521_scalar_get_b66(o,&r);for(i=0;i<66;i++)h=h*31+o[i];printf("%d code=%u\n",s,(h^(h>>16)^(h>>8))&0x7f);}return 0;}
#else
void sys_exit(int c);
void cmain(void){p521_scalar a,r;unsigned char o[66];int ov,i;unsigned h=0;p521_scalar_set_b66(&a,IN[SET],&ov);p521_scalar_inverse(&r,&a);p521_scalar_get_b66(o,&r);for(i=0;i<66;i++)h=h*31+o[i];sys_exit((h^(h>>16)^(h>>8))&0x7f);}
#endif
