#include "secp521r1.c"
static void outj(unsigned char *out, p521_gej *j){ p521_fe_normalize(&j->x); p521_fe_normalize(&j->y); p521_fe_normalize(&j->z);
  p521_fe_impl_get_bytes(out,&j->x); p521_fe_impl_get_bytes(out+66,&j->y); p521_fe_impl_get_bytes(out+132,&j->z);}
void h_gen(unsigned char *out, const unsigned char *in){ p521_ecmult_gen_context c; p521_scalar k; p521_gej r; int of;
  p521_ecmult_gen_context_build(&c); p521_scalar_set_b66(&k,in,&of); p521_ecmult_gen(&c,&r,&k); outj(out,&r);}
void h_ecdh(unsigned char *out, const unsigned char *in){ p521_scalar k; p521_gej r; int of;
  p521_scalar_set_b66(&k,in,&of); p521_ecmult_const(&r,&p521_ge_const_g,&k); outj(out,&r);}
void h_fmul(unsigned char *out, const unsigned char *a, const unsigned char *b){ p521_fe x,y,r; p521_fe_impl_set_bytes_mod(&x,a); p521_fe_impl_set_bytes_mod(&y,b); p521_fe_mul(&r,&x,&y); p521_fe_normalize(&r); p521_fe_impl_get_bytes(out,&r);}
void h_fsqr(unsigned char *out, const unsigned char *a){ p521_fe x,r; p521_fe_impl_set_bytes_mod(&x,a); p521_fe_sqr(&r,&x); p521_fe_normalize(&r); p521_fe_impl_get_bytes(out,&r);}
int main(void){return 0;}
