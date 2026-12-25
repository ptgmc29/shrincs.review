#include <stdio.h>
#include <string.h>
#include <stdint.h>
#include <stdlib.h>
#include "field_impl.h"

static void hex66(const char *label, const unsigned char *b) {
    int i;
    printf("%s=", label);
    for (i = 0; i < 66; i++) printf("%02x", b[i]);
    printf("\n");
}
static int is_zero66(const unsigned char *b) { int i; for(i=0;i<66;i++) if(b[i]) return 0; return 1; }

int main(void) {
    p521_fe x, y;
    unsigned char in[66], exp[66], out[66];
    int ok1, ok2;

    /* Disjoint set_bytes_limit / get_bytes baseline for value 1 and value 2^408. */
    memset(in, 0, 66); in[65] = 1;
    memset(&x, 0, sizeof x);
    ok1 = p521_fe_set_bytes_limit(&x, in);
    memset(&y, 0, sizeof y);
    ok2 = p521_fe_set_bytes_limit(&y, in);
    memset(exp, 0, 66); p521_fe_get_bytes(exp, &y);
    printf("BASELINE ok=%d\n", ok1);
    hex66("baseline_out", exp);

    /* Exact aliasing of output bytes with destination p521_fe for set_bytes_limit. */
    memset(&y, 0, sizeof y);
    {
        unsigned char *buf = (unsigned char*)&y;
        memset(buf, 0, sizeof y);
        memcpy(buf, in, 66);
        ok2 = p521_fe_set_bytes_limit(&y, buf);
        memset(out, 0, 66);
        /* read limbs via a copy to avoid overlap? get_bytes to separate out */
        p521_fe copy = y;
        p521_fe_get_bytes(out, &copy);
        printf("SET_LIMIT_ALIAS ok=%d eq=%d zero=%d\n", ok2, ok2==ok1 && memcmp(out, exp, 66)==0, is_zero66(out));
        if (ok2==ok1 && memcmp(out, exp, 66)==0) hex66("set_limit_alias_out", out);
        else { printf("set_limit_alias_first_diff="); int i; for(i=0;i<66;i++) if(out[i]!=exp[i]) {printf("%d (%02x vs %02x)\n",i,out[i],exp[i]); break;} }
    }

    /* Exact aliasing for set_bytes_mod on input value 1. */
    {
        p521_fe a0, a1;
        memset(&a0, 0, sizeof a0); memset(&a1, 0, sizeof a1);
        p521_fe_set_bytes_mod(&a0, in); p521_fe_normalize_var(&a0);
        unsigned char buf[66]; memset(buf, 0, sizeof buf); memcpy(buf, in, 66);
        /* align via union */
        union { p521_fe fe; unsigned char b[128]; } u;
        memset(&u, 0, sizeof u); memcpy(u.b, in, 66);
        p521_fe_set_bytes_mod(&u.fe, u.b);
        p521_fe copy = u.fe;
        p521_fe_normalize_var(&copy);
        p521_fe_get_bytes(out, &copy);
        memset(exp, 0, 66); p521_fe_get_bytes(exp, &a0);
        printf("SET_MOD_ALIAS eq=%d zero=%d\n", memcmp(out, exp, 66)==0, is_zero66(out));
        if (memcmp(out, exp, 66)!=0) { int i; for(i=0;i<66;i++) if(out[i]!=exp[i]) {printf("set_mod_alias_first_diff=%d (%02x vs %02x)\n",i,out[i],exp[i]); break;} }
    }

    /* Exact aliasing for get_bytes on a value with nonzero limb 16 (21x25) or limb 7 (9x58): 2^408. */
    {
        unsigned char v[66]; memset(v, 0, 66);
        /* 2^408: 408 = 51*8 exactly, byte index 65-51 = 14 */
        v[14] = 1;
        memset(&x, 0, sizeof x);
        int ok = p521_fe_set_bytes_limit(&x, v);
        memset(exp,0,66); p521_fe_get_bytes(exp, &x);
        printf("GET_BYTES_BASELINE ok=%d\n", ok);
        union { p521_fe fe; unsigned char b[128]; } u;
        memset(&u, 0, sizeof u); u.fe = x;
        p521_fe_get_bytes(u.b, &u.fe);
        printf("GET_BYTES_ALIAS eq=%d zero=%d\n", memcmp(u.b, exp, 66)==0, is_zero66(u.b));
        if (memcmp(u.b, exp, 66)!=0) { int i; for(i=0;i<66;i++) if(u.b[i]!=exp[i]) {printf("get_bytes_alias_first_diff=%d (%02x vs %02x)\n",i,u.b[i],exp[i]); break;} }
    }
    return 0;
}
