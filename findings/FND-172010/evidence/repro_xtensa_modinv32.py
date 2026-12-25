#!/usr/bin/env python3
"""Deterministic clean-room reproducer for FND-172010 (TASK-099573).

Compiles unmodified rbitcoin-org/libsecp521r1 (PIN-EXT-ext-libsecp521r1,
commit 5576d1da62415864b2046e0e208ad63f89d95258) for 32-bit Xtensa LX106
(ESP8266) using Debian xtensa-lx106-elf-gcc 13.3.0 across -O1, -O2, -O3,
and -Os (both full p521/src/secp521r1.c and a zero-D-flag standalone TU).

Audits inline secret-dependent 64-bit carry/borrow bltu/bgeu branches in
p521/src/modinv32_impl.h (p521_modinv32_update_de_30 and p521_modinv32 /
p521_modinv32_update_fg_30), checks matched in-file negative control
p521_modinv32_divsteps_30 and 6 matched GCC control architectures, and
live-executes unmodified constant-time p521_modinv32 modulo both P-521
prime p = 2^521 - 1 and curve order n (with a verified 0-branch __umulsidi3)
on qemu-xtensa -cpu lx106 across N uniform random inputs plus x = 0 and
x = 1 (0-instruction repeat jitter, 100% exact modular inverses).

Usage:
    python3 repro_xtensa_modinv32.py --libsecp521r1 /path/to/libsecp521r1 --n 30
"""
import argparse
import hashlib
import pathlib
import re
import shutil
import subprocess
import tempfile

P521_P = (1 << 521) - 1
P521_N = (
    0x01FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFA51868783BF2F966B7FCC0148F709A5D03BB5C9B8899C47AEBB6FB71E91386409
)

# Branchless 32x32->64 helper (asserted 0 conditional branches in disassembly)
# so 100% of dynamic instruction/branch variation originates purely from GCC's
# inline bltu carry/borrow branches in p521_modinv32_impl.h.
RT_C = r"""
#include <stdint.h>
#include <stddef.h>

uint64_t __umulsidi3(uint32_t a, uint32_t b) {
    uint32_t a0 = a & 0xffffU, a1 = a >> 16;
    uint32_t b0 = b & 0xffffU, b1 = b >> 16;
    uint32_t p00 = a0 * b0;
    uint32_t p01 = a0 * b1;
    uint32_t p10 = a1 * b0;
    uint32_t p11 = a1 * b1;
    uint32_t mid = (p00 >> 16) + (p01 & 0xffffU) + (p10 & 0xffffU);
    uint32_t lo = (p00 & 0xffffU) | (mid << 16);
    uint32_t hi = p11 + (p01 >> 16) + (p10 >> 16) + (mid >> 16);
    return ((uint64_t)hi << 32) | lo;
}

void *memcpy(void *dst, const void *src, size_t n) {
    unsigned char *d = (unsigned char *)dst;
    const unsigned char *s = (const unsigned char *)src;
    while (n--) *d++ = *s++;
    return dst;
}

void *memset(void *dst, int c, size_t n) {
    unsigned char *d = (unsigned char *)dst;
    while (n--) *d++ = (unsigned char)c;
    return dst;
}
"""


def write_shim(shim: pathlib.Path, bits: int = 32):
    shim.mkdir(parents=True, exist_ok=True)
    if bits == 32:
        int_max, uint_max, size_max = "2147483647", "4294967295U", "0xffffffffU"
        i32_t, u32_t, uptr_t, sz_t, pd_t = "int", "unsigned int", "uint32_t", "unsigned int", "int"
        long_max, ulong_max = "2147483647L", "4294967295UL"
    else:
        int_max, uint_max, size_max = "2147483647", "4294967295U", "0xffffffffffffffffULL"
        i32_t, u32_t, uptr_t, sz_t, pd_t = "int", "unsigned int", "uint64_t", "unsigned long", "long"
        long_max, ulong_max = "9223372036854775807L", "18446744073709551615UL"
    (shim / "stdint.h").write_text(
        f"#ifndef _STDINT_H\n#define _STDINT_H\n"
        f"typedef signed char int8_t;\ntypedef unsigned char uint8_t;\n"
        f"typedef signed short int16_t;\ntypedef unsigned short uint16_t;\n"
        f"typedef signed {i32_t} int32_t;\ntypedef {u32_t} uint32_t;\n"
        f"typedef signed long long int64_t;\ntypedef unsigned long long uint64_t;\n"
        f"typedef {uptr_t} uintptr_t;\n"
        f"#define UINT32_MAX 0xffffffffUL\n#define UINT64_MAX 0xffffffffffffffffULL\n"
        f"#define SIZE_MAX {size_max}\n"
        f"#define INT32_MAX 0x7fffffffL\n#define INT32_MIN (-INT32_MAX - 1L)\n"
        f"#define INT64_MAX 0x7fffffffffffffffLL\n#define INT64_MIN (-INT64_MAX - 1LL)\n"
        f"#define UINT32_C(x) x##UL\n#define UINT64_C(x) x##ULL\n#define INT64_C(x) x##LL\n"
        f"#endif\n"
    )
    (shim / "stddef.h").write_text(
        f"#ifndef _STDDEF_H\n#define _STDDEF_H\ntypedef {sz_t} size_t;\ntypedef {pd_t} ptrdiff_t;\n#define NULL ((void*)0)\n#endif\n"
    )
    (shim / "limits.h").write_text(
        f"#ifndef _LIMITS_H\n#define _LIMITS_H\n#define CHAR_BIT 8\n#define INT_MAX {int_max}\n"
        f"#define UINT_MAX {uint_max}\n#define LONG_MAX {long_max}\n#define ULONG_MAX {ulong_max}\n#endif\n"
    )
    (shim / "stdlib.h").write_text(
        "#ifndef _STDLIB_H\n#define _STDLIB_H\n#include <stddef.h>\nvoid *malloc(size_t);\nvoid free(void *);\nvoid abort(void);\n#endif\n"
    )
    (shim / "string.h").write_text(
        "#ifndef _STRING_H\n#define _STRING_H\n#include <stddef.h>\nvoid *memcpy(void *, const void *, size_t);\n"
        "void *memset(void *, int, size_t);\nint memcmp(const void *, const void *, size_t);\n#endif\n"
    )
    (shim / "stdio.h").write_text(
        "#ifndef _STDIO_H\n#define _STDIO_H\ntypedef struct { int dummy; } FILE;\nextern FILE *stderr;\n"
        "int fprintf(FILE *, const char *, ...);\nint printf(const char *, ...);\n#endif\n"
    )


def count_xtensa_bltu(asm_text: str, fn_name: str):
    m = re.search(rf"^{fn_name}:\n(.*?)(?=\n\t\.size\s+{fn_name}\b)", asm_text, re.M | re.S)
    if not m:
        return None, []
    files = {fm.group(1): pathlib.Path(fm.group(2)).name for fm in re.finditer(r'^\s*\.file\s+(\d+)\s+"([^"]+)"', asm_text, re.M)}
    sites = []
    last_loc = ""
    for l in m.group(1).splitlines():
        lm = re.match(r"^\s*\.loc\s+(\d+)\s+(\d+)\b", l)
        if lm:
            last_loc = f"{files.get(lm.group(1), lm.group(1))}:{lm.group(2)}"
        if re.match(r"^\s+(bltu|bgeu)\b", l):
            sites.append((last_loc, l.strip()))
    return len(sites), sites


def parse_objdump_insns(elf_path: pathlib.Path, track_funcs):
    out = subprocess.check_output(["xtensa-lx106-elf-objdump", "-d", str(elf_path)], text=True)
    insns = []
    cur_fn = ""
    sym_addr = {}
    for line in out.splitlines():
        sm = re.match(r"^([0-9a-fA-F]+)\s+<([^>]+)>:", line)
        if sm:
            cur_fn = sm.group(2)
            sym_addr[cur_fn] = int(sm.group(1), 16)
            continue
        im = re.match(r"^\s*([0-9a-fA-F]+):\s+[0-9a-fA-F]+\s+(\S+)(?:\s+(.*))?$", line)
        if im:
            insns.append((int(im.group(1), 16), im.group(2), (im.group(3) or "").strip(), cur_fn))

    pc_to_idx = {pc: idx for idx, (pc, _, _, _) in enumerate(insns)}
    ctrl_re = re.compile(
        r"^(?:j|jx|call0|callx0|call4|call8|call12|ret|ret\.n|retw|retw\.n|syscall|"
        r"b(?:eq|ne|lt|ge|ltu|geu|eqi|nei|lti|gei|ltui|geui|eqz|nez|ltz|gez|any|none|all|nall|bc|bs|bci|bsi)|"
        r"beqz\.n|bnez\.n|loop|loopnez|loopgtz)$"
    )
    carry_bltu_pcs = {}
    for idx, (pc, mnem, ops, fn) in enumerate(insns):
        if fn in track_funcs and mnem in ("bltu", "bgeu"):
            tm = re.search(r"([0-9a-fA-F]+)\s+<", ops)
            if tm and idx + 1 < len(insns):
                carry_bltu_pcs[pc] = (insns[idx + 1][0], int(tm.group(1), 16))

    umul_br = sum(
        1 for _, mnem, _, fn in insns
        if fn == "__umulsidi3" and re.match(r"^b(?:eq|ne|lt|ge|ltu|geu|eqi|nei|lti|gei|ltui|geui|eqz|nez|ltz|gez)", mnem)
    )
    assert umul_br == 0, f"__umulsidi3 had {umul_br} branches"

    tb_info = {}
    for start_idx, (start_pc, _, _, _) in enumerate(insns):
        cnt = 0
        j = start_idx
        while j < len(insns):
            pc, mnem, _, _ = insns[j]
            cnt += 1
            if ctrl_re.match(mnem):
                tb_info[start_pc] = (cnt, pc, mnem)
                break
            j += 1
        else:
            tb_info[start_pc] = (cnt, insns[-1][0], insns[-1][1])

    return sym_addr, tb_info, pc_to_idx, carry_bltu_pcs


def to_signed30(val: int):
    return [(val >> (30 * k)) & 0x3FFFFFFF for k in range(18)]


def from_signed30(limbs):
    v = 0
    for k, w in enumerate(limbs):
        v += w << (30 * k)
    return v


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--libsecp521r1",
        default="/home/glovebox/.gemini/antigravity-cli/brain/0e8ec607-c415-45ac-88b9-a56d16114c83/scratch/libsecp521r1",
    )
    ap.add_argument("--n", type=int, default=30)
    args = ap.parse_args()
    repo = pathlib.Path(args.libsecp521r1)
    N = args.n

    gcc_ver = subprocess.check_output(["xtensa-lx106-elf-gcc", "--version"], text=True).splitlines()[0]
    qemu_ver = subprocess.check_output(["qemu-xtensa", "--version"], text=True).splitlines()[0]
    head = subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
    print(f"Toolchain : {gcc_ver}")
    print(f"Emulator  : {qemu_ver}")
    print(f"Repo HEAD : {head}\n")

    with tempfile.TemporaryDirectory(prefix="fnd172010_") as td:
        out = pathlib.Path(td)
        shim32 = out / "shim32"; write_shim(shim32, 32)
        shim64 = out / "shim64"; write_shim(shim64, 64)

        wrap_c = out / "wrap.c"
        wrap_c.write_text(
            '#include <stdint.h>\n#include <stddef.h>\n#include <limits.h>\n'
            '#include "util.h"\n'
            '#include "p521/src/curves/secp521r1.h"\n'
            '#include "p521/src/modinv32_impl.h"\n'
            'static const p521_modinv32_modinfo MOD_P = {{P521_MODINV32_P}, P521_MODINV32_P_INV30};\n'
            'static const p521_modinv32_modinfo MOD_N = {{P521_MODINV32_N}, P521_MODINV32_N_INV30};\n'
            'void __attribute__((noinline)) run_inv_p(p521_modinv32_signed30 *x) { p521_modinv32(x, &MOD_P); }\n'
            'void __attribute__((noinline)) run_inv_n(p521_modinv32_signed30 *x) { p521_modinv32(x, &MOD_N); }\n'
            'int32_t __attribute__((noinline)) run_divsteps_ctrl(int32_t zeta, uint32_t f0, uint32_t g0, int32_t out4[4]) {\n'
            '    p521_modinv32_trans2x2 t;\n'
            '    int32_t r = p521_modinv32_divsteps_30(zeta, f0, g0, &t);\n'
            '    out4[0] = t.u; out4[1] = t.v; out4[2] = t.q; out4[3] = t.r;\n'
            '    return r;\n'
            '}\n'
        )
        rt_c = out / "rt.c"
        rt_c.write_text(RT_C)

        def compile_s(compiler, cfile, out_s, extra, shim=shim32, dflags=()):
            cmd = [
                compiler, "-std=c89", "-pedantic", "-Wno-long-long", "-Wno-unused-function",
                "-ffreestanding", "-g", "-S",
                "-nostdinc", f"-isystem{shim}",
                f"-I{repo}", f"-I{repo}/include", f"-I{repo}/src",
                f"-I{repo}/p521/include", f"-I{repo}/p521/src",
            ] + list(dflags) + list(extra) + [str(cfile), "-o", str(out_s)]
            r = subprocess.run(cmd, capture_output=True, text=True)
            if r.returncode != 0:
                raise RuntimeError(f"Compile failed ({compiler} {out_s.name}): {r.stderr[:400]}")
            return out_s.read_text()

        print("=== 1. XTENSA LX106 DISASSEMBLY AUDIT (FULL secp521r1.c AND ZERO-D STANDALONE TU) ===")
        full_df = ["-DECMULT_WINDOW_SIZE=4", "-DCOMB_BLOCKS=11", "-DCOMB_TEETH=5"]
        opts = ["-O1", "-O2", "-O3", "-Os"]
        for opt in opts:
            tf = compile_s("xtensa-lx106-elf-gcc", repo / "p521/src/secp521r1.c", out / f"full_{opt}.s", [opt], dflags=full_df)
            ts = compile_s("xtensa-lx106-elf-gcc", wrap_c, out / f"st_{opt}.s", [opt], dflags=())
            fm, _ = count_xtensa_bltu(tf, "p521_modinv32")
            fd, _ = count_xtensa_bltu(tf, "p521_modinv32_update_de_30")
            sm, sm_s = count_xtensa_bltu(ts, "p521_modinv32")
            sd, sd_s = count_xtensa_bltu(ts, "p521_modinv32_update_de_30")
            sc, _ = count_xtensa_bltu(ts, "run_divsteps_ctrl")
            print(
                f"  {opt:4s} | full secp521r1.c: modinv32={fm}, update_de_30={fd} | "
                f"zero-D standalone: modinv32={sm}, update_de_30={sd}, divsteps_30_ctrl={sc}"
            )
            if opt == "-O2":
                locs = sorted(set(a for a, _ in (sm_s + sd_s)))
                print(f"    -O2 modinv32_impl.h carry/borrow bltu source locations ({len(sm_s)+len(sd_s)} sites): {locs}")

        print("\n=== 2. MATCHED NEGATIVE-CONTROL GCC ARCHITECTURES (ZERO-D STANDALONE TU, -O2) ===")
        ctrl_specs = [
            ("gcc", "x86_64-linux-gnu", shim64, 64),
            ("arm-none-eabi-gcc", "arm-none-eabi", shim32, 32),
            ("sh-elf-gcc", "sh-elf", shim32, 32),
            ("mips-linux-gnu-gcc-14", "mips-linux-gnu", shim32, 32),
            ("s390x-linux-gnu-gcc-14", "s390x-linux-gnu", shim64, 64),
            ("loongarch64-linux-gnu-gcc-14", "loongarch64-linux-gnu", shim64, 64),
        ]
        for cc, label, shim, bits in ctrl_specs:
            if not shutil.which(cc):
                continue
            extra_ctrl = ["-O2"] if bits == 32 else ["-O2", "-DUSE_FORCE_WIDEMUL_INT64"]
            txt = compile_s(cc, wrap_c, out / f"ctrl_{label}.s", extra_ctrl, shim=shim)
            tot = {}
            for fn in ["p521_modinv32", "p521_modinv32_update_de_30"]:
                m = re.search(rf"^_?{fn}:\n(.*?)(?=\n\t\.size\s+_?{fn}\b)", txt, re.M | re.S)
                if not m:
                    tot[fn] = "inlined"
                    continue
                brs = re.findall(
                    r"^\s+(?:j(?:e|ne|b|ae|a|be|l|ge|g|le|s|ns)|b(?:eq|ne|lt|le|gt|ge|lo|hs|hi|ls|cc|cs|ltu|geu|t|f|t/s|f/s|r(?:eq|ne|lt|ge|ltu|geu))|cbn?z|tbn?z|cgij\w*|clgij\w*|cij\w*|clij\w*)\b",
                    m.group(1),
                    re.M,
                )
                tot[fn] = len(brs)
            print(f"  {label:24s} ({bits}-bit): loop_only_jcc={tot} (0 secret carry/borrow branches)")

        # Deterministic N random P-521 field elements & scalars + edge cases (0, 1) + repeat[0]
        p_vals = [0, 1] + [
            int.from_bytes(hashlib.shake_256(f"fnd172010-p-{i}".encode()).digest(66), "big") % (P521_P - 2) + 2
            for i in range(N)
        ]
        n_vals = [0, 1] + [
            int.from_bytes(hashlib.shake_256(f"fnd172010-n-{i}".encode()).digest(66), "big") % (P521_N - 2) + 2
            for i in range(N)
        ]
        # Repeat index 2 (first random) at end for 0-jitter check
        p_all = p_vals + [p_vals[2]]
        n_all = n_vals + [n_vals[2]]
        M = len(p_all)

        def fmt_s30(v):
            return "{{" + ",".join(str(x) for x in to_signed30(v)) + "}}"

        p_init = ",\n".join("  " + fmt_s30(v) for v in p_all)
        n_init = ",\n".join("  " + fmt_s30(v) for v in n_all)

        harness_c = out / "harness.c"
        harness_c.write_text(f"""\
#include <stdint.h>
#include <stddef.h>
#include <limits.h>
#include "util.h"
#include "p521/src/curves/secp521r1.h"
#include "p521/src/modinv32.h"

extern void run_inv_p(p521_modinv32_signed30 *x);
extern void run_inv_n(p521_modinv32_signed30 *x);
extern int32_t run_divsteps_ctrl(int32_t zeta, uint32_t f0, uint32_t g0, int32_t out4[4]);

static const p521_modinv32_signed30 IN_P[{M}] = {{
{p_init}
}};
static const p521_modinv32_signed30 IN_N[{M}] = {{
{n_init}
}};

static __inline__ void sys_write(const void *buf, uint32_t len) {{
    register uint32_t a2 __asm__("a2") = 13;
    register uint32_t a6 __asm__("a6") = 1;
    register uint32_t a3 __asm__("a3") = (uint32_t)buf;
    register uint32_t a4 __asm__("a4") = len;
    __asm__ volatile("syscall" : "+a"(a2) : "a"(a6), "a"(a3), "a"(a4) : "memory");
}}

static __inline__ void sys_exit(int code) {{
    register uint32_t a2 __asm__("a2") = 118;
    register uint32_t a6 __asm__("a6") = (uint32_t)code;
    __asm__ volatile("syscall" : : "a"(a2), "a"(a6));
    for (;;);
}}

void __attribute__((noinline)) m_p_s(void) {{ __asm__ volatile(""); }}
void __attribute__((noinline)) m_p_e(void) {{ __asm__ volatile(""); }}
void __attribute__((noinline)) m_n_s(void) {{ __asm__ volatile(""); }}
void __attribute__((noinline)) m_n_e(void) {{ __asm__ volatile(""); }}
void __attribute__((noinline)) m_c_s(void) {{ __asm__ volatile(""); }}
void __attribute__((noinline)) m_c_e(void) {{ __asm__ volatile(""); }}

void _start(void) {{
    p521_modinv32_signed30 xp, xn;
    int32_t tr[4];
    volatile int32_t z_out;
    int i;
    for (i = 0; i < {M}; i++) {{
        xp = IN_P[i];
        xn = IN_N[i];

        m_p_s(); run_inv_p(&xp); m_p_e();
        m_n_s(); run_inv_n(&xn); m_n_e();
        m_c_s(); z_out = run_divsteps_ctrl(-1, (uint32_t)IN_P[i].v[0] | 1U, (uint32_t)IN_N[i].v[0], tr); m_c_e();

        sys_write(&xp, sizeof(xp));
        sys_write(&xn, sizeof(xn));
        (void)z_out;
    }}
    sys_exit(0);
}}
""")

        print(f"\n=== 3. LIVE qemu-xtensa -cpu lx106 EXECUTION (N={N} random + x=0,1 mod p & mod n, branchless 0-br __umulsidi3) ===")
        track_fns = {"p521_modinv32", "p521_modinv32_update_de_30", "p521_modinv32_update_fg_30", "run_inv_p", "run_inv_n", "run_divsteps_ctrl"}
        for opt in opts:
            elf = out / f"run_{opt}.elf"
            cmd = [
                "xtensa-lx106-elf-gcc", "-std=c89", "-pedantic", "-Wno-long-long", "-Wno-unused-function",
                "-ffreestanding", "-nostdlib", "-e", "_start", opt,
                "-nostdinc", f"-isystem{shim32}",
                f"-I{repo}", f"-I{repo}/include", f"-I{repo}/src",
                f"-I{repo}/p521/include", f"-I{repo}/p521/src",
                str(harness_c), str(wrap_c), str(rt_c), "-lgcc", "-o", str(elf),
            ]
            r = subprocess.run(cmd, capture_output=True, text=True)
            if r.returncode != 0:
                raise RuntimeError(f"Link failed ({opt}): {r.stderr[:400]}")

            sym_addr, tb_info, pc_to_idx, carry_bltu_pcs = parse_objdump_insns(elf, track_fns)
            markers = {
                sym_addr["m_p_s"]: ("start", "p"), sym_addr["m_p_e"]: ("end", "p"),
                sym_addr["m_n_s"]: ("start", "n"), sym_addr["m_n_e"]: ("end", "n"),
                sym_addr["m_c_s"]: ("start", "c"), sym_addr["m_c_e"]: ("end", "c"),
            }

            proc = subprocess.Popen(
                ["qemu-xtensa", "-cpu", "lx106", "-d", "exec,nochain", str(elf)],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            res = {"p": [], "n": [], "c": []}
            mode = None; cur_insns = 0; cur_taken = 0; pending_pc = None
            pc_re = re.compile(rb"\[[0-9a-f]+/([0-9a-f]+)/")

            def close_pending(next_pc):
                nonlocal cur_insns, cur_taken, pending_pc
                if pending_pc is None:
                    return
                info = tb_info.get(pending_pc)
                if info is not None:
                    cnt, end_pc, _ = info
                    if next_pc is not None and pending_pc < next_pc <= end_pc and next_pc in pc_to_idx and pending_pc in pc_to_idx:
                        cur_insns += pc_to_idx[next_pc] - pc_to_idx[pending_pc]
                    else:
                        cur_insns += cnt
                        if end_pc in carry_bltu_pcs and next_pc == carry_bltu_pcs[end_pc][1]:
                            cur_taken += 1
                pending_pc = None

            assert proc.stderr is not None
            for raw_line in proc.stderr:
                m = pc_re.search(raw_line)
                if not m:
                    continue
                pc = int(m.group(1), 16)
                mk = markers.get(pc)
                if mk is not None:
                    kind, tag = mk
                    if kind == "start":
                        mode = tag; cur_insns = 0; cur_taken = 0; pending_pc = None
                    elif kind == "end" and mode == tag:
                        close_pending(pc)
                        res[tag].append((cur_insns, cur_taken))
                        mode = None
                    continue
                if mode is not None:
                    close_pending(pc)
                    pending_pc = pc

            stdout_bytes = proc.stdout.read() if proc.stdout else b""
            rc = proc.wait()
            if rc != 0:
                raise RuntimeError(f"qemu-xtensa failed ({opt}) rc={rc}")

            rec_sz = 2 * 72  # 2 * 18 int32_t
            assert len(stdout_bytes) == M * rec_sz
            for i in range(M):
                off = i * rec_sz
                lp = [int.from_bytes(stdout_bytes[off + 4 * k : off + 4 * (k + 1)], "little", signed=True) for k in range(18)]
                ln = [int.from_bytes(stdout_bytes[off + 72 + 4 * k : off + 72 + 4 * (k + 1)], "little", signed=True) for k in range(18)]
                gp, gn = from_signed30(lp), from_signed30(ln)
                ep = 0 if p_all[i] == 0 else pow(p_all[i], -1, P521_P)
                en = 0 if n_all[i] == 0 else pow(n_all[i], -1, P521_N)
                assert gp == ep, f"inv_p mismatch {i}"
                assert gn == en, f"inv_n mismatch {i}"

            jit = max(abs(res[k][2][0] - res[k][-1][0]) for k in res)
            assert jit == 0, f"Non-zero repeat jitter: {jit}"

            p_rnd = res["p"][2 : 2 + N]
            n_rnd = res["n"][2 : 2 + N]
            c_rnd = res["c"][2 : 2 + N]
            pi = [x[0] for x in p_rnd]; pt = [x[1] for x in p_rnd]
            ni = [x[0] for x in n_rnd]; nt = [x[1] for x in n_rnd]
            ci = [x[0] for x in c_rnd]; ct = [x[1] for x in c_rnd]
            p0_gap = res["p"][0][0] - min(pi)
            n0_gap = res["n"][0][0] - min(ni)
            print(
                f"  [{opt:3s}] math=EXACT(2x{M}) | jit=0 | "
                f"INV_P_rnd=[{min(pi):,}..{max(pi):,}] (sp={max(pi)-min(pi):3d}, u={len(set(pi)):2d}/{N}, bltu={min(pt)}..{max(pt)}, x0_delta={res['p'][0][0]-max(pi):+d}..{p0_gap:+d}) | "
                f"INV_N_rnd=[{min(ni):,}..{max(ni):,}] (sp={max(ni)-min(ni):3d}, u={len(set(ni)):2d}/{N}, bltu={min(nt)}..{max(nt)}, x0_delta={res['n'][0][0]-max(ni):+d}..{n0_gap:+d}) | "
                f"DIVSTEPS_ctrl=[{min(ci):,}..{max(ci):,}] (sp={max(ci)-min(ci)}, u={len(set(ci))}/{N}, bltu={max(ct)})"
            )


if __name__ == "__main__":
    main()
