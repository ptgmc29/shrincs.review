#!/usr/bin/env python3
"""Verify LeafScript B = 50 + w_len sigops-budget impossibility for OP_CHECK448SIG*.

Usage:
    python3 verify.py [path-to-libgoldilocks] [path-to-secp256k1]

Part 1 (always runs, pure Python): computes exact P2ST serialized witness lengths
w_len and budgets B = 50 + w_len for 1-of-1, k-of-k distinct-key threshold,
k-check key-reusing, and compact unknown-key OP_CHECK448SIG* spends, plus the
4,000,000 WU worst-case block check bound.

Part 2 (runs when paths to otrv4/libgoldilocks and libsecp256k1 are provided):
compiles both C libraries with -O3 (portable FIPS 180-4 SHA-256, zero OS-specific
headers), verifies BIP-Schnorr448SF test vectors 1 and 2, and measures 5 trials
of 5,000 verifications each for Verify340 vs Verify448 (variable-time Straus
double-scalarmul, L164 encode remark, and separate-scalarmul).
"""

import os
import statistics
import subprocess
import sys
import tempfile


def compact_size(n: int) -> int:
    if n < 0xFD:
        return 1
    if n <= 0xFFFF:
        return 3
    if n <= 0xFFFFFFFF:
        return 5
    return 9


def run_algebraic_analysis() -> None:
    print("=== PART 1: EXACT P2ST WITNESS BUDGET ANALYSIS (B = 50 + w_len) ===")

    # 1. Single-key 1-of-1: <56B pk> OP_CHECK448SIG (58B script), 112B sig, empty merkle path
    scr_1 = 1 + 56 + 1
    wlen_1 = compact_size(3) + (compact_size(112) + 112) + compact_size(0) + (compact_size(scr_1) + scr_1)
    B_1 = 50 + wlen_1
    print(f"1-of-1 single-key:          script={scr_1:4d}B, w_len={wlen_1:4d}B, B={B_1:4d}, max_cost/check={B_1:.2f} (parity ratio ceiling={B_1/50:.2f}x)")

    # 2. k-of-k distinct-key threshold: <pk1> OP_CHECK448SIG <pk2> OP_CHECK448SIGADD ... <k> OP_NUMEQUAL
    for k in (2, 3, 5, 10, 15):
        scr = k * (1 + 56 + 1) + 2  # OP_k (1B for k<=16) + OP_NUMEQUAL (1B)
        wlen = compact_size(k + 2) + k * (1 + 112) + 1 + (compact_size(scr) + scr)
        B = 50 + wlen
        print(f"{k:2d}-of-{k:<2d} distinct-key:      script={scr:4d}B, w_len={wlen:4d}B, B={B:4d}, max_cost/check={B/k:.2f} (parity ratio ceiling={B/(50*k):.2f}x)")

    # 3. k-check key-reusing witness: <56B pk> (57B) + (k-1)*(OP_DUP OP_ROT OP_SWAP OP_CHECK448SIGVERIFY) + OP_CHECK448SIG
    for k in (2, 3, 5, 10):
        scr = 57 + (k - 1) * 4 + 1
        wlen = compact_size(k + 2) + k * (1 + 112) + 1 + (compact_size(scr) + scr)
        B = 50 + wlen
        print(f"{k:2d}-check key-reusing:       script={scr:4d}B, w_len={wlen:4d}B, B={B:4d}, max_cost/check={B/k:.2f} (parity ratio ceiling={B/(50*k):.2f}x)")

    # 4. Compact unknown-key OP_CHECK448SIG spend (1B unknown pk, 1B non-empty sig, empty merkle path)
    scr_u = 1 + 1 + 1
    wlen_u = compact_size(3) + (1 + 1) + 1 + (1 + scr_u)
    B_u = 50 + wlen_u
    print(f"1-check unknown-key (1B/1B): script={scr_u:4d}B, w_len={wlen_u:4d}B, B={B_u:4d} (< 100 -> FAILS even at cost=100; needs w_len>=50)")

    # 5. Worst-case 4,000,000 WU block bound under cost = 100
    # 9-input single tx (10B overhead + 9*41B inputs + 1*9B output = 388B base -> 1552 base WU + 2 segwit marker/flag WU = 1554 WU)
    # 8 inputs with w_len=444,250 (B=444,300 -> 4,443 checks) + 1 input with w_len=444,350 (B=444,400 -> 4,444 checks)
    # Each input fits within 1000 stack elems * 520B = 520,000B + 10,000B script + 2,048B path.
    base_bytes = 4 + 1 + 9 * 41 + 1 + 9 + 4  # 388 bytes
    total_wlen = 8 * 444250 + 444350  # 3,998,350 bytes
    tx_weight = 4 * base_bytes + 2 + total_wlen  # 3,999,904 WU <= 4,000,000 WU
    total_checks = 8 * ((50 + 444250) // 100) + ((50 + 444350) // 100)  # 39,988 checks
    assert tx_weight <= 4_000_000
    print(f"Worst-case 4 MWU block at cost=100: {total_checks} OP_CHECK448SIG* checks (tx weight={tx_weight} WU <= 4,000,000 WU)")


BENCH_C = r'''
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <time.h>
#include "goldilocks/point_448.h"
#include "secp256k1.h"
#include "secp256k1_extrakeys.h"
#include "secp256k1_schnorrsig.h"

/* Minimal portable FIPS 180-4 SHA-256 (zero OS-specific crypto headers). */
typedef struct {
    uint32_t s[8];
    uint64_t bits;
    uint8_t buf[64];
    size_t idx;
} sha256_ctx;

static const uint32_t K256[64] = {
    0x428a2f98u,0x71374491u,0xb5c0fbcfu,0xe9b5dba5u,0x3956c25bu,0x59f111f1u,0x923f82a4u,0xab1c5ed5u,
    0xd807aa98u,0x12835b01u,0x243185beu,0x550c7dc3u,0x72be5d74u,0x80deb1feu,0x9bdc06a7u,0xc19bf174u,
    0xe49b69c1u,0xefbe4786u,0x0fc19dc6u,0x240ca1ccu,0x2de92c6fu,0x4a7484aau,0x5cb0a9dcu,0x76f988dau,
    0x983e5152u,0xa831c66du,0xb00327c8u,0xbf597fc7u,0xc6e00bf3u,0xd5a79147u,0x06ca6351u,0x14292967u,
    0x27b70a85u,0x2e1b2138u,0x4d2c6dfcu,0x53380d13u,0x650a7354u,0x766a0abbu,0x81c2c92eu,0x92722c85u,
    0xa2bfe8a1u,0xa81a664bu,0xc24b8b70u,0xc76c51a3u,0xd192e819u,0xd6990624u,0xf40e3585u,0x106aa070u,
    0x19a4c116u,0x1e376c08u,0x2748774cu,0x34b0bcb5u,0x391c0cb3u,0x4ed8aa4au,0x5b9cca4fu,0x682e6ff3u,
    0x748f82eeu,0x78a5636fu,0x84c87814u,0x8cc70208u,0x90befffau,0xa4506cebu,0xbef9a3f7u,0xc67178f2u
};

static inline uint32_t ror32(uint32_t x, unsigned n) { return (x >> n) | (x << (32 - n)); }

static void sha256_block(sha256_ctx *c, const uint8_t b[64]) {
    uint32_t w[64], a, bv, cv, d, e, f, g, h;
    for (int i = 0; i < 16; i++)
        w[i] = ((uint32_t)b[4*i]<<24)|((uint32_t)b[4*i+1]<<16)|((uint32_t)b[4*i+2]<<8)|b[4*i+3];
    for (int i = 16; i < 64; i++) {
        uint32_t s0 = ror32(w[i-15],7)^ror32(w[i-15],18)^(w[i-15]>>3);
        uint32_t s1 = ror32(w[i-2],17)^ror32(w[i-2],19)^(w[i-2]>>10);
        w[i] = w[i-16] + s0 + w[i-7] + s1;
    }
    a=c->s[0]; bv=c->s[1]; cv=c->s[2]; d=c->s[3]; e=c->s[4]; f=c->s[5]; g=c->s[6]; h=c->s[7];
    for (int i = 0; i < 64; i++) {
        uint32_t S1 = ror32(e,6)^ror32(e,11)^ror32(e,25);
        uint32_t ch = (e & f) ^ ((~e) & g);
        uint32_t t1 = h + S1 + ch + K256[i] + w[i];
        uint32_t S0 = ror32(a,2)^ror32(a,13)^ror32(a,22);
        uint32_t maj = (a & bv) ^ (a & cv) ^ (bv & cv);
        uint32_t t2 = S0 + maj;
        h=g; g=f; f=e; e=d+t1; d=cv; cv=bv; bv=a; a=t1+t2;
    }
    c->s[0]+=a; c->s[1]+=bv; c->s[2]+=cv; c->s[3]+=d;
    c->s[4]+=e; c->s[5]+=f; c->s[6]+=g; c->s[7]+=h;
}

static void sha256_init(sha256_ctx *c) {
    c->s[0]=0x6a09e667u; c->s[1]=0xbb67ae85u; c->s[2]=0x3c6ef372u; c->s[3]=0xa54ff53au;
    c->s[4]=0x510e527fu; c->s[5]=0x9b05688cu; c->s[6]=0x1f83d9abu; c->s[7]=0x5be0cd19u;
    c->bits = 0; c->idx = 0;
}

static void sha256_update(sha256_ctx *c, const uint8_t *p, size_t n) {
    c->bits += (uint64_t)n * 8;
    while (n > 0) {
        size_t take = 64 - c->idx;
        if (take > n) take = n;
        memcpy(c->buf + c->idx, p, take);
        c->idx += take; p += take; n -= take;
        if (c->idx == 64) { sha256_block(c, c->buf); c->idx = 0; }
    }
}

static void sha256_final(sha256_ctx *c, uint8_t out[32]) {
    uint64_t bits = c->bits;
    uint8_t pad = 0x80;
    sha256_update(c, &pad, 1);
    while (c->idx != 56) { uint8_t z = 0; sha256_update(c, &z, 1); }
    for (int i = 7; i >= 0; i--) { uint8_t b = (uint8_t)(bits >> (i * 8)); sha256_update(c, &b, 1); }
    for (int i = 0; i < 8; i++) {
        out[4*i]   = (uint8_t)(c->s[i] >> 24); out[4*i+1] = (uint8_t)(c->s[i] >> 16);
        out[4*i+2] = (uint8_t)(c->s[i] >> 8);  out[4*i+3] = (uint8_t)(c->s[i]);
    }
}

static double now_sec(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return ts.tv_sec + ts.tv_nsec * 1e-9;
}

/* Precompute tagged-hash midstate (BIP-340 / BIP-Schnorr448SF L69 optimization). */
static void init_tag_midstate(sha256_ctx *mid, const char *tag) {
    uint8_t th[32];
    sha256_ctx c;
    sha256_init(&c);
    sha256_update(&c, (const uint8_t *)tag, strlen(tag));
    sha256_final(&c, th);
    sha256_init(mid);
    sha256_update(mid, th, 32);
    sha256_update(mid, th, 32);
}

static void expand_scalar_448(goldilocks_448_scalar_p out, const sha256_ctx *mid,
                              const uint8_t r[56], const uint8_t pk[56], const uint8_t m[32]) {
    uint8_t buf[128];
    sha256_ctx base = *mid;
    sha256_update(&base, r, 56);
    sha256_update(&base, pk, 56);
    sha256_update(&base, m, 32);
    for (uint8_t ctr = 0; ctr < 4; ctr++) {
        sha256_ctx c = base;
        sha256_update(&c, &ctr, 1);
        sha256_final(&c, buf + ctr * 32);
    }
    goldilocks_448_scalar_decode_long(out, buf, 112);
}

static int verify448_vt_double(const sha256_ctx *mid, const uint8_t pk[56], const uint8_t m[32], const uint8_t sig[112]) {
    goldilocks_448_point_p P, R, lhs;
    goldilocks_448_scalar_p s, e, neg_e;
    if (goldilocks_448_point_decode(P, pk, GOLDILOCKS_FALSE) != GOLDILOCKS_SUCCESS) return 0;
    if (goldilocks_448_point_decode(R, sig, GOLDILOCKS_FALSE) != GOLDILOCKS_SUCCESS) return 0;
    if (goldilocks_448_scalar_decode(s, sig + 56) != GOLDILOCKS_SUCCESS) return 0;
    expand_scalar_448(e, mid, sig, pk, m);
    goldilocks_448_scalar_sub(neg_e, goldilocks_448_scalar_zero, e);
    goldilocks_448_base_double_scalarmul_non_secret(lhs, s, P, neg_e);
    return goldilocks_448_point_eq(lhs, R) == GOLDILOCKS_TRUE;
}

static int verify448_vt_encode(const sha256_ctx *mid, const uint8_t pk[56], const uint8_t m[32], const uint8_t sig[112]) {
    goldilocks_448_point_p P, Rprime;
    goldilocks_448_scalar_p s, e, neg_e;
    uint8_t r_out[56];
    if (goldilocks_448_point_decode(P, pk, GOLDILOCKS_FALSE) != GOLDILOCKS_SUCCESS) return 0;
    if (goldilocks_448_scalar_decode(s, sig + 56) != GOLDILOCKS_SUCCESS) return 0;
    expand_scalar_448(e, mid, sig, pk, m);
    goldilocks_448_scalar_sub(neg_e, goldilocks_448_scalar_zero, e);
    goldilocks_448_base_double_scalarmul_non_secret(Rprime, s, P, neg_e);
    if (goldilocks_448_point_eq(Rprime, goldilocks_448_point_identity) == GOLDILOCKS_TRUE) return 0;
    goldilocks_448_point_encode(r_out, Rprime);
    return memcmp(r_out, sig, 56) == 0;
}

static int verify448_separate_ct(const sha256_ctx *mid, const uint8_t pk[56], const uint8_t m[32], const uint8_t sig[112]) {
    goldilocks_448_point_p P, R, lhs, eP, rhs;
    goldilocks_448_scalar_p s, e;
    if (goldilocks_448_point_decode(P, pk, GOLDILOCKS_FALSE) != GOLDILOCKS_SUCCESS) return 0;
    if (goldilocks_448_point_decode(R, sig, GOLDILOCKS_FALSE) != GOLDILOCKS_SUCCESS) return 0;
    if (goldilocks_448_scalar_decode(s, sig + 56) != GOLDILOCKS_SUCCESS) return 0;
    expand_scalar_448(e, mid, sig, pk, m);
    goldilocks_448_precomputed_scalarmul(lhs, goldilocks_448_precomputed_base, s);
    goldilocks_448_point_scalarmul(eP, P, e);
    goldilocks_448_point_add(rhs, R, eP);
    return goldilocks_448_point_eq(lhs, rhs) == GOLDILOCKS_TRUE;
}

static void hex2bytes(const char *hex, uint8_t *out, size_t n) {
    for (size_t i = 0; i < n; i++) {
        unsigned int v;
        sscanf(hex + 2*i, "%2x", &v);
        out[i] = (uint8_t)v;
    }
}

int main(void) {
    uint8_t pk1[56], m1[32], sig1[112], pk2[56], m2[32], sig2[112], sig_bad[112];
    hex2bytes("6666666666666666666666666666666666666666666666666666666633333333333333333333333333333333333333333333333333333333", pk1, 56);
    memset(m1, 0, 32);
    hex2bytes("e6f754bb37ff32c95428fe3eb5b18aba3c63cec1a9997c76b8cf3719c3c49611385e2cdc76760dbd02ae0187841ddba2b8faa1819c6c5960a49daa0a83e9382ade31e7d1ae3ed7e10c0854d9df5fd9bcb9056cfd0d30303d56e9ace610abd8c7f2c442d95acc5aad952e2595d68e5833", sig1, 112);

    hex2bytes("00000000000000000000000000000000000000000000000000000000fdffffffffffffffffffffffffffffffffffffffffffffffffffffff", pk2, 56);
    hex2bytes("000102030405060708090a0b0c0d0e0f101112131415161718191a1b1c1d1e1f", m2, 32);
    hex2bytes("84f090700ecccac2083176f865cb5a06501b0128ebaa3ea71e67e3be856624abde580c1c30e4904225272b17c7c839b66b566026da75a6fb7c20b58f2b617154ed379ddd2a744c0d16f8ac52d88293cbb6c25de7cf2fda01c3e8435d63e99cda9cd21abae838b74fc3742813cd5c4826", sig2, 112);

    memcpy(sig_bad, sig2, 112);
    sig_bad[56] ^= 1;

    sha256_ctx mid;
    init_tag_midstate(&mid, "decaf448/schnorr/challenge");

    if (!verify448_vt_double(&mid, pk1, m1, sig1) || !verify448_vt_double(&mid, pk2, m2, sig2) ||
        !verify448_vt_encode(&mid, pk2, m2, sig2) || !verify448_separate_ct(&mid, pk2, m2, sig2) ||
        verify448_vt_double(&mid, pk2, m2, sig_bad)) {
        fprintf(stderr, "Self-check failed!\n");
        return 2;
    }

    secp256k1_context *ctx = secp256k1_context_create(SECP256K1_CONTEXT_NONE);
    uint8_t seckey[32] = {0x42, 0x13, 0x37, 0x99};
    secp256k1_keypair kp;
    secp256k1_xonly_pubkey xpk;
    uint8_t sig340[64], sig340_bad[64], msg340[32], aux340[32] = {0};
    memcpy(msg340, m2, 32);
    if (!secp256k1_keypair_create(ctx, &kp, seckey)) return 3;
    if (!secp256k1_keypair_xonly_pub(ctx, &xpk, NULL, &kp)) return 3;
    if (!secp256k1_schnorrsig_sign32(ctx, sig340, msg340, &kp, aux340)) return 3;
    memcpy(sig340_bad, sig340, 64);
    sig340_bad[32] ^= 1;
    uint8_t xpk_ser[32];
    if (!secp256k1_xonly_pubkey_serialize(ctx, xpk_ser, &xpk)) return 3;

    const int N = 5000;
    const int RUNS = 5;
    volatile int sink = 0;

    for (int i = 0; i < 300; i++) {
        secp256k1_xonly_pubkey p;
        if (secp256k1_xonly_pubkey_parse(ctx, &p, xpk_ser))
            sink += secp256k1_schnorrsig_verify(ctx, sig340, msg340, 32, &p);
        sink += verify448_vt_double(&mid, pk2, m2, sig2);
    }

    for (int r = 0; r < RUNS; r++) {
        double t0 = now_sec();
        for (int i = 0; i < N; i++) {
            secp256k1_xonly_pubkey p;
            if (secp256k1_xonly_pubkey_parse(ctx, &p, xpk_ser))
                sink += secp256k1_schnorrsig_verify(ctx, sig340, msg340, 32, &p);
        }
        double t340 = (now_sec() - t0) / N * 1e6;

        t0 = now_sec();
        for (int i = 0; i < N; i++) {
            secp256k1_xonly_pubkey p;
            if (secp256k1_xonly_pubkey_parse(ctx, &p, xpk_ser))
                sink += secp256k1_schnorrsig_verify(ctx, sig340_bad, msg340, 32, &p);
        }
        double t340_fail = (now_sec() - t0) / N * 1e6;

        t0 = now_sec();
        for (int i = 0; i < N; i++) sink += verify448_vt_double(&mid, pk2, m2, sig2);
        double t448_vt = (now_sec() - t0) / N * 1e6;

        t0 = now_sec();
        for (int i = 0; i < N; i++) sink += verify448_vt_double(&mid, pk2, m2, sig_bad);
        double t448_vt_fail = (now_sec() - t0) / N * 1e6;

        t0 = now_sec();
        for (int i = 0; i < N; i++) sink += verify448_vt_encode(&mid, pk2, m2, sig2);
        double t448_enc = (now_sec() - t0) / N * 1e6;

        t0 = now_sec();
        for (int i = 0; i < N; i++) sink += verify448_separate_ct(&mid, pk2, m2, sig2);
        double t448_sep = (now_sec() - t0) / N * 1e6;

        printf("RUN %d: v340=%.2f v340_fail=%.2f v448_vt=%.2f v448_vt_fail=%.2f v448_enc=%.2f v448_sep=%.2f\n",
               r, t340, t340_fail, t448_vt, t448_vt_fail, t448_enc, t448_sep);
    }
    secp256k1_context_destroy(ctx);
    return sink == 0 ? 1 : 0;
}
'''


def run_benchmark(decaf_dir: str, secp_dir: str) -> None:
    print("\n=== PART 2: EMPIRICAL Verify448 vs Verify340 BENCHMARK (-O3, 5x5000 trials) ===")
    cc = os.environ.get("CC", "clang")
    with tempfile.TemporaryDirectory() as work:
        inc = [
            f"-I{decaf_dir}/src",
            f"-I{decaf_dir}/src/include",
            f"-I{decaf_dir}/src/public_include",
            f"-I{decaf_dir}/src/include/arch_ref64",
            f"-I{decaf_dir}/src/arch_ref64",
            f"-I{work}",
        ]
        subprocess.check_call([
            cc, "-O3", "-w", *inc,
            f"{decaf_dir}/src/goldilocks_gen_tables.c",
            f"{decaf_dir}/src/goldilocks.c",
            f"{decaf_dir}/src/scalar.c",
            f"{decaf_dir}/src/arch_ref64/f_impl.c",
            f"{decaf_dir}/src/f_arithmetic.c",
            f"{decaf_dir}/src/f_generic.c",
            f"{decaf_dir}/src/utils.c",
            "-o", f"{work}/gen_tables",
        ])
        tables_c = subprocess.check_output([f"{work}/gen_tables"], text=True)
        with open(f"{work}/goldilocks_tables.c", "w") as f:
            f.write(tables_c)
        with open(f"{work}/bench.c", "w") as f:
            f.write(BENCH_C)

        subprocess.check_call([
            cc, "-O3", "-w", *inc,
            f"-I{secp_dir}/include", f"-I{secp_dir}/src",
            "-DENABLE_MODULE_EXTRAKEYS=1", "-DENABLE_MODULE_SCHNORRSIG=1",
            "-DECMULT_WINDOW_SIZE=15", "-DECMULT_GEN_PREC_BITS=4",
            "-DCOMB_BLOCKS=43", "-DCOMB_TEETH=6",
            f"{work}/bench.c",
            f"{work}/goldilocks_tables.c",
            f"{decaf_dir}/src/goldilocks.c",
            f"{decaf_dir}/src/scalar.c",
            f"{decaf_dir}/src/arch_ref64/f_impl.c",
            f"{decaf_dir}/src/f_arithmetic.c",
            f"{decaf_dir}/src/f_generic.c",
            f"{decaf_dir}/src/utils.c",
            f"{secp_dir}/src/secp256k1.c",
            f"{secp_dir}/src/precomputed_ecmult.c",
            f"{secp_dir}/src/precomputed_ecmult_gen.c",
            "-o", f"{work}/bench",
        ])
        out = subprocess.check_output([f"{work}/bench"], text=True)
        print(out.strip())

        vals = {k: [] for k in ("v340", "v340_fail", "v448_vt", "v448_vt_fail", "v448_enc", "v448_sep")}
        for line in out.strip().splitlines():
            for tok in line.split():
                if "=" in tok:
                    k, v = tok.split("=")
                    if k in vals:
                        vals[k].append(float(v))
        med = {k: statistics.median(v) for k, v in vals.items()}
        print("\nMEDIANS (us/verify):")
        for k, v in med.items():
            ratio = v / med["v340"]
            parity = 50.0 * ratio
            blk_s = (v * (80000 if k.startswith("v340") else 39988)) / 1e6
            blk_ratio = blk_s / (med["v340"] * 80000 / 1e6)
            print(f"  {k:14s}: {v:6.2f} us | {ratio:4.2f}x Verify340 | parity charge={parity:5.1f} | worst-case block={blk_s:.2f}s ({blk_ratio:.2f}x Tapscript)")


if __name__ == "__main__":
    run_algebraic_analysis()
    if len(sys.argv) == 3:
        run_benchmark(sys.argv[1], sys.argv[2])
    else:
        print("\n(Pass <path-to-libgoldilocks> <path-to-secp256k1> to run Part 2 empirical C benchmark.)")
