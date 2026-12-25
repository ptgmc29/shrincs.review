/* L9 UltraSPARC III multiplier model harness: counts 16-bit early-exit multiplier steps per MULX rs1 (JPS1 US-III supplement C.3.3). Derived from the UltraSPARC-I/II harness of L9-ultrasparc-mulx-9x58; the 2-bit wording below is that older model, replaced by steps()/ssteps() here. Built for sparc64 with the pin's Makefile defines and run under qemu-sparc64.
 * The compiled library sends every 64x64->128 product (secp256k1_uint128 native, 9x58 field, modinv64, scalar_mul) to libgcc
 * __multi3. This file supplies a __multi3 with the same result that also records, for each of the six MULX instructions of
 * libgcc 13 __multi3 (objdump in output.txt), the rs1 operand value, and adds ceil(bitlen(rs1)/2) = the number of 2-bit
 * multiplier steps before UltraSPARC's early exit (unsigned model; ssteps = signed Booth model) (UltraSPARC-I/II User's Manual 802-7220-02, 14.2.3). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "secp521r1.c"
static unsigned long long g_steps, g_calls, g_ssteps;
/* UltraSPARC III: 'Multiplications are done 16 bits at a time with early exit' (JPS1 US-III supplement C.3.3): unsigned model = ceil(bitlen(rs1)/16), at least 1 */
static unsigned steps(unsigned long long x){ unsigned n=0; while(x){ n++; x >>= 1; } return n? (n+15)/16 : 1; }
/* signed (Booth) model: radix-4 Booth digits are 0 once the remaining multiplier bits are all 0 or all 1, so count
 * significant bits of the 64-bit two's-complement value plus its sign bit */
static unsigned ssteps(unsigned long long x){ unsigned n=0; if(x>>63) x=~x; while(x){ n++; x >>= 1; } return (n+16)/16; }
typedef unsigned long long u64;
__int128 __multi3(__int128 U, __int128 V) {
    unsigned __int128 u=(unsigned __int128)U, v=(unsigned __int128)V;
    u64 ul=(u64)u, uh=(u64)(u>>64), vl=(u64)v, vh=(u64)(v>>64);
    u64 a0=ul&0xffffffffULL, a1=ul>>32, b0=vl&0xffffffffULL, b1=vl>>32;
    u64 p00=b0*a0, p10=a1*b0, p01=a0*b1, p11=a1*b1;  /* 32x32 products, exact in 64 bits */
    u64 mid=(p00>>32)+(p10&0xffffffffULL)+(p01&0xffffffffULL);
    u64 lo=(p00&0xffffffffULL)|(mid<<32);
    u64 hi=p11+(p10>>32)+(p01>>32)+(mid>>32) + ul*vh + uh*vl;
    /* rs1 of the six libgcc MULX: lo32(v_lo), hi32(u_lo), lo32(u_lo), hi32(u_lo), u_lo, u_hi */
    g_steps += steps(b0)+steps(a1)+steps(a0)+steps(a1)+steps(ul)+steps(uh); g_calls++;
    g_ssteps += ssteps(b0)+ssteps(a1)+ssteps(a0)+ssteps(a1)+ssteps(ul)+ssteps(uh);
    return (__int128)(((unsigned __int128)hi<<64)|lo);
}
static void rnd(unsigned char *b, int n){ int i; for(i=0;i<n;i++) b[i]=rand()&0xff; b[0]&=1; }
static void hex(const unsigned char *b,int n){ int i; for(i=0;i<n;i++) printf("%02x",b[i]); }
int main(int argc,char**argv){
    int N=argc>1?atoi(argv[1]):200, mode=argc>2?atoi(argv[2]):0, i; srand(argc>3?atoi(argv[3]):11);
    static const unsigned char B66[66]={0x01,0x23,0x45,0x67,0x89,0xab,0xcd,0xef,0x10,0x32,0x54,0x76,0x98,0xba,0xdc,0xfe,0x0f,0x1e,0x2d,0x3c,0x4b,0x5a,0x69,0x78,0x87,0x96,0xa5,0xb4,0xc3,0xd2,0xe1,0xf0,0x11,0x22,0x33,0x44,0x55,0x66,0x77,0x88,0x99,0xaa,0xbb,0xcc,0xdd,0xee,0xff,0x00,0x13,0x57,0x9b,0xdf,0x24,0x68,0xac,0xe0,0x02,0x46,0x8a,0xce,0x13,0x57,0x9b,0xdf,0x24,0x68};
    for(i=0;i<N;i++){
        unsigned char in[66], out[66]; p521_scalar a,b,r; int of=0;
        rnd(in,66);
        if(i==0 && mode!=2){ memset(in,0,66); in[65]=1; }
        if(i==1 && mode!=2){ memset(in,0xff,66); in[0]=1; }
        p521_scalar_set_b66(&a,in,&of); p521_scalar_get_b66(in,&a);
        g_steps=0; g_calls=0; g_ssteps=0;
        if(mode==0){ p521_scalar_set_b66(&b,B66,&of); p521_scalar_mul(&r,&a,&b); p521_scalar_get_b66(out,&r); }
        else if(mode==1){ p521_scalar_inverse(&r,&a); p521_scalar_get_b66(out,&r); }
        else if(mode==3){ static secp521r1_context *ctx; secp521r1_pubkey pk; if(!ctx){ unsigned char d[66]; memset(d,0,66); d[65]=7; ctx=secp521r1_context_create(SECP521R1_CONTEXT_NONE); (void)secp521r1_ec_pubkey_create(ctx,&pk,d);}
            g_steps=0; g_calls=0; g_ssteps=0; /* public API keygen k*G (blinded comb), secret key = in */
            if(!secp521r1_ec_pubkey_create(ctx,&pk,in)) { printf("invalid\n"); continue; } memcpy(out,pk.data,66); }
        else { p521_fe x,y; p521_fe_set_bytes_mod(&x,in); p521_fe_mul(&y,&x,&x); p521_fe_mul(&y,&y,&x); p521_fe_normalize(&y); p521_fe_get_bytes(out,&y); }
        printf("%d ",mode); hex(in,66); printf(" "); hex(out,66); printf(" %llu %llu %llu\n",g_calls,g_steps,g_ssteps);
    }
    return 0;
}
