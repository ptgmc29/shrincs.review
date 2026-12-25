#!/usr/bin/env python3
"""Clean-room live qemu-sh4 reproducer for SuperH SH-1 (sh-elf-gcc-13 -m1 -ml) libgcc ___muldi3/___mulsi3
secret branches in 21x25 p521_fe_impl_mul and p521_fe_impl_sqr.

Compiles unmodified rbitcoin-org/libsecp521r1 (commit 5576d1da62415864b2046e0e208ad63f89d95258)
with Debian sh-elf-gcc-13 -m1 -ml -DSECP256K1_WIDEMUL_INT64 across -O1, -O2, -O3, -Os (plus A/B
hardware-multiply control -m2 -ml -O2), links the real GCC 13 libgcc.a, and traces exact retired
instructions under qemu-sh4 -d exec,nochain for 30 field multiplications, 30 field squarings,
zero/small inputs, and negative control p521_fe_impl_cmov.

Usage:
  python3 repro_sh1_field_mul.py --repo /path/to/libsecp521r1
"""
import argparse
import hashlib
import os
import re
import subprocess
import tempfile

P_MOD = (1 << 521) - 1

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

LD_SCRIPT = '''ENTRY(_start)
SECTIONS {
  . = 0x00400000 + SIZEOF_HEADERS;
  .text : { *(.text*) *(.rodata*) }
  . = ALIGN(0x1000);
  .data : { *(.data*) }
  .bss : { *(.bss*) *(COMMON) }
}
'''

RUNTIME_C = r'''
#include <stdint.h>
#include <stddef.h>

static void sys_write(int fd, const void *buf, size_t len) {
    register long r4 __asm__("r4") = fd;
    register long r5 __asm__("r5") = (long)buf;
    register long r6 __asm__("r6") = (long)len;
    register long r3 __asm__("r3") = 4;
    __asm__ volatile ("trapa #0x13\n\tnop\n\tnop\n\tnop\n\tnop\n\tnop" : "+r"(r4) : "r"(r5), "r"(r6), "r"(r3) : "r0", "memory");
}
static void sys_exit(int code) {
    register long r4 __asm__("r4") = code;
    register long r3 __asm__("r3") = 1;
    __asm__ volatile ("trapa #0x11\n\tnop\n\tnop\n\tnop\n\tnop\n\tnop" :: "r"(r4), "r"(r3) : "memory");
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

__attribute__((noinline)) void run_mul(p521_fe *r, const p521_fe *a, const p521_fe *b) {
    mark_start();
    p521_fe_impl_mul(r, a, b);
    mark_end();
}
__attribute__((noinline)) void run_sqr(p521_fe *r, const p521_fe *a) {
    mark_start();
    p521_fe_impl_sqr(r, a);
    mark_end();
}
__attribute__((noinline)) void run_cmov(p521_fe *r, const p521_fe *a, int flag) {
    mark_start();
    p521_fe_impl_cmov(r, a, flag);
    mark_end();
}
'''


def gen_fe(tag, idx):
    h = hashlib.sha512(f"{tag}_{idx}".encode()).digest() + hashlib.sha512(f"{tag}2_{idx}".encode()).digest()[:2]
    v = (int.from_bytes(h, "big") % (P_MOD - 1)) + 1
    return v, v.to_bytes(66, "big")


def fmt_c_array(name, arr):
    rows = [", ".join(f"0x{x:02x}" for x in b) for _, b in arr]
    return f"static const unsigned char {name}[{len(arr)}][66] = {{\n  " + ",\n  ".join("{" + r + "}" for r in rows) + "\n};\n"


def run_build(repo, arch_flag, opt, fe_a, fe_b):
    p521 = os.path.join(repo, "p521")
    harness_c = RUNTIME_C + fmt_c_array("FE_A", fe_a) + fmt_c_array("FE_B", fe_b) + r'''
void start(void) {
    static unsigned char outbuf[62 * 66];
    int oi = 0;
    p521_fe a, b, r;
    for (int i = 0; i < 30; i++) {
        p521_fe_set_bytes_mod(&a, FE_A[i]);
        p521_fe_set_bytes_mod(&b, FE_B[i]);
        run_mul(&r, &a, &b);
        p521_fe_normalize(&r);
        p521_fe_get_bytes(outbuf + oi * 66, &r);
        oi++;
    }
    /* repeat index 0 for jitter check */
    { p521_fe_set_bytes_mod(&a, FE_A[0]); p521_fe_set_bytes_mod(&b, FE_B[0]); run_mul(&r, &a, &b); }
    /* small/zero input mul */
    { p521_fe_set_int(&a, 0); p521_fe_set_bytes_mod(&b, FE_B[0]); run_mul(&r, &a, &b); }

    for (int i = 0; i < 30; i++) {
        p521_fe_set_bytes_mod(&a, FE_A[i]);
        run_sqr(&r, &a);
        p521_fe_normalize(&r);
        p521_fe_get_bytes(outbuf + oi * 66, &r);
        oi++;
    }
    { p521_fe_set_bytes_mod(&a, FE_A[0]); run_sqr(&r, &a); }
    { p521_fe_set_int(&a, 0); run_sqr(&r, &a); }

    for (int i = 0; i < 30; i++) {
        p521_fe_set_bytes_mod(&r, FE_A[i]);
        p521_fe_set_bytes_mod(&a, FE_B[i]);
        run_cmov(&r, &a, i & 1);
    }

    sys_write(1, outbuf, (size_t)oi * 66);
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
        ldfile = os.path.join(td, "l.ld")
        with open(ldfile, "w") as f:
            f.write(LD_SCRIPT)
        elf = os.path.join(td, "test.elf")
        lg = subprocess.check_output(["sh-elf-gcc-13", arch_flag, "-ml", "-print-libgcc-file-name"], text=True).strip()
        cmd = [
            "sh-elf-gcc-13", arch_flag, "-ml", opt, "-ffunction-sections", "-fdata-sections",
            "-DSECP256K1_WIDEMUL_INT64", "-ffreestanding", "-nostdinc",
            f"-I{inc}", f"-I{p521}", f"-I{p521}/src", f"-I{repo}/src",
            "-nostdlib", "-Wl,--gc-sections", f"-Wl,-T{ldfile},-z,max-page-size=0x1000",
            cfile, lg, "-o", elf,
        ]
        subprocess.run(cmd, check=True)
        dis = subprocess.check_output(["sh-elf-objdump", "-d", elf], text=True)
        pc_list, pc_to_idx, syms = [], {}, {}
        has_muldi3, has_mulsi3 = False, False
        for line in dis.splitlines():
            ms = re.match(r'^([0-9a-f]+) <([^>]+)>:', line)
            if ms:
                fn = ms.group(2)
                syms[fn] = int(ms.group(1), 16)
                if fn == "___muldi3":
                    has_muldi3 = True
                if fn == "___mulsi3":
                    has_mulsi3 = True
                continue
            mi = re.match(r'^\s*([0-9a-f]+):\s+(?:[0-9a-f]{2}\s+){2}\s*(.*)$', line)
            if mi:
                pc = int(mi.group(1), 16)
                ins = mi.group(2).strip()
                if ins.startswith(".word"):
                    continue
                pc_to_idx[pc] = len(pc_list)
                pc_list.append((pc, ins))
        # On SuperH, branches/jumps: bf, bt (no delay slot), bf/s, bt/s, bra, bsr, jmp, jsr, rts (1 delay slot), trapa (no delay)
        delay_re = re.compile(r'^(bf/s|bt/s|bra|braf|bsr|bsrf|jmp|jsr|rts|rte)\b')
        nodelay_re = re.compile(r'^(bf|bt|trapa)\b')
        block_insns = {}
        for idx, (pc, _) in enumerate(pc_list):
            j = idx
            while j < len(pc_list):
                op = pc_list[j][1]
                if delay_re.match(op):
                    end_idx = min(j + 1, len(pc_list) - 1)
                    block_insns[pc] = (end_idx - idx + 1, pc_list[end_idx][0])
                    break
                if nodelay_re.match(op):
                    block_insns[pc] = (j - idx + 1, pc_list[j][0])
                    break
                j += 1
            else:
                block_insns[pc] = (len(pc_list) - idx, pc_list[-1][0])

        ms_pc, me_pc = syms["_mark_start"], syms["_mark_end"]
        p = subprocess.Popen(["qemu-sh4", "-d", "exec,nochain", elf], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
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
            got_m = int.from_bytes(stdout_data[i * 66:(i + 1) * 66], "big")
            got_s = int.from_bytes(stdout_data[(30 + i) * 66:(31 + i) * 66], "big")
            assert got_m == (fe_a[i][0] * fe_b[i][0]) % P_MOD, f"mul mismatch {i}"
            assert got_s == (fe_a[i][0] * fe_a[i][0]) % P_MOD, f"sqr mismatch {i}"

        mul30, mul_rep, mul_z = counts[0:30], counts[30], counts[31]
        sqr30, sqr_rep, sqr_z = counts[32:62], counts[62], counts[63]
        cmov30 = counts[64:94]
        assert mul_rep == mul30[0] and sqr_rep == sqr30[0]
        print(f"sh-elf {arch_flag} {opt:3s} muldi3={int(has_muldi3)} mulsi3={int(has_mulsi3)} | MUL={min(mul30)}..{max(mul30)} (sp={max(mul30)-min(mul30)}, u={len(set(mul30))}/30, z={mul_z}) | SQR={min(sqr30)}..{max(sqr30)} (sp={max(sqr30)-min(sqr30)}, u={len(set(sqr30))}/30, z={sqr_z}) | CMOV={min(cmov30)}..{max(cmov30)} (sp={max(cmov30)-min(cmov30)})")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    args = ap.parse_args()
    fe_a = [gen_fe("sh1_a", i) for i in range(30)]
    fe_b = [gen_fe("sh1_b", i) for i in range(30)]
    for arch, opt in [("-m1", "-O1"), ("-m1", "-O2"), ("-m1", "-O3"), ("-m1", "-Os"), ("-m2", "-O2")]:
        run_build(args.repo, arch, opt, fe_a, fe_b)


if __name__ == "__main__":
    main()
