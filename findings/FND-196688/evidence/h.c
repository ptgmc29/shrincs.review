/* Harness: include the pinned library TU; expose one entry that inverts a secret scalar
   (constant-time p521_scalar_inverse -> p521_modinv64) given 66 big-endian bytes. Run in Unicorn RV64. */
#include "../src/p521/src/secp521r1.c"
unsigned char h_in[66];
unsigned char h_out[66];
int h_overflow;
void h_scalar_inv(void) {
    p521_scalar a, r;
    p521_scalar_set_b66(&a, h_in, &h_overflow);
    p521_scalar_inverse(&r, &a);
    p521_scalar_get_b66(h_out, &r);
}
void h_fe_inv(void) {
    p521_fe a, r;
    p521_fe_set_bytes_mod(&a, h_in);
    p521_fe_inv(&r, &a);
    p521_fe_normalize(&r);
    p521_fe_get_bytes(h_out, &r);
}
int main(void){ h_scalar_inv(); h_fe_inv(); return h_out[0]; }
