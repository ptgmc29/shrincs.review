#!/usr/bin/env python3
"""Clean-room live qemu-or1k reproducer for OpenRISC GCC 14.2.0 secret l.sfeq+l.bf branches in
p521_fe_impl_normalize, p521_fe_impl_normalizes_to_zero, p521_fe_impl_is_zero (and scalar eq/is_zero).

Compiles unmodified rbitcoin-org/libsecp521r1 (commit 5576d1da62415864b2046e0e208ad63f89d95258)
with Debian or1k-elf-gcc 14.2.0 -mhard-mul -DSECP256K1_WIDEMUL_INT64 across -O1, -O2, -O3,
-Os, -Oz (and -O2 -mcmov), and traces exact retired instructions under qemu-or1k -d exec,nochain.
ZERO 64-bit arithmetic and ZERO multiplies in p521_fe_impl_normalize / normalizes_to_zero / is_zero.

Usage:
  python3 repro_or1k_fe_normalize.py --repo /path/to/libsecp521r1
"""
import argparse
import os
import re
import subprocess
import tempfile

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

HARNESS_C = r'''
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

#include "include/secp521r1.h"
#include "src/secp521r1.c"

__attribute__((noinline)) void mark_start(void) { __asm__ volatile ("" ::: "memory"); }
__attribute__((noinline)) void mark_end(void)   { __asm__ volatile ("" ::: "memory"); }

__attribute__((noinline)) void run_norm(p521_fe *r) {
    mark_start();
    p521_fe_impl_normalize(r);
    mark_end();
}
__attribute__((noinline)) int run_n2z(const p521_fe *r) {
    mark_start();
    int v = p521_fe_impl_normalizes_to_zero(r);
    mark_end();
    return v;
}
__attribute__((noinline)) int run_is0(const p521_fe *r) {
    mark_start();
    int v = p521_fe_impl_is_zero(r);
    mark_end();
    return v;
}
__attribute__((noinline)) void run_cmov(p521_fe *r, const p521_fe *a, int f) {
    mark_start();
    p521_fe_impl_cmov(r, a, f);
    mark_end();
}

static p521_fe mk_fe(int kind) {
    p521_fe f;
    int i;
    if (kind == 0) { /* canonical 0 */
        for (i = 0; i < 21; i++) f.n[i] = 0;
    } else if (kind == 1) { /* unnormalized p = 2^521 - 1 */
        for (i = 0; i < 20; i++) f.n[i] = P521_FE_M;
        f.n[20] = P521_FE_TOPM;
    } else if (kind == 2) { /* t[20] == TOPM, low limbs != M */
        for (i = 0; i < 20; i++) f.n[i] = 0x123456u + (uint32_t)i;
        f.n[20] = P521_FE_TOPM;
    } else if (kind == 3) { /* low limbs == M, t[20] != TOPM */
        for (i = 0; i < 20; i++) f.n[i] = P521_FE_M;
        f.n[20] = 0x12345u;
    } else if (kind == 4) { /* 2p = 2*(2^521-1), magnitude 2 */
        for (i = 0; i < 20; i++) f.n[i] = 2u * P521_FE_M;
        f.n[20] = 2u * P521_FE_TOPM;
    } else { /* generic nonzero */
        for (i = 0; i < 20; i++) f.n[i] = 0x100001u + (uint32_t)(i * 7);
        f.n[20] = 0x54321u;
    }
    return f;
}

void _start(void) {
    unsigned char out[32];
    int oi = 0;
    p521_fe ref_b = mk_fe(5);

    /* 6 kinds for normalize + repeat kind 0 */
    for (int k = 0; k < 6; k++) {
        p521_fe t = mk_fe(k);
        run_norm(&t);
        /* Verify canonical 0 for k in {0,1,4} and nonzero for k in {2,3,5} */
        uint32_t acc = 0;
        for (int i = 0; i < 21; i++) acc |= t.n[i];
        out[oi++] = (acc == 0) ? 1 : 0;
    }
    { p521_fe t = mk_fe(0); run_norm(&t); }

    /* 6 kinds for normalizes_to_zero + repeat kind 0 */
    for (int k = 0; k < 6; k++) {
        p521_fe t = mk_fe(k);
        out[oi++] = (unsigned char)run_n2z(&t);
    }
    { p521_fe t = mk_fe(0); (void)run_n2z(&t); }

    /* 2 kinds (0 vs nonzero) for is_zero + repeat */
    { p521_fe t = mk_fe(0); out[oi++] = (unsigned char)run_is0(&t); }
    { p521_fe t = mk_fe(5); out[oi++] = (unsigned char)run_is0(&t); }
    { p521_fe t = mk_fe(0); (void)run_is0(&t); }

    /* 6 kinds for negative control cmov */
    for (int k = 0; k < 6; k++) {
        p521_fe t = mk_fe(k);
        run_cmov(&t, &ref_b, k & 1);
        out[oi++] = (unsigned char)(t.n[0] & 0xff);
    }

    sys_write(1, out, (size_t)oi);
    sys_exit(0);
}
'''


def run_opt(repo, extra_flags):
    p521 = os.path.join(repo, "p521")
    with tempfile.TemporaryDirectory() as td:
        inc = os.path.join(td, "inc")
        os.makedirs(inc)
        for k, v in FAKE_HEADERS.items():
            with open(os.path.join(inc, k), "w") as f:
                f.write(v)
        cfile = os.path.join(td, "test.c")
        with open(cfile, "w") as f:
            f.write(HARNESS_C)
        elf = os.path.join(td, "test.elf")
        cmd = [
            "or1k-elf-gcc", "-mhard-mul", *extra_flags, "-ffunction-sections", "-fdata-sections",
            "-DSECP256K1_WIDEMUL_INT64", "-ffreestanding", "-nostdinc",
            f"-I{inc}", f"-I{p521}", f"-I{p521}/src", f"-I{repo}/src",
            "-nostdlib", "-Wl,--gc-sections", "-Wl,-Ttext=0x00400000", "-e", "_start",
            cfile, "-o", elf,
        ]
        subprocess.run(cmd, check=True)
        dis = subprocess.check_output(["or1k-elf-objdump", "-d", elf], text=True)
        pc_list, pc_to_idx, syms, fn_sfeq = [], {}, {}, {}
        cur_fn = None
        for line in dis.splitlines():
            ms = re.match(r'^([0-9a-f]+) <([^>]+)>:', line)
            if ms:
                cur_fn = ms.group(2)
                syms[cur_fn] = int(ms.group(1), 16)
                fn_sfeq[cur_fn] = 0
                continue
            mi = re.match(r'^\s*([0-9a-f]+):\s+(?:[0-9a-f]{2}\s+){4}\s*(.*)$', line)
            if mi:
                pc = int(mi.group(1), 16)
                ins = mi.group(2).strip()
                pc_to_idx[pc] = len(pc_list)
                pc_list.append((pc, ins))
                if cur_fn in fn_sfeq and re.match(r'^l\.sfeq\b', ins):
                    fn_sfeq[cur_fn] += 1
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
        # Verify exact math: kinds {0, 1(p), 4(2p)} normalize to zero; {2, 3, 5} do not
        assert list(stdout_data[0:6]) == [1, 1, 0, 0, 1, 0], list(stdout_data[0:6])
        assert list(stdout_data[6:12]) == [1, 1, 0, 0, 1, 0], list(stdout_data[6:12])
        assert list(stdout_data[12:14]) == [1, 0], list(stdout_data[12:14])
        norm6, norm_rep = counts[0:6], counts[6]
        n2z6, n2z_rep = counts[7:13], counts[13]
        is0_2, is0_rep = counts[14:16], counts[16]
        cmov6 = counts[17:23]
        assert norm_rep == norm6[0] and n2z_rep == n2z6[0] and is0_rep == is0_2[0]
        fl_str = " ".join(extra_flags)
        s_norm = fn_sfeq.get("p521_fe_impl_normalize", 0) + fn_sfeq.get("run_norm", 0)
        s_n2z = fn_sfeq.get("p521_fe_impl_normalizes_to_zero", 0) + fn_sfeq.get("run_n2z", 0)
        s_is0 = fn_sfeq.get("run_is0", 0)
        print(f"or1k {fl_str:10s} sfeq(norm/n2z/is0)={s_norm}/{s_n2z}/{s_is0} | NORM={norm6} (sp={max(norm6)-min(norm6)}) | N2Z={n2z6} (sp={max(n2z6)-min(n2z6)}) | IS0={is0_2} (sp={max(is0_2)-min(is0_2)}) | CMOV={cmov6} (sp={max(cmov6)-min(cmov6)})")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    args = ap.parse_args()
    for fl in [["-O1"], ["-O2"], ["-O3"], ["-Os"], ["-Oz"], ["-O2", "-mcmov"]]:
        run_opt(args.repo, fl)


if __name__ == "__main__":
    main()
