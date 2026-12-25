/* Harness: include the pinned libsecp521r1 TU. h_table: ecmult_const's affine odd-multiples table for point P
   (same calls as ecmult_const_impl.h L80-84). h_ec: p521_ecmult_const(P, q), raw Jacobian out (no fe_inv). */
#include "../src/p/p521/src/secp521r1.c"
unsigned char h_in[132];
unsigned char h_q[66];
uint64_t h_pre[16][2][9];
uint64_t h_out[27];
int h_ok;
void h_table(void) {
    p521_ge a, pre[P521_CONST_TABLE_SIZE]; p521_fe zr[P521_CONST_TABLE_SIZE], globalz, zinv; p521_gej aj; int i, j;
    h_ok = p521_ge_from_bytes(&a, h_in);
    p521_gej_set_ge(&aj, &a);
    p521_ecmult_odd_multiples_table(P521_CONST_TABLE_SIZE, pre, zr, &globalz, &aj);
    p521_ge_table_set_globalz(P521_CONST_TABLE_SIZE, pre, zr);
    p521_fe_inv(&zinv, &globalz);
    p521_ecmult_table_apply_zinv(P521_CONST_TABLE_SIZE, pre, &zinv);
    for (i = 0; i < 16; i++) for (j = 0; j < 9; j++) { h_pre[i][0][j] = pre[i].x.n[j]; h_pre[i][1][j] = pre[i].y.n[j]; }
}
void h_ec(void) {
    p521_ge a; p521_gej r; p521_scalar q; int of, j;
    h_ok = p521_ge_from_bytes(&a, h_in);
    p521_scalar_set_b66(&q, h_q, &of);
    p521_ecmult_const(&r, &a, &q);
    for (j = 0; j < 9; j++) { h_out[j] = r.x.n[j]; h_out[9+j] = r.y.n[j]; h_out[18+j] = r.z.n[j]; }
}
#ifdef NATIVE
#include <stdio.h>
#include <string.h>
/* grind: P = t*G, t = 1..N; print t, P bytes and every table limb below 2^48 */
int main(int argc, char **argv) {
    if (argc > 2) { int i,c,j,k; for (k = 0; k < 132; k++) { unsigned v; sscanf(argv[2] + 2*k, "%2x", &v); h_in[k] = (unsigned char)v; } h_table(); printf("ok=%d\n", h_ok);
        for (i = 0; i < 16; i++) { printf("entry %2d", i); for (c = 0; c < 2; c++) for (j = 0; j < 9; j++) printf(" %c%d:%d", c ? 'y' : 'x', j, h_pre[i][c][j] ? 64 - __builtin_clzll(h_pre[i][c][j]) : 0); printf("\n"); } return 0; }
    int N = argc > 1 ? atoi(argv[1]) : 64, t, i, c, j; p521_gej pj; p521_ge g, p; p521_scalar s;
    for (t = 1; t <= N; t++) {
        p521_scalar_set_int(&s, (unsigned)t);
        p521_ecmult_const(&pj, &p521_ge_const_g, &s);
        p521_ge_set_gej(&p, &pj);
        p521_ge_to_bytes(h_in, &p);
        h_table();
        for (i = 0; i < 16; i++) for (c = 0; c < 2; c++) for (j = 0; j < 9; j++)
            if (h_pre[i][c][j] >> 48 == 0) printf("t=%d entry=%d %s limb=%d bitlen=%d\n", t, i, c ? "y" : "x", j, 64 - (h_pre[i][c][j] ? __builtin_clzll(h_pre[i][c][j]) : 64));
    }
    (void)g; return 0;
}
#else
int main(void) { h_table(); h_ec(); return h_ok; }
#endif
