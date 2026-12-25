#!/usr/bin/env python3
"""Deterministic clean-room reproducer for FND-170781.

Compiles unmodified rbitcoin-org/libsecp521r1 (commit 5576d1da62415864b2046e0e208ad63f89d95258)
field, SafeGCD (p521_modinv32), and scalar arithmetic for 32-bit SuperH SH-1 (-m1 -ml across
-O1, -O2, -O3, -Os) and the matched SuperH SH-2 control (-m2 -ml -O2) using sh-elf-gcc (13.3.0),
links against Debian's real libgcc.a (___muldi3 and ___mulsi3 including <hiset>), verifies
100/100 exact field inverses, scalar inverses (including a=0 -> 0), and scalar products on
qemu-sh4, and traces live executed SuperH instructions inside ___muldi3 and ___mulsi3.

Usage:
    python3 repro_sh1_mul.py --libsecp521r1 /path/to/libsecp521r1
"""

import argparse
import hashlib
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile

P521_P = (1 << 521) - 1

LINKER_SCRIPT = """\
ENTRY(_start)
SECTIONS {
  . = 0x00400000 + SIZEOF_HEADERS;
  .text : { *(.text*) }
  .rodata : { *(.rodata*) }
  . = ALIGN(0x1000) + (. & 0xfff);
  .data : { *(.data*) }
  .bss : { *(.bss*) *(COMMON) }
}
"""

START_ASM = """\
    .text
    .globl _start
_start:
    mov.l   @r15, r4
    mov     r15, r5
    add     #4, r5
    mov.l   .Lmain, r0
    jsr     @r0
    nop
    mov     r0, r4
    mov.l   .Lexit, r3
    trapa   #0x11
    nop
.Lhalt:
    bra     .Lhalt
    nop
    .align 2
.Lmain: .long _main
.Lexit: .long 252
"""

DRIVER_C = """\
#include <stdint.h>
#include <stddef.h>

static void sys_write(const char *buf, size_t len) {
    register uint32_t r3 __asm__("r3") = 4;
    register uint32_t r4 __asm__("r4") = 1;
    register uint32_t r5 __asm__("r5") = (uint32_t)(uintptr_t)buf;
    register uint32_t r6 __asm__("r6") = (uint32_t)len;
    __asm__ volatile ("trapa #0x13\\n nop\\n" : "+r"(r3) : "r"(r4), "r"(r5), "r"(r6) : "memory");
}
void *memset(void *s, int c, size_t n) { unsigned char *p = s; while (n--) *p++ = (unsigned char)c; return s; }
void *memcpy(void *d, const void *s, size_t n) { unsigned char *dd = d; const unsigned char *ss = s; while (n--) *dd++ = *ss++; return d; }
int memcmp(const void *a, const void *b, size_t n) { const unsigned char *x = a, *y = b; while (n--) { if (*x != *y) return *x - *y; x++; y++; } return 0; }
void abort(void) { register uint32_t r3 __asm__("r3") = 252; register uint32_t r4 __asm__("r4") = 99; __asm__ volatile ("trapa #0x11\\n nop\\n" :: "r"(r3), "r"(r4)); for(;;){} }

#define SECP256K1_WIDEMUL_INT64 1
#include "util.h"
#include "p521/src/curves/secp521r1.h"
#include "p521/src/field.h"
#include "p521/src/field_impl.h"
#include "p521/src/scalar.h"
#include "p521/src/scalar_impl.h"
#include "fe_inputs.h"

static int parse_int(const char *s) {
    int v = 0;
    while (*s >= '0' && *s <= '9') { v = v * 10 + (*s - '0'); s++; }
    return v;
}

int main(int argc, char **argv) {
    int mode = (argc > 1) ? parse_int(argv[1]) : 0;
    int idx  = (argc > 2) ? parse_int(argv[2]) : 0;
    int start = (mode == 0) ? 0 : idx;
    int end   = (mode == 0) ? NUM_FE : idx + 1;
    int i, ok = 0;

    for (i = start; i < end; i++) {
        p521_fe x, y, inv, prod;
        p521_scalar a, b, s, sinv, sp;
        unsigned char out[66];
        int ov;

        if (mode == 4) {
            unsigned char b1[66];
            if (idx == 100) {
                memset(b1, 0, 66);
            } else {
                memcpy(b1, fe_bytes[idx], 66);
                b1[0] = 0;
                b1[65] |= 1;
            }
            p521_scalar_set_b66(&a, b1, &ov);
            p521_scalar_inverse(&sinv, &a);
            if (idx == 100 && !p521_scalar_is_zero(&sinv)) return 4;
            return 0;
        }
        if (mode == 0 || mode == 1) {
            p521_fe_set_bytes_limit(&x, fe_bytes[i]);
            p521_fe_inv(&inv, &x);
            if (mode == 1) return 0;
            p521_fe_mul(&prod, &x, &inv);
            p521_fe_normalize(&prod);
            p521_fe_get_bytes(out, &prod);
            { int j, one = (out[65] == 1); for (j = 0; j < 65; j++) if (out[j]) one = 0; if (!one) return 2; }
        }
        if (mode == 0 || mode == 2) {
            unsigned char b1[66], b2[66];
            memcpy(b1, fe_bytes[i], 66); b1[0] = 0; b1[65] |= 1;
            memcpy(b2, fe_bytes[(i + 1) % NUM_FE], 66); b2[0] = 0; b2[65] |= 1;
            p521_scalar_set_b66(&a, b1, &ov);
            p521_scalar_set_b66(&b, b2, &ov);
            p521_scalar_mul(&s, &a, &b);
            if (mode == 2) return 0;
            p521_scalar_inverse(&sinv, &a);
            p521_scalar_mul(&sp, &a, &sinv);
            if (!p521_scalar_is_one(&sp)) return 3;
        }
        if (mode == 3) {
            p521_fe_set_bytes_limit(&x, fe_bytes[i]);
            p521_fe_set_bytes_limit(&y, fe_bytes[(i + 1) % NUM_FE]);
            p521_fe_mul(&prod, &x, &y);
            return 0;
        }
        ok++;
    }
    if (mode == 0 && ok == NUM_FE) sys_write("SH1_OK_100\\n", 11);
    return (ok == (end - start)) ? 0 : 1;
}
"""

SHIM_HEADERS = {
    "stdlib.h": "#include <stddef.h>\nvoid abort(void);\nvoid *malloc(size_t);\nvoid free(void *);\n",
    "stdio.h": "int fprintf(void *, const char *, ...);\nint printf(const char *, ...);\nextern void *stderr;\n",
    "string.h": "#include <stddef.h>\nvoid *memset(void *, int, size_t);\nvoid *memcpy(void *, const void *, size_t);\nint memcmp(const void *, const void *, size_t);\n",
    "limits.h": "#define CHAR_BIT 8\n#define INT_MAX 2147483647\n#define INT_MIN (-2147483647-1)\n#define UINT_MAX 4294967295U\n#define LONG_MAX 2147483647L\n#define ULONG_MAX 4294967295UL\n",
}


def find_sym_end(binpath, sym, skip_local=()):
    lines = subprocess.check_output(["sh-elf-nm", "-n", binpath], text=True).splitlines()
    for i, l in enumerate(lines):
        parts = l.split()
        if len(parts) >= 3 and parts[2] == sym:
            lo = int(parts[0], 16)
            j = i + 1
            while j < len(lines) and len(lines[j].split()) >= 3 and lines[j].split()[2] in skip_local:
                j += 1
            return lo, int(lines[j].split()[0], 16)
    return None, None


def parse_in_asm(stderr_text, tb_size):
    cur_pc, cnt = None, 0
    for l in stderr_text.splitlines():
        if l.startswith("IN:"):
            if cur_pc is not None:
                tb_size[cur_pc] = cnt
            cur_pc, cnt = None, 0
        elif re.match(r"^0x[0-9a-f]+:", l):
            pc = int(l.split(":")[0], 16)
            if cur_pc is None:
                cur_pc = pc
            cnt += 1
    if cur_pc is not None:
        tb_size[cur_pc] = cnt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--libsecp521r1", required=True, help="Path to unmodified libsecp521r1 at commit 5576d1da")
    args = ap.parse_args()
    repo = os.path.abspath(args.libsecp521r1)

    for tool in ("sh-elf-gcc", "sh-elf-nm", "qemu-sh4"):
        if not shutil.which(tool):
            sys.exit(f"Missing required tool: {tool}")

    rng = random.Random(20261222)
    vals = [rng.randrange(1, P521_P) for _ in range(100)]

    with tempfile.TemporaryDirectory(prefix="fnd170781_") as work:
        shim = os.path.join(work, "shim")
        os.makedirs(shim)
        for name, content in SHIM_HEADERS.items():
            with open(os.path.join(shim, name), "w") as f:
                f.write(content)

        with open(os.path.join(work, "fe_inputs.h"), "w") as f:
            f.write("#define NUM_FE 100\nstatic const unsigned char fe_bytes[NUM_FE][66] = {\n")
            for v in vals:
                bs = v.to_bytes(66, "big")
                f.write("  { " + ", ".join(f"0x{b:02x}" for b in bs) + " },\n")
            f.write("};\n")

        ld_path = os.path.join(work, "sh.ld")
        with open(ld_path, "w") as f:
            f.write(LINKER_SCRIPT)
        s_path = os.path.join(work, "start.S")
        with open(s_path, "w") as f:
            f.write(START_ASM)
        c_path = os.path.join(work, "driver.c")
        with open(c_path, "w") as f:
            f.write(DRIVER_C)

        configs = [
            ("m1_O1", ["-O1", "-m1", "-ml"], 20),
            ("m1_O2", ["-O2", "-m1", "-ml"], 100),
            ("m1_O3", ["-O3", "-m1", "-ml"], 20),
            ("m1_Os", ["-Os", "-m1", "-ml"], 20),
            ("m2_O2", ["-O2", "-m2", "-ml"], 20),
        ]
        pc_re = re.compile(r"\[[0-9a-f]+/([0-9a-f]+)/")

        for tag, flags, ncases in configs:
            elf = os.path.join(work, f"sh_{tag}.elf")
            subprocess.check_call(
                [
                    "sh-elf-gcc",
                    *flags,
                    "-nostdlib",
                    "-T",
                    ld_path,
                    "-Wl,-e,_start,-z,max-page-size=0x1000",
                    "-ffreestanding",
                    f"-I{shim}",
                    f"-I{repo}/include",
                    f"-I{repo}/src",
                    f"-I{repo}",
                    f"-I{repo}/p521/include",
                    f"-I{repo}/p521/src",
                    f"-I{work}",
                    s_path,
                    c_path,
                    "-lgcc",
                    "-o",
                    elf,
                ]
            )
            ver = subprocess.check_output(["qemu-sh4", elf, "0"], text=True).strip()
            assert ver == "SH1_OK_100", f"Verification failed for {tag}: {ver}"

            d_lo, d_hi = find_sym_end(elf, "___muldi3")
            s_lo, s_hi = find_sym_end(elf, "___mulsi3", ("hiset",))
            if d_lo is None and s_lo is None:
                ranges = []
                for sym in ("_p521_modinv32", "_p521_modinv32_update_de_30", "_p521_modinv32_normalize_30"):
                    lo, hi = find_sym_end(elf, sym)
                    if lo is not None:
                        ranges.append((lo, hi))
                c_tbs, c_tr = [], set()
                for idx in range(ncases):
                    p = subprocess.run(["qemu-sh4", "-d", "nochain,exec", elf, "1", str(idx)], capture_output=True, text=True, check=True)
                    pcs = [int(m.group(1), 16) for l in p.stderr.splitlines() if (m := pc_re.search(l)) and any(lo <= int(m.group(1), 16) < hi for lo, hi in ranges)]
                    c_tbs.append(len(pcs))
                    c_tr.add(hashlib.sha256(str(pcs).encode()).hexdigest())
                print(f"[{tag:5s}] CONTROL (n={ncases}): ___muldi3=0 ___mulsi3=0 | modinv32 TB={set(c_tbs)} distinct={len(c_tr)}/{ncases}")
                continue

            modes = [(1, "fe_inv"), (4, "scalar_inv"), (2, "scalar_mul"), (3, "fe_mul")] if tag == "m1_O2" else [(1, "fe_inv")]
            for mode, mname in modes:
                idxs = (list(range(50)) + [100]) if mode == 4 else list(range(ncases if mode == 1 else 50))
                tb_size = {}
                insns, carries, hisets, d_calls, s_calls = [], [], [], [], []
                traces = set()
                for idx in idxs:
                    p = subprocess.run(["qemu-sh4", "-d", "in_asm,nochain,exec", elf, str(mode), str(idx)], capture_output=True, text=True, check=True)
                    parse_in_asm(p.stderr, tb_size)
                    pcs, ins, cr, hs, dc, sc = [], 0, 0, 0, 0, 0
                    for l in p.stderr.splitlines():
                        m = pc_re.search(l)
                        if not m:
                            continue
                        pc = int(m.group(1), 16)
                        if d_lo <= pc < d_hi:
                            off = pc - d_lo
                            pcs.append(("d", off))
                            ins += tb_size.get(pc, 0)
                            if off == 0:
                                dc += 1
                            if off == 0x4A:
                                cr += 1
                        elif s_lo <= pc < s_hi:
                            off = pc - s_lo
                            pcs.append(("s", off))
                            ins += tb_size.get(pc, 0)
                            if off == 0:
                                sc += 1
                            if off == 0x10:
                                hs += 1
                    if mode == 4 and idx == 100:
                        print(f"[{tag:5s}] scalar_inv(a=0->0): carries={cr} hiset={hs} insns={ins}")
                    else:
                        insns.append(ins)
                        carries.append(cr)
                        hisets.append(hs)
                        d_calls.append(dc)
                        s_calls.append(sc)
                        traces.add(hashlib.sha256(str(pcs).encode()).hexdigest())
                nc = len(insns)
                print(
                    f"[{tag:5s}] {mname:10s} (n={nc:3d}): muldi3={set(d_calls)} carries={min(carries):4d}..{max(carries):4d} | "
                    f"mulsi3={set(s_calls)} hiset={min(hisets):5d}..{max(hisets):5d} | "
                    f"insns={min(insns):6d}..{max(insns):6d} (spread={max(insns)-min(insns):5d}) | distinct={len(traces):3d}/{nc}"
                )


if __name__ == "__main__":
    main()
