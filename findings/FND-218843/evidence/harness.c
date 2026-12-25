#include "secp521r1.c"
void h_inv(unsigned char *out, const unsigned char *in){ p521_scalar x,r; int of; p521_scalar_set_b66(&x,in,&of); p521_scalar_inverse(&r,&x); p521_scalar_get_b66(out,&r);}
void h_smul(unsigned char *out, const unsigned char *a, const unsigned char *b){ p521_scalar x,y,r; int of; p521_scalar_set_b66(&x,a,&of); p521_scalar_set_b66(&y,b,&of); p521_scalar_mul(&r,&x,&y); p521_scalar_get_b66(out,&r);}
void h_fmul(unsigned char *out, const unsigned char *a, const unsigned char *b){ p521_fe x,y,r; p521_fe_impl_set_bytes_mod(&x,a); p521_fe_impl_set_bytes_mod(&y,b); p521_fe_mul(&r,&x,&y); p521_fe_normalize(&r); p521_fe_impl_get_bytes(out,&r);}
void h_finv(unsigned char *out, const unsigned char *a){ p521_fe x,r; p521_fe_impl_set_bytes_mod(&x,a); p521_fe_inv(&r,&x); p521_fe_normalize(&r); p521_fe_impl_get_bytes(out,&r);}
int main(void){return 0;}
