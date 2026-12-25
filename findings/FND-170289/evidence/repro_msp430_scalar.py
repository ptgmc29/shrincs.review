#!/usr/bin/env python3
"""Deterministic clean-room reproducer for FND-170289.

Compiles unmodified rbitcoin-org/libsecp521r1 (commit 5576d1da62415864b2046e0e208ad63f89d95258)
p521/src/scalar_impl.h for 16-bit MSP430 using Clang (--target=msp430-unknown-none-elf)
across -O1, -O2, -O3, -Os, -O2 -mhwmult=f5series, and -Os -mhwmult=f5series, links each
binary with ld.lld against strictly constant-time branchless MSP430 assembly multiply
helpers (__mspabi_mpyll, __mspabi_mpyll_f5hw, __mspabi_mpyi), and executes 100 random
P-521 scalar pairs (seed 20261222) on mspdebug sim with Timer_A cycle/instruction counting.

Usage:
    python3 repro_msp430_scalar.py --libsecp521r1 /path/to/libsecp521r1
"""

import argparse
import os
import random
import shutil
import struct
import subprocess
import sys
import tempfile

P521_N = (1 << 521) - 0x5ae79787c40d069948033feb708f65a2fc44a36477663b851449048e16ec79bf7
P521_NC = (1 << 521) - P521_N

LINKER_SCRIPT = """\
MEMORY {
  RAM (rwx) : ORIGIN = 0x0200, LENGTH = 0x2E00
  ROM (rx)  : ORIGIN = 0x3000, LENGTH = 0xCFE0
  VECT (r)  : ORIGIN = 0xFFE0, LENGTH = 0x0020
}
SECTIONS {
  .text : { *(.text*) *(.rodata*) } > ROM
  .data : { *(.data*) } > RAM
  .bss  : { *(.bss*) *(COMMON) } > RAM
  .vectors 0xFFFE : { SHORT(_start) } > VECT
}
"""

MPY_CT_ASM = """\
    .text
    .globl __mspabi_mpyll
    .globl __mspabi_mpyll_f5hw
    .globl __mspabi_mpyi
    .globl __mspabi_mpyi_f5hw

__mspabi_mpyi:
__mspabi_mpyi_f5hw:
    push r4
    push r5
    clr  r4
    mov  #16, r5
.Lmpyi_loop:
    rrc  r13
    subc r14, r14
    inv  r14
    and  r12, r14
    add  r14, r4
    rla  r12
    dec  r5
    jnz  .Lmpyi_loop
    mov  r4, r12
    pop  r5
    pop  r4
    ret

__mspabi_mpyll_f5hw:
    push r8
    push r9
    push r10
    push r11
    mov  10(r1), r8
    mov  12(r1), r9
    mov  14(r1), r10
    mov  16(r1), r11
    call #__mspabi_mpyll
    pop  r11
    pop  r10
    pop  r9
    pop  r8
    ret

__mspabi_mpyll:
    push r4
    push r5
    push r6
    push r7
    push r8
    push r9
    push r10
    sub  #24, r1
    mov  r12, 0(r1)
    mov  r13, 2(r1)
    mov  r14, 4(r1)
    mov  r15, 6(r1)
    mov  r8,  8(r1)
    mov  r9,  10(r1)
    mov  r10, 12(r1)
    mov  r11, 14(r1)
    clr  r4
    clr  r5
    clr  r6
    clr  r7
    mov  #64, r10
.Lmpyll_loop:
    clrc
    rrc  14(r1)
    rrc  12(r1)
    rrc  10(r1)
    rrc  8(r1)
    subc r11, r11
    inv  r11
    mov  0(r1), r12
    and  r11, r12
    mov  2(r1), r13
    and  r11, r13
    mov  4(r1), r14
    and  r11, r14
    mov  6(r1), r15
    and  r11, r15
    add  r12, r4
    addc r13, r5
    addc r14, r6
    addc r15, r7
    rla  0(r1)
    rlc  2(r1)
    rlc  4(r1)
    rlc  6(r1)
    dec  r10
    jnz  .Lmpyll_loop
    mov  r4, r12
    mov  r5, r13
    mov  r6, r14
    mov  r7, r15
    add  #24, r1
    pop  r10
    pop  r9
    pop  r8
    pop  r7
    pop  r6
    pop  r5
    pop  r4
    ret
"""

HARNESS_C = """\
#include <stdint.h>
#include <stddef.h>

#define TACTL (*(volatile uint16_t *)0x0160)
#define TAR   (*(volatile uint16_t *)0x0170)

void *memset(void *s, int c, size_t n) {
    unsigned char *p = (unsigned char *)s;
    while (n--) *p++ = (unsigned char)c;
    return s;
}
void *memcpy(void *dst, const void *src, size_t n) {
    unsigned char *d = (unsigned char *)dst;
    const unsigned char *s = (const unsigned char *)src;
    while (n--) *d++ = *s++;
    return dst;
}

#include "util.h"
#include "p521/src/curves/secp521r1.h"
#include "p521/src/scalar.h"
#include "p521/src/scalar_impl.h"
#include "test_inputs_100.h"

struct results_t {
    uint16_t magic;
    uint16_t num_cases;
    uint16_t cyc_add[NUM_CASES];
    uint16_t cyc_half[NUM_CASES];
    uint16_t cyc_neg[NUM_CASES];
    uint16_t cyc_mul[NUM_CASES];
    uint64_t check_add[9];
    uint64_t check_half[9];
    uint64_t check_neg[9];
    uint64_t check_mul[9];
};
volatile struct results_t g_res;

void run_bench(void);

void __attribute__((naked)) _start(void) {
    __asm__ volatile ("mov #0x2F00, r1\\n call #run_bench\\n halt_loop: jmp halt_loop\\n");
}

static void timer_reset(void) {
    TACTL = 0x0224;
}

void run_bench(void) {
    p521_scalar a, b, r;
    int i, j;
    uint16_t t0, t1;
    g_res.magic = 0xBEEF;
    g_res.num_cases = NUM_CASES;

    for (i = 0; i < NUM_CASES; i++) {
        for (j = 0; j < 9; j++) {
            a.d[j] = test_a[i][j];
            b.d[j] = test_b[i][j];
        }

        timer_reset();
        t0 = TAR; p521_scalar_add(&r, &a, &b); t1 = TAR;
        g_res.cyc_add[i] = (uint16_t)(t1 - t0);
        if (i == 0) for (j = 0; j < 9; j++) g_res.check_add[j] = r.d[j];

        timer_reset();
        t0 = TAR; p521_scalar_half(&r, &a); t1 = TAR;
        g_res.cyc_half[i] = (uint16_t)(t1 - t0);
        if (i == 0) for (j = 0; j < 9; j++) g_res.check_half[j] = r.d[j];

        timer_reset();
        t0 = TAR; p521_scalar_negate(&r, &a); t1 = TAR;
        g_res.cyc_neg[i] = (uint16_t)(t1 - t0);
        if (i == 0) for (j = 0; j < 9; j++) g_res.check_neg[j] = r.d[j];

        timer_reset();
        t0 = TAR; p521_scalar_mul(&r, &a, &b); t1 = TAR;
        g_res.cyc_mul[i] = (uint16_t)(t1 - t0);
        if (i == 0) for (j = 0; j < 9; j++) g_res.check_mul[j] = r.d[j];
    }
    g_res.magic = 0xCAFE;
}
"""

SHIM_HEADERS = {
    "stdlib.h": "#include <stddef.h>\nvoid abort(void);\nvoid *malloc(size_t);\nvoid free(void *);\n",
    "stdio.h": "int fprintf(void *, const char *, ...);\nint printf(const char *, ...);\nextern void *stderr;\n",
    "string.h": "#include <stddef.h>\nvoid *memset(void *, int, size_t);\nvoid *memcpy(void *, const void *, size_t);\nint memcmp(const void *, const void *, size_t);\n",
    "limits.h": "#define CHAR_BIT 8\n#define INT_MAX 32767\n#define INT_MIN (-32767-1)\n#define UINT_MAX 65535U\n#define LONG_MAX 2147483647L\n#define ULONG_MAX 4294967295UL\n",
}


def to_limbs(x):
    return [(x >> (64 * i)) & ((1 << 64) - 1) for i in range(9)]


def from_limbs(ws):
    v = 0
    for i, w in enumerate(ws):
        v |= w << (64 * i)
    return v


def parse_ihex(path, length):
    mem = {}
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line.startswith(":"):
                continue
            cnt = int(line[1:3], 16)
            addr = int(line[3:7], 16)
            rtype = int(line[7:9], 16)
            if rtype == 0:
                for k in range(cnt):
                    mem[addr + k] = int(line[9 + 2 * k : 11 + 2 * k], 16)
    base = min(mem)
    return bytes(mem.get(base + i, 0) for i in range(length))


def sym_addr(elf_path, sym):
    out = subprocess.check_output(["llvm-nm", elf_path], text=True)
    for line in out.splitlines():
        parts = line.split()
        if len(parts) == 3 and parts[2] == sym:
            return "0x" + parts[0]
    raise RuntimeError(f"Symbol {sym} not found in {elf_path}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--libsecp521r1", required=True, help="Path to unmodified libsecp521r1 at commit 5576d1da")
    args = ap.parse_args()
    repo = os.path.abspath(args.libsecp521r1)

    for tool in ("clang", "ld.lld", "llvm-nm", "mspdebug"):
        if not shutil.which(tool):
            sys.exit(f"Missing required tool: {tool}")

    res_inc = subprocess.check_output(["clang", "-print-resource-dir"], text=True).strip() + "/include"

    rng = random.Random(20261222)
    pairs = []
    for i in range(100):
        a = rng.randrange(1, P521_N)
        if i < 50:
            a &= ~1
            if a == 0:
                a = 2
        else:
            a |= 1
            if a >= P521_N:
                a -= 2
        b = rng.randrange(1, P521_N)
        pairs.append((a, b))

    ovs = [int(a + b >= P521_N) for a, b in pairs]
    h1_nz = []
    for a, b in pairs:
        prod = a * b
        m1 = (prod & ((1 << 521) - 1)) + (prod >> 521) * P521_NC
        h1_nz.append(int(((m1 >> 521) >> 256) != 0))

    a0, b0 = pairs[0]
    exp_add = (a0 + b0) % P521_N
    exp_half = (a0 // 2) if (a0 % 2 == 0) else ((a0 + P521_N) // 2)
    exp_neg = (P521_N - a0) % P521_N
    exp_mul = (a0 * b0) % P521_N

    with tempfile.TemporaryDirectory(prefix="fnd170289_") as work:
        shim = os.path.join(work, "shim")
        os.makedirs(shim)
        for name, content in SHIM_HEADERS.items():
            with open(os.path.join(shim, name), "w") as f:
                f.write(content)

        with open(os.path.join(work, "test_inputs_100.h"), "w") as f:
            f.write("#define NUM_CASES 100\n")
            f.write("static const uint64_t test_a[NUM_CASES][9] = {\n")
            for a, _ in pairs:
                f.write("  { " + ", ".join(f"0x{w:016x}ULL" for w in to_limbs(a)) + " },\n")
            f.write("};\nstatic const uint64_t test_b[NUM_CASES][9] = {\n")
            for _, b in pairs:
                f.write("  { " + ", ".join(f"0x{w:016x}ULL" for w in to_limbs(b)) + " },\n")
            f.write("};\n")

        ld_path = os.path.join(work, "msp430.ld")
        with open(ld_path, "w") as f:
            f.write(LINKER_SCRIPT)
        asm_path = os.path.join(work, "mpy_ct.S")
        with open(asm_path, "w") as f:
            f.write(MPY_CT_ASM)
        c_path = os.path.join(work, "harness.c")
        with open(c_path, "w") as f:
            f.write(HARNESS_C)

        mpy_o = os.path.join(work, "mpy_ct.o")
        subprocess.check_call(["clang", "--target=msp430-unknown-none-elf", "-c", asm_path, "-o", mpy_o])

        configs = [
            ("O1", ["-O1"]),
            ("O2", ["-O2"]),
            ("O3", ["-O3"]),
            ("Os", ["-Os"]),
            ("O2_f5hw", ["-O2", "-mhwmult=f5series"]),
            ("Os_f5hw", ["-Os", "-mhwmult=f5series"]),
        ]
        for tag, flags in configs:
            obj = os.path.join(work, f"h_{tag}.o")
            elf = os.path.join(work, f"h_{tag}.elf")
            hex_out = os.path.join(work, f"res_{tag}.hex")
            subprocess.check_call(
                [
                    "clang",
                    "--target=msp430-unknown-none-elf",
                    *flags,
                    "-std=c89",
                    "-pedantic",
                    "-Wno-long-long",
                    "-Wno-unused-function",
                    "-ffreestanding",
                    "-nostdinc",
                    "-isystem",
                    res_inc,
                    f"-I{shim}",
                    f"-I{repo}/include",
                    f"-I{repo}/src",
                    f"-I{repo}",
                    f"-I{repo}/p521/include",
                    f"-I{repo}/p521/src",
                    f"-I{work}",
                    "-c",
                    c_path,
                    "-o",
                    obj,
                ]
            )
            subprocess.check_call(["ld.lld", "-T", ld_path, obj, mpy_o, "-o", elf])
            halt = sym_addr(elf, "halt_loop")
            gres = sym_addr(elf, "g_res")
            subprocess.check_call(
                [
                    "mspdebug",
                    "sim",
                    "simio add timer ta",
                    f"prog {elf}",
                    f"setbreak {halt}",
                    "run",
                    f"hexout {gres} 1100 {hex_out}",
                ],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            raw = parse_ihex(hex_out, 1100)
            magic, _ = struct.unpack_from("<HH", raw, 0)
            cyc_add = struct.unpack_from("<100H", raw, 4)
            cyc_half = struct.unpack_from("<100H", raw, 204)
            cyc_neg = struct.unpack_from("<100H", raw, 404)
            cyc_mul = struct.unpack_from("<100H", raw, 604)
            chk_add = from_limbs(struct.unpack_from("<9Q", raw, 804))
            chk_half = from_limbs(struct.unpack_from("<9Q", raw, 876))
            chk_neg = from_limbs(struct.unpack_from("<9Q", raw, 948))
            chk_mul = from_limbs(struct.unpack_from("<9Q", raw, 1020))
            assert magic == 0xCAFE
            assert chk_add == exp_add and chk_half == exp_half and chk_neg == exp_neg and chk_mul == exp_mul
            m0 = cyc_mul[0]
            md = [((x - m0 + 32768) % 65536) - 32768 for x in cyc_mul]
            add_ov0 = sorted(set(c for c, o in zip(cyc_add, ovs) if o == 0))
            add_ov1 = sorted(set(c for c, o in zip(cyc_add, ovs) if o == 1))
            mul_h0 = sorted(set(d for d, h in zip(md, h1_nz) if h == 0))
            mul_h1 = sorted(set(d for d, h in zip(md, h1_nz) if h == 1))
            print(
                f"[{tag:7s}] ok=4/4 | "
                f"add: spread={max(cyc_add)-min(cyc_add):2d} ov0={add_ov0} ov1={add_ov1} | "
                f"half: spread={max(cyc_half)-min(cyc_half):2d} even={sorted(set(cyc_half[:50]))} odd={sorted(set(cyc_half[50:]))} | "
                f"mul: spread={max(md)-min(md):2d} h1_4==0:{mul_h0} h1_4!=0:{mul_h1}"
            )


if __name__ == "__main__":
    main()
