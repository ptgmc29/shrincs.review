#!/usr/bin/env python3
"""Clean-room live qemu-or1k reproducer for FND-172517.

Compiles unmodified rbitcoin-org/libsecp521r1 (commit 5576d1da62415864b2046e0e208ad63f89d95258)
with Debian or1k-elf-gcc 14.2.0 -mhard-mul -DSECP256K1_WIDEMUL_INT64 across -O1, -O2, -O3,
-Os, and -Oz, links an asserted 0-branch __muldi3 helper, and traces exact retired instructions
under qemu-or1k -d exec,nochain for p521_fe_inv (mod p), p521_scalar_inverse (mod n), x=0,
and negative control p521_modinv32_divsteps_30.

Usage:
  python3 repro_or1k_modinv32.py --repo /path/to/libsecp521r1
"""
import argparse
import hashlib
import os
import re
import subprocess
import tempfile

P_MOD = (1 << 521) - 1
N_MOD = 0x01fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409

FAKE_HEADERS = {
    "stdint.h": """#ifndef _S
#define _S
typedef signed char int8_t; typedef unsigned char uint8_t;
typedef short int16_t; typedef unsigned short uint16_t;
typedef int int32_t; typedef unsigned int uint32_t;
typedef long long int64_t; typedef unsigned long long uint64_t;
typedef long intptr_t; typedef unsigned long uintptr_t;
#define INT32_MIN (-2147483647-1)
#define INT32_MAX 2147483647
#define UINT32_MAX 4294967295U
#define INT64_MIN (-9223372036854775807LL-1)
#define INT64_MAX 9223372036854775807LL
#define UINT64_MAX 18446744073709551615ULL
#define INT64_C(x) x##LL
#define UINT64_C(x) x##ULL
#define UINT32_C(x) x##UL
#endif
""",
    "stddef.h": "#ifndef _D\n#define _D\ntypedef __SIZE_TYPE__ size_t;\ntypedef __PTRDIFF_TYPE__ ptrdiff_t;\n#define NULL ((void*)0)\n#endif\n",
    "stdlib.h": "#include <stddef.h>\nvoid *malloc(size_t); void free(void *); void abort(void);\n",
    "string.h": "#include <stddef.h>\nvoid *memcpy(void*,const void*,size_t); void *memmove(void*,const void*,size_t); void *memset(void*,int,size_t); int memcmp(const void*,const void*,size_t);\n",
    "limits.h": "#define CHAR_BIT 8\n#define UCHAR_MAX 255\n#define INT_MIN (-2147483647-1)\n#define INT_MAX 2147483647\n#define UINT_MAX 4294967295U\n#define SIZE_MAX ((size_t)-1)\n",
    "stdio.h": "#include <stddef.h>\ntypedef void FILE; extern FILE *stderr; int fprintf(FILE*,const char*,...); int printf(const char*,...);\n",
}

RUNTIME_C = r'''
#include <stdint.h>
#include <stddef.h>

static void sys_write(int fd, const void *buf, size_t len) {
    register uint32_t r3 __asm__("r3") = (uint32_t)fd;
    register uint32_t r4 __asm__("r4") = (uint32_t)(uintptr_t)buf;
    register uint32_t r5 __asm__("r5") = (uint32_t)len;
    register uint32_t r11 __asm__("r11") = 64;
    __asm__ volatile ("l.sys 1" : "+r"(r3), "+r"(r11) : "r"(r4), "r"(r5) : "memory");
}
static void sys_exit(int code) {
    register uint32_t r3 __asm__("r3") = (uint32_t)code;
    register uint32_t r11 __asm__("r11") = 94;
    __asm__ volatile ("l.sys 1" : "+r"(r3), "+r"(r11) :: "memory");
    for(;;);
}
void *memcpy(void *dst, const void *src, size_t n) {
    unsigned char *d = (unsigned char *)dst;
    const unsigned char *s = (const unsigned char *)src;
    for (size_t i = 0; i < n; i++) d[i] = s[i];
    return dst;
}
void *memmove(void *dst, const void *src, size_t n) { return memcpy(dst, src, n); }
void *memset(void *dst, int v, size_t n) {
    unsigned char *d = (unsigned char *)dst;
    for (size_t i = 0; i < n; i++) d[i] = (unsigned char)v;
    return dst;
}
int memcmp(const void *a, const void *b, size_t n) {
    const unsigned char *x = a, *y = b;
    for (size_t i = 0; i < n; i++) if (x[i] != y[i]) return x[i] - y[i];
    return 0;
}
void *malloc(size_t n) { (void)n; return NULL; }
void free(void *p) { (void)p; }
void abort(void) { sys_exit(2); }
int printf(const char *f, ...) { (void)f; return 0; }
int fprintf(void *fp, const char *f, ...) { (void)fp; (void)f; return 0; }
void *stderr = NULL;

__attribute__((noinline))
uint64_t __muldi3(uint64_t a, uint64_t b) {
    uint32_t al = (uint32_t)a, ah = (uint32_t)(a >> 32);
    uint32_t bl = (uint32_t)b, bh = (uint32_t)(b >> 32);
    uint32_t a0 = al & 0xffffu, a1 = al >> 16;
    uint32_t b0 = bl & 0xffffu, b1 = bl >> 16;
    uint32_t p00 = a0 * b0, p01 = a0 * b1, p10 = a1 * b0, p11 = a1 * b1;
    uint32_t mid = (p00 >> 16) + (p01 & 0xffffu) + (p10 & 0xffffu);
    uint32_t lo = (p00 & 0xffffu) | (mid << 16);
    uint32_t hi = p11 + (p01 >> 16) + (p10 >> 16) + (mid >> 16) + al * bh + ah * bl;
    return ((uint64_t)hi << 32) | (uint64_t)lo;
}
__attribute__((noinline))
uint64_t __ashldi3(uint64_t a, int b) {
    uint32_t s = (uint32_t)b & 63u;
    uint32_t lo = (uint32_t)a, hi = (uint32_t)(a >> 32);
    uint32_t ge32 = -(s >> 5);
    uint32_t nz = -((s & 31u) != 0u);
    uint32_t s5 = s & 31u;
    uint32_t rlo_lt = lo << s5;
    uint32_t rhi_lt = (hi << s5) | ((lo >> (32u - s5)) & nz);
    uint32_t rlo_ge = 0u;
    uint32_t rhi_ge = lo << s5;
    uint32_t rlo = (rlo_lt & ~ge32) | (rlo_ge & ge32);
    uint32_t rhi = (rhi_lt & ~ge32) | (rhi_ge & ge32);
    return ((uint64_t)rhi << 32) | (uint64_t)rlo;
}
__attribute__((noinline))
uint64_t __lshrdi3(uint64_t a, int b) {
    uint32_t s = (uint32_t)b & 63u;
    uint32_t lo = (uint32_t)a, hi = (uint32_t)(a >> 32);
    uint32_t ge32 = -(s >> 5);
    uint32_t nz = -((s & 31u) != 0u);
    uint32_t s5 = s & 31u;
    uint32_t rhi_lt = hi >> s5;
    uint32_t rlo_lt = (lo >> s5) | ((hi << (32u - s5)) & nz);
    uint32_t rhi_ge = 0u;
    uint32_t rlo_ge = hi >> s5;
    uint32_t rlo = (rlo_lt & ~ge32) | (rlo_ge & ge32);
    uint32_t rhi = (rhi_lt & ~ge32) | (rhi_ge & ge32);
    return ((uint64_t)rhi << 32) | (uint64_t)rlo;
}
'''


def gen_bytes66(tag, idx, mod):
    h1 = hashlib.sha512(f"{tag}:{idx}:a".encode()).digest()
    h2 = hashlib.sha512(f"{tag}:{idx}:b".encode()).digest()
    val = int.from_bytes(h1 + h2[:2], "big") % (mod - 1) + 1
    return val, val.to_bytes(66, "big")


def c_arr(name, items):
    rows = ["  {" + ",".join(f"0x{x:02x}" for x in b) + "}" for _, b in items]
    return f"static const unsigned char {name}[{len(items)}][66] = {{\n" + ",\n".join(rows) + "\n};\n"


def run_opt(repo, opt, fe_vals, sc_vals):
    p521 = os.path.join(repo, "p521")
    harness_c = RUNTIME_C + r'''
#include "include/secp521r1.h"
#include "src/secp521r1.c"

__attribute__((noinline, noclone)) void mark_start(void) { __asm__ volatile ("" ::: "memory"); }
__attribute__((noinline, noclone)) void mark_end(void) { __asm__ volatile ("" ::: "memory"); }
__attribute__((noinline, noclone)) static void run_fe_inv(p521_fe *r, const p521_fe *a) { mark_start(); p521_fe_inv(r, a); mark_end(); }
__attribute__((noinline, noclone)) static void run_sc_inv(p521_scalar *r, const p521_scalar *a) { mark_start(); p521_scalar_inverse(r, a); mark_end(); }
__attribute__((noinline, noclone)) static int32_t run_divsteps(int32_t z, uint32_t f0, uint32_t g0, p521_modinv32_trans2x2 *t) {
    int32_t res; mark_start(); res = p521_modinv32_divsteps_30(z, f0, g0, t); mark_end(); return res;
}
''' + c_arr("FE_IN", fe_vals) + c_arr("SC_IN", sc_vals) + r'''
static unsigned char outbuf[64 * 66];
static volatile int32_t sink_div;

void _start(void) {
    unsigned char tmp[68];
    p521_fe a, r;
    p521_scalar sa, sr;
    int out_idx = 0;

    for (int i = 0; i < 30; i++) {
        memcpy(tmp, FE_IN[i], 66);
        p521_fe_set_bytes_limit(&a, tmp);
        run_fe_inv(&r, &a);
        p521_fe_normalize(&r);
        p521_fe_get_bytes(outbuf + out_idx * 66, &r);
        out_idx++;
    }
    memcpy(tmp, FE_IN[0], 66); p521_fe_set_bytes_limit(&a, tmp); run_fe_inv(&r, &a);
    p521_fe_clear(&a); run_fe_inv(&r, &a);

    for (int i = 0; i < 30; i++) {
        int ov = 0;
        memcpy(tmp, SC_IN[i], 66);
        p521_scalar_set_b66(&sa, tmp, &ov);
        run_sc_inv(&sr, &sa);
        p521_scalar_get_b66(outbuf + out_idx * 66, &sr);
        out_idx++;
    }
    { int ov = 0; memcpy(tmp, SC_IN[0], 66); p521_scalar_set_b66(&sa, tmp, &ov); run_sc_inv(&sr, &sa); }
    p521_scalar_clear(&sa); run_sc_inv(&sr, &sa);

    for (int i = 0; i < 30; i++) {
        p521_modinv32_trans2x2 t;
        int32_t zeta = -1 - (i % 7);
        uint32_t f0 = (uint32_t)((FE_IN[i][65] | ((uint32_t)FE_IN[i][64]<<8) | ((uint32_t)FE_IN[i][63]<<16) | ((uint32_t)FE_IN[i][62]<<24)) | 1u);
        uint32_t g0 = (uint32_t)(SC_IN[i][65] | ((uint32_t)SC_IN[i][64]<<8) | ((uint32_t)SC_IN[i][63]<<16) | ((uint32_t)SC_IN[i][62]<<24));
        sink_div = run_divsteps(zeta, f0, g0, &t);
    }

    sys_write(1, outbuf, (size_t)out_idx * 66);
    sys_exit(0);
}
'''
    with tempfile.TemporaryDirectory() as td:
        inc = os.path.join(td, "inc")
        os.makedirs(inc)
        for k, v in FAKE_HEADERS.items():
            with open(os.path.join(inc, k), "w") as f:
                f.write(v)
        cfile = os.path.join(td, "test.c")
        with open(cfile, "w") as f:
            f.write(harness_c)
        elf = os.path.join(td, "test.elf")
        cmd = [
            "or1k-elf-gcc", "-mhard-mul", opt, "-ffunction-sections", "-fdata-sections",
            "-DSECP256K1_WIDEMUL_INT64", "-ffreestanding", "-nostdinc",
            f"-I{inc}", f"-I{p521}", f"-I{p521}/src", f"-I{repo}/src",
            "-nostdlib", "-Wl,--gc-sections", "-Wl,-Ttext=0x00400000", "-e", "_start",
            cfile, "-o", elf,
        ]
        subprocess.run(cmd, check=True)
        dis = subprocess.check_output(["or1k-elf-objdump", "-d", elf], text=True)
        pc_list, pc_to_idx, syms, fn_stats = [], {}, {}, {}
        muldi3_brs = 0
        cur_fn = None
        for line in dis.splitlines():
            ms = re.match(r'^([0-9a-f]+) <([^>]+)>:', line)
            if ms:
                cur_fn = ms.group(2)
                syms[cur_fn] = int(ms.group(1), 16)
                fn_stats[cur_fn] = {"bf": 0, "sfltu": 0}
                continue
            mi = re.match(r'^\s*([0-9a-f]+):\s+(?:[0-9a-f]{2}\s+){4}\s*(.*)$', line)
            if mi:
                pc = int(mi.group(1), 16)
                ins = mi.group(2).strip()
                pc_to_idx[pc] = len(pc_list)
                pc_list.append((pc, ins))
                if cur_fn == "__muldi3" and re.match(r'^l\.(bf|bnf)\b', ins):
                    muldi3_brs += 1
                if cur_fn in fn_stats:
                    if re.match(r'^l\.(bf|bnf)\b', ins):
                        fn_stats[cur_fn]["bf"] += 1
                    if re.match(r'^l\.sf(ltu|gtu)\b', ins):
                        fn_stats[cur_fn]["sfltu"] += 1
        assert muldi3_brs == 0
        term_re = re.compile(r'^l\.(bf|bnf|j|jal|jr|jalr|sys)\b')
        block_insns = {}
        for idx, (pc, _) in enumerate(pc_list):
            j = idx
            while j < len(pc_list):
                op = pc_list[j][1]
                if term_re.match(op):
                    end_idx = j if op.startswith("l.sys") else min(j + 1, len(pc_list) - 1)
                    block_insns[pc] = (end_idx - idx + 1, pc_list[end_idx][0])
                    break
                j += 1
            else:
                block_insns[pc] = (len(pc_list) - idx, pc_list[-1][0])
        ms_pc, me_pc = syms["mark_start"], syms["mark_end"]
        p = subprocess.Popen(["qemu-or1k", "-d", "exec,nochain", elf], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        active, cur, pending, counts = False, 0, None, []
        trace_re = re.compile(r'Trace 0:\s+0x[0-9a-f]+\s+\[[0-9a-f]+/([0-9a-f]+)/')
        for raw_line in p.stderr:
            m = trace_re.search(raw_line.decode("latin1"))
            if not m:
                continue
            pc = int(m.group(1), 16)
            if pending is not None:
                p_pc, p_cnt, p_end = pending
                cur += (pc_to_idx[pc] - pc_to_idx[p_pc]) if (p_pc < pc <= p_end and pc in pc_to_idx) else p_cnt
                pending = None
            if pc == ms_pc:
                active, cur = True, 0
            elif pc == me_pc:
                if active:
                    counts.append(cur)
                active = False
            if active and pc in block_insns:
                cnt, end_pc = block_insns[pc]
                pending = (pc, cnt, end_pc)
        stdout_data = p.stdout.read()
        p.wait()
        assert p.returncode == 0
        for i in range(30):
            assert (fe_vals[i][0] * int.from_bytes(stdout_data[i * 66:(i + 1) * 66], "big")) % P_MOD == 1
            assert (sc_vals[i][0] * int.from_bytes(stdout_data[(30 + i) * 66:(31 + i) * 66], "big")) % N_MOD == 1
        fe30, fe_rep, fe_zero = counts[0:30], counts[30], counts[31]
        sc30, sc_rep, sc_zero = counts[32:62], counts[62], counts[63]
        div30 = counts[64:94]
        assert fe_rep == fe30[0] and sc_rep == sc30[0]
        print(f"or1k -mhard-mul {opt}: muldi3_brs=0 math=60/60_OK jitter=0 modinv32={fn_stats.get('p521_modinv32')} update_de={fn_stats.get('p521_modinv32_update_de_30')}")
        print(f"  FE inv: {min(fe30)}..{max(fe30)} spread={max(fe30)-min(fe30)} uniq={len(set(fe30))}/30 x=0:{fe_zero}")
        print(f"  SC inv: {min(sc30)}..{max(sc30)} spread={max(sc30)-min(sc30)} uniq={len(set(sc30))}/30 x=0:{sc_zero}")
        print(f"  divsteps_30: {min(div30)}..{max(div30)} spread={max(div30)-min(div30)}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True, help="Path to unmodified libsecp521r1 checkout at 5576d1da")
    args = ap.parse_args()
    fe_vals = [gen_bytes66("fe_inv", i, P_MOD) for i in range(30)]
    sc_vals = [gen_bytes66("sc_inv", i, N_MOD) for i in range(30)]
    for opt in ["-O1", "-O2", "-O3", "-Os", "-Oz"]:
        run_opt(args.repo, opt, fe_vals, sc_vals)


if __name__ == "__main__":
    main()
