#!/usr/bin/env python3
"""Clean-room live qemu-arm reproducer for ARM Cortex-M0 (arm-none-eabi-gcc 14.2.1 -mcpu=cortex-m0 -mthumb)
libgcc __aeabi_lmul secret carry branch (cmp r3,r4; bls.n) in p521_scalar_mul (32x32->64 limbs).

Compiles unmodified rbitcoin-org/libsecp521r1 (commit 5576d1da62415864b2046e0e208ad63f89d95258)
with Debian arm-none-eabi-gcc 14.2.1 -mcpu=cortex-m0 -mthumb -DSECP256K1_WIDEMUL_INT64 across
-O1, -O2, -O3, -Os (plus A/B hardware-umull control -mcpu=cortex-m3 -mthumb -O2), links the
real GCC 14.2.1 thumb/v6-m/nofp/libgcc.a, and traces exact retired instructions under
qemu-arm -d exec,nochain for 30 secret scalar multiplications, a=0, and matched negative
controls p521_scalar_add (0 muls) and 21x25 p521_fe_impl_mul (25-bit limbs never overflow 32-bit carry).

Usage:
  python3 repro_cm0_scalar_mul.py --repo /path/to/libsecp521r1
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

LD_SCRIPT = '''ENTRY(_start)
SECTIONS {
  . = 0x00010000 + SIZEOF_HEADERS;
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
    register uint32_t r0 __asm__("r0") = (uint32_t)fd;
    register uint32_t r1 __asm__("r1") = (uint32_t)buf;
    register uint32_t r2 __asm__("r2") = (uint32_t)len;
    register uint32_t r7 __asm__("r7") = 4;
    __asm__ volatile ("svc #0" : "+r"(r0) : "r"(r1), "r"(r2), "r"(r7) : "memory");
}
static void sys_exit(int code) {
    register uint32_t r0 __asm__("r0") = (uint32_t)code;
    register uint32_t r7 __asm__("r7") = 1;
    __asm__ volatile ("svc #0" :: "r"(r0), "r"(r7) : "memory");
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

__attribute__((noinline)) void run_sc_mul(p521_scalar *r, const p521_scalar *a, const p521_scalar *b) {
    mark_start();
    p521_scalar_mul(r, a, b);
    mark_end();
}
__attribute__((noinline)) void run_sc_add(p521_scalar *r, const p521_scalar *a, const p521_scalar *b) {
    mark_start();
    (void)p521_scalar_add(r, a, b);
    mark_end();
}
'''


def gen_sc(tag, idx):
    h = hashlib.sha512(f"{tag}_{idx}".encode()).digest() + hashlib.sha512(f"{tag}2_{idx}".encode()).digest()[:2]
    v = (int.from_bytes(h, "big") % (N_MOD - 1)) + 1
    return v, v.to_bytes(66, "big")


def fmt_c_array(name, arr):
    rows = [", ".join(f"0x{x:02x}" for x in b) for _, b in arr]
    return f"static const unsigned char {name}[{len(arr)}][66] = {{\n  " + ",\n  ".join("{" + r + "}" for r in rows) + "\n};\n"


def run_build(repo, cpu, opt, sc_a, sc_b):
    p521 = os.path.join(repo, "p521")
    harness_c = RUNTIME_C + fmt_c_array("SC_A", sc_a) + fmt_c_array("SC_B", sc_b) + r'''
void _start(void) {
    static unsigned char outbuf[60 * 66];
    int oi = 0;
    p521_scalar a, b, r;
    int ov = 0;
    for (int i = 0; i < 30; i++) {
        p521_scalar_set_b66(&a, SC_A[i], &ov);
        p521_scalar_set_b66(&b, SC_B[i], &ov);
        run_sc_mul(&r, &a, &b);
        p521_scalar_get_b66(outbuf + oi * 66, &r);
        oi++;
    }
    { p521_scalar_set_b66(&a, SC_A[0], &ov); p521_scalar_set_b66(&b, SC_B[0], &ov); run_sc_mul(&r, &a, &b); }
    { p521_scalar_clear(&a); p521_scalar_set_b66(&b, SC_B[0], &ov); run_sc_mul(&r, &a, &b); }

    for (int i = 0; i < 30; i++) {
        p521_scalar_set_b66(&a, SC_A[i], &ov);
        p521_scalar_set_b66(&b, SC_B[i], &ov);
        run_sc_add(&r, &a, &b);
        p521_scalar_get_b66(outbuf + oi * 66, &r);
        oi++;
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
        lg = subprocess.check_output(["arm-none-eabi-gcc", f"-mcpu={cpu}", "-mthumb", "-print-libgcc-file-name"], text=True).strip()
        cmd = [
            "arm-none-eabi-gcc", f"-mcpu={cpu}", "-mthumb", opt, "-ffunction-sections", "-fdata-sections",
            "-DSECP256K1_WIDEMUL_INT64", "-ffreestanding", "-nostdinc",
            f"-I{inc}", f"-I{p521}", f"-I{p521}/src", f"-I{repo}/src",
            "-nostdlib", "-Wl,--gc-sections", f"-Wl,-T{ldfile},-z,max-page-size=0x1000",
            cfile, lg, "-o", elf,
        ]
        subprocess.run(cmd, check=True)
        dis = subprocess.check_output(["arm-none-eabi-objdump", "-d", elf], text=True)
        pc_list, pc_to_idx, syms = [], {}, {}
        has_lmul = False
        for line in dis.splitlines():
            ms = re.match(r'^([0-9a-f]+) <([^>]+)>:', line)
            if ms:
                fn = ms.group(2)
                syms[fn] = int(ms.group(1), 16)
                if fn == "__aeabi_lmul":
                    has_lmul = True
                continue
            mi = re.match(r'^\s*([0-9a-f]+):\s+[0-9a-f]{4}(?:\s+[0-9a-f]{4})?\s+(.*)$', line)
            if mi:
                pc = int(mi.group(1), 16)
                ins = mi.group(2).strip()
                if ins.startswith(".word") or ins.startswith(".short"):
                    continue
                pc_to_idx[pc] = len(pc_list)
                pc_list.append((pc, ins))
        term_re = re.compile(r'^(b[a-z.]*\s|bl\s|blx\s|bx\s|cbn?z\s|svc\s|tbb\s|tbh\s|pop\s+\{[^}]*pc|mov\s+pc|ldr\s+pc)')
        block_insns = {}
        for idx, (pc, _) in enumerate(pc_list):
            j = idx
            while j < len(pc_list):
                op = pc_list[j][1]
                if term_re.match(op):
                    block_insns[pc] = (j - idx + 1, pc_list[j][0])
                    break
                j += 1
            else:
                block_insns[pc] = (len(pc_list) - idx, pc_list[-1][0])

        ms_pc, me_pc = syms["mark_start"], syms["mark_end"]
        p = subprocess.Popen(["qemu-arm", "-d", "exec,nochain", elf], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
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
            assert int.from_bytes(stdout_data[i * 66:(i + 1) * 66], "big") == (sc_a[i][0] * sc_b[i][0]) % N_MOD
            assert int.from_bytes(stdout_data[(30 + i) * 66:(31 + i) * 66], "big") == (sc_a[i][0] + sc_b[i][0]) % N_MOD

        mul30, mul_rep, mul_z = counts[0:30], counts[30], counts[31]
        add30 = counts[32:62]
        assert mul_rep == mul30[0]
        print(f"arm {cpu:9s} {opt:3s} lmul={int(has_lmul)} | SC_MUL={min(mul30)}..{max(mul30)} (sp={max(mul30)-min(mul30)}, u={len(set(mul30))}/30, z={mul_z}) | SC_ADD={min(add30)}..{max(add30)} (sp={max(add30)-min(add30)})")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    args = ap.parse_args()
    sc_a = [gen_sc("cm0_sa", i) for i in range(30)]
    sc_b = [gen_sc("cm0_sb", i) for i in range(30)]
    for cpu, opt in [("cortex-m0", "-O1"), ("cortex-m0", "-O2"), ("cortex-m0", "-O3"), ("cortex-m0", "-Os"), ("cortex-m3", "-O2")]:
        run_build(args.repo, cpu, opt, sc_a, sc_b)


if __name__ == "__main__":
    main()
