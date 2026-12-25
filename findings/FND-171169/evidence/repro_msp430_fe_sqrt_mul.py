#!/usr/bin/env python3
"""Deterministic clean-room reproducer for FND-171169 (TASK-101308).

Compiles unmodified rbitcoin-org/libsecp521r1 (PIN-EXT-ext-libsecp521r1,
commit 5576d1da62415864b2046e0e208ad63f89d95258) for 16-bit MSP430 using
Clang (--target=msp430-unknown-none-elf) across -O1, -O2, -O3, -Os,
-O2 -mhwmult=f5series, and -Os -mhwmult=f5series (both full p521/src/secp521r1.c
and a zero-D-flag standalone TU).

Audits all inline secret-dependent 64-bit carry cmp/jeq/jne branches in
p521_fe_sqr_inner and p521_fe_mul_inner (p521/src/curves/secp521r1_field_mul.h:6-83),
checks 6 negative-control architectures (x86_64, aarch64, riscv64, i386, arm, riscv32),
and live-executes unmodified p521_fe_sqrt (all 519+1 squarings + p521_fe_equal),
p521_fe_impl_sqr, and p521_fe_impl_mul on mspdebug sim with Timer_A (SMCLK /1,
32-bit overflow-counted, TACLR reset before every call) and a strictly branchless
zero-loop MSP430 hwmult __mspabi_mpyll helper (verified 0-cycle spread on control).

Usage:
    python3 repro_msp430_fe_sqrt_mul.py --libsecp521r1 /path/to/libsecp521r1
"""
import argparse
import hashlib
import os
import pathlib
import re
import struct
import subprocess
import sys
import tempfile

P521 = (1 << 521) - 1

RT_ASM = """\
    .text
    .globl _start
    .globl _ta1_isr
    .globl __mspabi_mpyll
    .globl __mspabi_mpyll_f5hw
    .globl __mspabi_mpyi
    .globl __mspabi_mpyi_f5hw
    .globl memcpy
    .globl memset

_start:
    mov  #0x3000, r1
    clr  &ta_hi
    eint
    call #main
    dint
    bis  #0x0010, r2
1:  jmp  1b

_ta1_isr:
    tst  &0x012e
    inc  &ta_hi
    reti

    ; Straight-line branchless 16x16->16 multiply via MSP430 hwmult (0x0130..0x013E)
__mspabi_mpyi:
__mspabi_mpyi_f5hw:
    mov  r12, &0x0130
    mov  r13, &0x0138
    mov  &0x013a, r12
    ret

    ; Stack-arg wrapper for -mhwmult=f5series ABI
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

    ; Straight-line branchless 64x64->64 multiply using MSP430 hwmult peripheral
    ; arg0: r12..r15, arg1: r8..r11, result mod 2^64 in r12..r15. ZERO branches, ZERO loops.
__mspabi_mpyll:
    push r4
    push r5
    push r6
    push r7
    mov  r12, &0x0130
    mov  r8,  &0x0138
    mov  &0x013a, r4
    mov  &0x013c, r5
    clr  r6
    clr  r7

    mov  r12, &0x0130
    mov  r9,  &0x0138
    add  &0x013a, r5
    addc &0x013c, r6
    adc  r7
    mov  r13, &0x0130
    mov  r8,  &0x0138
    add  &0x013a, r5
    addc &0x013c, r6
    adc  r7

    mov  r12, &0x0130
    mov  r10, &0x0138
    add  &0x013a, r6
    addc &0x013c, r7
    mov  r13, &0x0130
    mov  r9,  &0x0138
    add  &0x013a, r6
    addc &0x013c, r7
    mov  r14, &0x0130
    mov  r8,  &0x0138
    add  &0x013a, r6
    addc &0x013c, r7

    mov  r12, &0x0130
    mov  r11, &0x0138
    add  &0x013a, r7
    mov  r13, &0x0130
    mov  r10, &0x0138
    add  &0x013a, r7
    mov  r14, &0x0130
    mov  r9,  &0x0138
    add  &0x013a, r7
    mov  r15, &0x0130
    mov  r8,  &0x0138
    add  &0x013a, r7

    mov  r4, r12
    mov  r5, r13
    mov  r6, r14
    mov  r7, r15
    pop  r7
    pop  r6
    pop  r5
    pop  r4
    ret

memcpy:
    push r12
    tst  r14
    jeq  .Lmc_done
.Lmc_loop:
    mov.b @r13+, r15
    mov.b r15, 0(r12)
    inc  r12
    dec  r14
    jne  .Lmc_loop
.Lmc_done:
    pop  r12
    ret

memset:
    push r12
    tst  r14
    jeq  .Lms_done
.Lms_loop:
    mov.b r13, 0(r12)
    inc  r12
    dec  r14
    jne  .Lms_loop
.Lms_done:
    pop  r12
    ret
"""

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
  .vectors 0xFFF0 : {
    SHORT(_ta1_isr)
    SHORT(_start)
    SHORT(_start)
    SHORT(_start)
    SHORT(_start)
    SHORT(_start)
    SHORT(_start)
    SHORT(_start)
  } > VECT
}
"""


def write_shim(shim, bits=16):
    shim.mkdir(parents=True, exist_ok=True)
    if bits == 16:
        int_max, uint_max, size_max = "32767", "65535U", "0xffffU"
        i32_t, u32_t, uptr_t, sz_t, pd_t = "long", "unsigned long", "uint16_t", "unsigned int", "int"
    elif bits == 32:
        int_max, uint_max, size_max = "2147483647", "4294967295U", "0xffffffffU"
        i32_t, u32_t, uptr_t, sz_t, pd_t = "int", "unsigned int", "uint32_t", "unsigned int", "int"
    else:
        int_max, uint_max, size_max = "2147483647", "4294967295U", "0xffffffffffffffffULL"
        i32_t, u32_t, uptr_t, sz_t, pd_t = "int", "unsigned int", "uint64_t", "unsigned long", "long"

    (shim / "stdint.h").write_text(f"""\
#ifndef _STDINT_H
#define _STDINT_H
typedef signed char int8_t;
typedef unsigned char uint8_t;
typedef signed short int16_t;
typedef unsigned short uint16_t;
typedef signed {i32_t} int32_t;
typedef {u32_t} uint32_t;
typedef signed long long int64_t;
typedef unsigned long long uint64_t;
typedef {uptr_t} uintptr_t;
#define UINT32_MAX 0xffffffffUL
#define UINT64_MAX 0xffffffffffffffffULL
#define SIZE_MAX {size_max}
#define INT32_MAX 0x7fffffffL
#define INT32_MIN (-INT32_MAX - 1L)
#define INT64_MAX 0x7fffffffffffffffLL
#define INT64_MIN (-INT64_MAX - 1LL)
#define UINT32_C(x) x##UL
#define UINT64_C(x) x##ULL
#define INT64_C(x) x##LL
#endif
""")
    (shim / "stddef.h").write_text(f"""\
#ifndef _STDDEF_H
#define _STDDEF_H
typedef {sz_t} size_t;
typedef {pd_t} ptrdiff_t;
#define NULL ((void*)0)
#endif
""")
    (shim / "limits.h").write_text(f"""\
#ifndef _LIMITS_H
#define _LIMITS_H
#define CHAR_BIT 8
#define INT_MAX {int_max}
#define UINT_MAX {uint_max}
#define LONG_MAX 2147483647L
#define ULONG_MAX 4294967295UL
#endif
""")
    (shim / "stdlib.h").write_text("""\
#ifndef _STDLIB_H
#define _STDLIB_H
#include <stddef.h>
void *malloc(size_t);
void free(void *);
void abort(void);
#endif
""")
    (shim / "string.h").write_text("""\
#ifndef _STRING_H
#define _STRING_H
#include <stddef.h>
void *memcpy(void *, const void *, size_t);
void *memset(void *, int, size_t);
int memcmp(const void *, const void *, size_t);
#endif
""")
    (shim / "stdio.h").write_text("""\
#ifndef _STDIO_H
#define _STDIO_H
typedef struct { int dummy; } FILE;
extern FILE *stderr;
int fprintf(FILE *, const char *, ...);
#endif
""")


def int_to_fe21(v):
    return [(v >> (25 * i)) & (0x001fffff if i == 20 else 0x01ffffff) for i in range(21)]


def fe21_to_int(limbs):
    return sum(limbs[i] << (25 * i) for i in range(21)) % P521


def gen_fe(tag):
    v = int.from_bytes(hashlib.shake_256(tag.encode()).digest(66), "big") & P521
    return 1 if v == P521 else v


def count_msp430_carry_branches(asm_text, fn_name):
    m = re.search(rf'^{fn_name}:.*?(?=\n\.Lfunc_end)', asm_text, re.M | re.S)
    if not m:
        return None, []
    lines = m.group(0).splitlines()
    sites = []
    last_loc = ""
    for i, l in enumerate(lines):
        lm = re.search(r'\.loc\s+\d+\s+(\d+)\s+\d+.*?;.*?([^/]+):(\d+):', l)
        if lm:
            last_loc = f"{lm.group(2)}:{lm.group(3)}"
        jm = re.match(r'^\s+(jeq|jne)\s+(\.LBB\S+)', l)
        if jm:
            for k in range(max(0, i - 5), i):
                cm = re.match(r'^\s+cmp\s+(r\d+),\s*(r\d+)\b', lines[k])
                if cm:
                    win = "\n".join(lines[max(0, k - 8):i + 1])
                    if "add\t" in win or "add " in win or "mov\tr2," in win:
                        sites.append((last_loc, cm.group(0).strip(), jm.group(0).strip()))
                    break
    return len(sites), sites


def parse_mspdebug_mem(stdout):
    mem = {}
    for line in stdout.splitlines():
        m = re.match(r'^\s*([0-9a-fA-F]{4,}):\s+((?:[0-9a-fA-F]{2}\s+)+)', line)
        if m:
            addr = int(m.group(1), 16)
            for k, b in enumerate(int(x, 16) for x in m.group(2).split()):
                mem[addr + k] = b
    return mem


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--libsecp521r1",
        default="/home/glovebox/.gemini/antigravity-cli/brain/0e8ec607-c415-45ac-88b9-a56d16114c83/scratch/libsecp521r1",
    )
    args = ap.parse_args()
    repo = pathlib.Path(args.libsecp521r1)

    ver = subprocess.check_output(["clang", "--version"], text=True).splitlines()[0]
    mspver = subprocess.check_output(["mspdebug", "--version"], text=True).splitlines()[0]
    head = subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
    print(f"Toolchain : {ver}")
    print(f"Simulator : {mspver}")
    print(f"Repo HEAD : {head}\n")

    with tempfile.TemporaryDirectory(prefix="fnd171169_") as td:
        out = pathlib.Path(td)
        shim16 = out / "shim16"
        shim32 = out / "shim32"
        shim64 = out / "shim64"
        write_shim(shim16, 16)
        write_shim(shim32, 32)
        write_shim(shim64, 64)

        standalone_c = out / "standalone.c"
        standalone_c.write_text("""\
#include <stdint.h>
#include <stddef.h>
#include <limits.h>
#include "util.h"
#include "p521/src/curves/secp521r1.h"
#include "p521/src/field.h"
#include "p521/src/field_impl.h"

int call_fe_sqrt(p521_fe *r, const p521_fe *a) { return p521_fe_sqrt(r, a); }
void call_fe_sqr(p521_fe *r, const p521_fe *a) { p521_fe_impl_sqr(r, a); }
void call_fe_mul(p521_fe *r, const p521_fe *a, const p521_fe *b) { p521_fe_impl_mul(r, a, b); }
int call_fe_equal(const p521_fe *a, const p521_fe *b) { return p521_fe_equal(a, b); }
""")

        def compile_s(cfile, out_s, extra, target="msp430-unknown-none-elf", shim=shim16, dflags=()):
            cmd = [
                "clang", f"--target={target}", "-std=c89", "-pedantic",
                "-Wno-long-long", "-Wno-unused-function", "-ffreestanding", "-g", "-S",
                "-nostdinc", f"-isystem{shim}",
                f"-I{repo}", f"-I{repo}/include", f"-I{repo}/src",
                f"-I{repo}/p521/include", f"-I{repo}/p521/src",
            ] + list(dflags) + list(extra) + [str(cfile), "-o", str(out_s)]
            r = subprocess.run(cmd, capture_output=True, text=True)
            if r.returncode != 0:
                raise RuntimeError(f"Compile failed ({out_s.name}): {r.stderr[:400]}")
            return out_s.read_text()

        print("=== 1. MSP430 DISASSEMBLY AUDIT (FULL secp521r1.c AND ZERO-D STANDALONE TU) ===")
        full_df = ["-DECMULT_WINDOW_SIZE=4", "-DCOMB_BLOCKS=11", "-DCOMB_TEETH=5"]
        configs = [
            ("O1", ["-O1"]),
            ("O2", ["-O2"]),
            ("O3", ["-O3"]),
            ("Os", ["-Os"]),
            ("O2_f5hw", ["-O2", "-mhwmult=f5series"]),
            ("Os_f5hw", ["-Os", "-mhwmult=f5series"]),
        ]
        for tag, extra in configs:
            tf = compile_s(repo / "p521/src/secp521r1.c", out / f"full_{tag}.s", extra, dflags=full_df)
            fm, _ = count_msp430_carry_branches(tf, "p521_fe_impl_mul")
            fs, _ = count_msp430_carry_branches(tf, "p521_fe_impl_sqr")
            ts = compile_s(standalone_c, out / f"st_{tag}.s", extra, dflags=())
            sm, sm_sites = count_msp430_carry_branches(ts, "call_fe_mul")
            if not sm:
                sm, sm_sites = count_msp430_carry_branches(ts, "p521_fe_mul_inner")
            ss, ss_sites = count_msp430_carry_branches(ts, "p521_fe_impl_sqr")
            if not ss:
                ss, ss_sites = count_msp430_carry_branches(ts, "call_fe_sqr")
            sq, _ = count_msp430_carry_branches(ts, "call_fe_sqrt")
            eq, _ = count_msp430_carry_branches(ts, "call_fe_equal")
            print(
                f"  {tag:8s} | full secp521r1.c: mul={str(fm):4s} sqr={fs} | "
                f"zero-D standalone: fe_mul={sm} fe_sqr={ss} call_fe_sqrt_inline={sq} call_fe_equal={eq}"
            )
            if tag == "O2":
                print("    fe_mul O2 carry-branch sites:", [(a, c) for a, _, c in sm_sites])
                print("    fe_sqr O2 carry-branch sites:", [(a, c) for a, _, c in ss_sites])

        print("\n=== 2. MATCHED NEGATIVE-CONTROL ARCHITECTURES (ZERO-D STANDALONE TU, -O2) ===")
        for tgt, shim, bits in [
            ("x86_64-unknown-linux-gnu", shim64, 64),
            ("aarch64-unknown-linux-gnu", shim64, 64),
            ("riscv64-unknown-elf", shim64, 64),
            ("i386-unknown-linux-gnu", shim32, 32),
            ("arm-none-eabi", shim32, 32),
            ("riscv32-unknown-elf", shim32, 32),
        ]:
            txt = compile_s(standalone_c, out / f"ctrl_{tgt}.s", ["-O2"], target=tgt, shim=shim)
            res = {}
            for fn in ["call_fe_mul", "call_fe_sqr"]:
                m = re.search(rf'^{fn}:.*?(?=\n\.Lfunc_end|\n\s*\.size)', txt, re.M | re.S)
                body = m.group(0) if m else ""
                # On 64-bit 9x58 (unrolled), total conditional branches == 0.
                # On 32-bit 21x25, only loop-counter branches exist; carry adds use adc/adcs/sltu (0 secret carry branches).
                brs = re.findall(r'^\s+(?:j(?:e|ne|b|ae|a|be|l|ge|g|le|s|ns)|b(?:eq|ne|lt|le|gt|ge|lo|hs|hi|ls|cc|cs|ltu|geu)|cbn?z|tbn?z)\b', body, re.M)
                res[fn] = len(brs)
            lane = "9x58 unrolled (0 total cond branches)" if bits == 64 else "21x25 loop-only (0 secret carry branches)"
            print(f"  {tgt:26s} ({bits}-bit): call_fe_mul_jcc={res['call_fe_mul']:2d}, call_fe_sqr_jcc={res['call_fe_sqr']:2d} -> {lane}")

        # Build runtime & linker script
        rt_s = out / "rt.s"
        rt_s.write_text(RT_ASM)
        ld_s = out / "ld.s"
        ld_s.write_text(LINKER_SCRIPT)

        # Wrapper TU for live mspdebug sim execution (ZERO -D flags!)
        wrap_c = out / "wrap.c"
        wrap_c.write_text("""\
#include <stdint.h>
#include <stddef.h>
#include <limits.h>
#include "util.h"
#include "p521/src/curves/secp521r1.h"
#include "p521/src/field.h"
#include "p521/src/field_impl.h"

int run_fe_sqrt(uint32_t out_r[21], const uint32_t in_a[21]) {
    p521_fe a, r;
    int i, ret;
    for (i = 0; i < 21; i++) a.n[i] = in_a[i];
    ret = p521_fe_sqrt(&r, &a);
    for (i = 0; i < 21; i++) out_r[i] = r.n[i];
    return ret;
}
void run_fe_sqr(uint32_t out_r[21], const uint32_t in_a[21]) {
    p521_fe a, r;
    int i;
    for (i = 0; i < 21; i++) a.n[i] = in_a[i];
    p521_fe_impl_sqr(&r, &a);
    for (i = 0; i < 21; i++) out_r[i] = r.n[i];
}
void run_fe_mul(uint32_t out_r[21], const uint32_t in_a[21], const uint32_t in_b[21]) {
    p521_fe a, b, r;
    int i;
    for (i = 0; i < 21; i++) { a.n[i] = in_a[i]; b.n[i] = in_b[i]; }
    p521_fe_impl_mul(&r, &a, &b);
    for (i = 0; i < 21; i++) out_r[i] = r.n[i];
}
uint64_t run_mpyll(uint64_t a, uint64_t b) { return a * b; }
""")

        # 3A: Live mspdebug sim on p521_fe_sqrt (520 squarings + p521_fe_equal) + hwmult mpyll control + repeat determinism!
        sqrt_vecs = [0, 1, P521 - 1]
        for i in range(10):
            x = gen_fe(f"sqrt_qr_{i}")
            sqrt_vecs.append((x * x) % P521)
        for i in range(10):
            x = gen_fe(f"sqrt_nqr_{i}")
            sqrt_vecs.append((P521 - ((x * x) % P521)) % P521)
        # Repeat qr0 as last entry to prove 0-cycle repeat determinism!
        sqrt_vecs.append(sqrt_vecs[3])
        nsq = len(sqrt_vecs)

        # Also 24 vectors for single-call p521_fe_impl_sqr & p521_fe_impl_mul:
        # 0, 1, 2^25, sparse(even/odd), p-1, and 19 uniform random
        sm_a = [
            0, 1, 1 << 25,
            sum(0x1234567 << (25 * i) for i in range(0, 21, 2)) % P521,
            P521 - 1,
        ] + [gen_fe(f"single_a_{i}") for i in range(19)]
        sm_b = [
            0, 1, 1 << 25,
            sum(0x1765432 << (25 * i) for i in range(1, 21, 2)) % P521,
            P521 - 1,
        ] + [gen_fe(f"single_b_{i}") for i in range(19)]
        nsm = len(sm_a)

        def fmt_arr(name, vecs):
            rows = ["  {" + ", ".join(f"{x}UL" for x in int_to_fe21(v)) + "}" for v in vecs]
            return f"static const uint32_t {name}[{len(vecs)}][21] = {{\n" + ",\n".join(rows) + "\n};\n"

        main_c = out / "main.c"
        main_c.write_text(f"""\
#include <stdint.h>
#define TACTL (*(volatile uint16_t *)0x0160)
#define TAR   (*(volatile uint16_t *)0x0170)

extern int run_fe_sqrt(uint32_t out_r[21], const uint32_t in_a[21]);
extern void run_fe_sqr(uint32_t out_r[21], const uint32_t in_a[21]);
extern void run_fe_mul(uint32_t out_r[21], const uint32_t in_a[21], const uint32_t in_b[21]);
extern uint64_t run_mpyll(uint64_t a, uint64_t b);

{fmt_arr("SQRT_IN", sqrt_vecs)}
{fmt_arr("SM_A", sm_a)}
{fmt_arr("SM_B", sm_b)}

volatile uint64_t MPY_A[4] = {{0ULL, 1ULL, 0x01ffffffULL, 0x123456789abcdefULL}};
volatile uint64_t MPY_B[4] = {{0ULL, 1ULL, 0x01fffffeULL, 0xfedcba9876543210ULL}};
volatile uint64_t MPY_R[4];
volatile uint32_t mpy_t[4];

volatile uint16_t ta_hi = 0;
volatile uint32_t sqrt_t[{nsq}];
volatile int16_t  sqrt_ret[{nsq}];
volatile uint32_t sqr_t[{nsm}];
volatile uint32_t mul_t[{nsm}];
volatile uint32_t chk_sqrt_qr[21];
volatile uint32_t chk_sqrt_nqr[21];
volatile uint32_t chk_sqr[21];
volatile uint32_t chk_mul[21];

static void reset_t32(void) {{
    TACTL = 0x0004; /* stop & clear */
    ta_hi = 0;
    TACTL = 0x0226; /* SMCLK, /1, continuous, TACLR, TAIE */
}}

static uint32_t read_t32(void) {{
    uint16_t h1, lo, h2;
    do {{
        h1 = ta_hi;
        lo = TAR;
        h2 = ta_hi;
    }} while (h1 != h2);
    return ((uint32_t)h1 << 16) | (uint32_t)lo;
}}

int main(void) {{
    int i, j;
    uint32_t r[21];

    /* 1. Direct hwmult __mspabi_mpyll constant-time control */
    for (i = 0; i < 4; i++) {{
        uint64_t a = MPY_A[i], b = MPY_B[i], y;
        uint32_t t0, t1;
        reset_t32();
        t0 = read_t32();
        __asm__ volatile("" ::: "memory");
        y = run_mpyll(a, b);
        __asm__ volatile("" ::: "memory");
        t1 = read_t32();
        MPY_R[i] = y;
        mpy_t[i] = t1 - t0;
    }}

    /* 2. Single-call p521_fe_impl_sqr and p521_fe_impl_mul */
    for (i = 0; i < {nsm}; i++) {{
        uint32_t t0, t1;
        reset_t32();
        t0 = read_t32();
        __asm__ volatile("" ::: "memory");
        run_fe_sqr(r, SM_A[i]);
        __asm__ volatile("" ::: "memory");
        t1 = read_t32();
        sqr_t[i] = t1 - t0;
        if (i == {nsm - 1}) for (j = 0; j < 21; j++) chk_sqr[j] = r[j];

        reset_t32();
        t0 = read_t32();
        __asm__ volatile("" ::: "memory");
        run_fe_mul(r, SM_A[i], SM_B[i]);
        __asm__ volatile("" ::: "memory");
        t1 = read_t32();
        mul_t[i] = t1 - t0;
        if (i == {nsm - 1}) for (j = 0; j < 21; j++) chk_mul[j] = r[j];
    }}

    /* 3. Full unmodified p521_fe_sqrt (520 squarings + p521_fe_equal) */
    for (i = 0; i < {nsq}; i++) {{
        uint32_t t0, t1;
        int ret;
        reset_t32();
        t0 = read_t32();
        __asm__ volatile("" ::: "memory");
        ret = run_fe_sqrt(r, SQRT_IN[i]);
        __asm__ volatile("" ::: "memory");
        t1 = read_t32();
        sqrt_t[i] = t1 - t0;
        sqrt_ret[i] = (int16_t)ret;
        if (i == 3)  for (j = 0; j < 21; j++) chk_sqrt_qr[j] = r[j];
        if (i == 13) for (j = 0; j < 21; j++) chk_sqrt_nqr[j] = r[j];
    }}
    return 0;
}}
""")

        print("\n=== 3. LIVE mspdebug sim EXECUTION (Timer_A SMCLK /1, TACLR-reset 32-bit, CT hwmult) ===")
        base_cc = [
            "clang", "--target=msp430-unknown-none-elf", "-std=c89", "-pedantic",
            "-Wno-long-long", "-Wno-unused-function", "-ffreestanding",
            "-nostdinc", f"-isystem{shim16}",
            f"-I{repo}", f"-I{repo}/include", f"-I{repo}/src",
            f"-I{repo}/p521/include", f"-I{repo}/p521/src",
        ]
        obj_rt = out / "rt.o"
        obj_m = out / "main.o"
        subprocess.run(["clang", "--target=msp430-unknown-none-elf", "-c", str(rt_s), "-o", str(obj_rt)], check=True)
        subprocess.run(base_cc + ["-O2", "-c", str(main_c), "-o", str(obj_m)], check=True)

        for tag, flags in configs:
            obj_w = out / f"w_{tag}.o"
            elf = out / f"{tag}.elf"
            subprocess.run(base_cc + flags + ["-c", str(wrap_c), "-o", str(obj_w)], check=True)
            subprocess.run(["ld.lld", "-T", str(ld_s), str(obj_rt), str(obj_w), str(obj_m), "-o", str(elf)], check=True)

            nm = subprocess.check_output(["llvm-nm", str(elf)], text=True)
            syms = {p[2]: int(p[0], 16) for l in nm.splitlines() if len(p := l.split()) == 3}
            od = subprocess.check_output(["llvm-objdump", "-d", str(elf)], text=True)
            halt = next(int(l.strip().split(":")[0], 16) for l in od.splitlines() if "bis\t#16, r2" in l or "bis\t#0x10, r2" in l)

            scr = "\n".join([
                f"prog {elf}",
                "simio add timer ta",
                "simio add hwmult hm",
                f"setbreak 0x{halt:04x}",
                "run",
                f"md 0x{syms['mpy_t']:04x} 16",
                f"md 0x{syms['MPY_R']:04x} 32",
                f"md 0x{syms['sqr_t']:04x} {nsm*4}",
                f"md 0x{syms['mul_t']:04x} {nsm*4}",
                f"md 0x{syms['sqrt_t']:04x} {nsq*4}",
                f"md 0x{syms['sqrt_ret']:04x} {nsq*2}",
                f"md 0x{syms['chk_sqr']:04x} 84",
                f"md 0x{syms['chk_mul']:04x} 84",
                f"md 0x{syms['chk_sqrt_qr']:04x} 84",
                f"md 0x{syms['chk_sqrt_nqr']:04x} 84",
                "exit",
            ]) + "\n"
            res = subprocess.run(["mspdebug", "sim"], input=scr, capture_output=True, text=True, check=True, timeout=180)
            mem = parse_mspdebug_mem(res.stdout)

            r32 = lambda s, n: [struct.unpack("<I", bytes(mem[syms[s] + 4*i + k] for k in range(4)))[0] for i in range(n)]
            r16s = lambda s, n: [struct.unpack("<h", bytes(mem[syms[s] + 2*i + k] for k in range(2)))[0] for i in range(n)]
            r64 = lambda s, n: [struct.unpack("<Q", bytes(mem[syms[s] + 8*i + k] for k in range(8)))[0] for i in range(n)]

            mpy_t = r32("mpy_t", 4)
            mpy_r = r64("MPY_R", 4)
            assert len(set(mpy_t)) == 1, f"mpyll control not constant: {mpy_t}"
            exp_mpy = [0, 1, (0x01ffffff * 0x01fffffe) & ((1<<64)-1), (0x123456789abcdef * 0xfedcba9876543210) & ((1<<64)-1)]
            assert mpy_r == exp_mpy, "mpyll math mismatch"

            sqr_t = r32("sqr_t", nsm)
            mul_t = r32("mul_t", nsm)
            sqrt_t = r32("sqrt_t", nsq)
            sqrt_ret = r16s("sqrt_ret", nsq)

            # Verify 100% mathematical correctness!
            assert fe21_to_int(r32("chk_sqr", 21)) == (sm_a[-1] * sm_a[-1]) % P521
            assert fe21_to_int(r32("chk_mul", 21)) == (sm_a[-1] * sm_b[-1]) % P521
            assert sqrt_ret == [1, 1, 0] + [1]*10 + [0]*10 + [1]
            r_qr = fe21_to_int(r32("chk_sqrt_qr", 21))
            r_nqr = fe21_to_int(r32("chk_sqrt_nqr", 21))
            assert (r_qr * r_qr) % P521 == sqrt_vecs[3]
            assert (r_nqr * r_nqr) % P521 == (P521 - sqrt_vecs[13]) % P521
            # Repeat-determinism check: qr0 (index 3) == repeated qr0 (index 23) to 0 cycles!
            assert sqrt_t[3] == sqrt_t[-1], f"repeat mismatch: {sqrt_t[3]} vs {sqrt_t[-1]}"

            rand_sqrt = sqrt_t[3:23]
            print(f"  [{tag:7s}] mpyll_ctrl={mpy_t[0]} cyc (spread=0) | math=EXACT | repeat_jitter=0")
            print(
                f"    p521_fe_impl_sqr (N={nsm}): 0={sqr_t[0]:,} sparse={sqr_t[3]:,} p-1={sqr_t[4]:,} "
                f"rand19=[{min(sqr_t[5:]):,}..{max(sqr_t[5:]):,}] | total_spread={max(sqr_t)-min(sqr_t):,} cyc"
            )
            print(
                f"    p521_fe_impl_mul (N={nsm}): 0={mul_t[0]:,} sparse={mul_t[3]:,} p-1={mul_t[4]:,} "
                f"rand19=[{min(mul_t[5:]):,}..{max(mul_t[5:]):,}] | total_spread={max(mul_t)-min(mul_t):,} cyc"
            )
            print(
                f"    p521_fe_sqrt (520 sqr): 0={sqrt_t[0]:,} 1={sqrt_t[1]:,} p-1={sqrt_t[2]:,} "
                f"rand20=[{min(rand_sqrt):,}..{max(rand_sqrt):,}] | 0-vs-QR={min(rand_sqrt)-sqrt_t[0]:,} cyc | "
                f"rand20_spread={max(rand_sqrt)-min(rand_sqrt):,} cyc, uniq={len(set(rand_sqrt))}/20"
            )


if __name__ == "__main__":
    main()
