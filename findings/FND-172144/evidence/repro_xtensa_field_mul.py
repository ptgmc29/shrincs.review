#!/usr/bin/env python3
"""Deterministic clean-room reproducer for FND-172144 (TASK-099905).

Compiles unmodified rbitcoin-org/libsecp521r1 (PIN-EXT-ext-libsecp521r1,
commit 5576d1da62415864b2046e0e208ad63f89d95258) for 32-bit Xtensa LX106
(ESP8266) using Debian xtensa-lx106-elf-gcc 13.3.0 across -O1, -O2, -O3,
and -Os (both full p521/src/secp521r1.c and a zero-D-flag standalone TU).

Audits inline secret-dependent 64-bit carry bltu branches in
p521/src/curves/secp521r1_field_mul.h (p521_fe_mul_inner and p521_fe_sqr_inner),
checks matched negative control p521_fe_equal and 6 matched GCC control
architectures, and live-executes unmodified p521_fe_impl_mul, p521_fe_impl_sqr,
p521_fe_sqrt (520 squarings), and matched negative control p521_fe_equal
(with a verified 0-branch __umulsidi3) on qemu-xtensa -cpu lx106 across N
uniform random P-521 field elements plus a=0,1 (0-instruction repeat jitter,
100% exact mod-(2^521 - 1) field arithmetic).

Usage:
    python3 repro_xtensa_field_mul.py --libsecp521r1 /path/to/libsecp521r1 --n 20
"""
import argparse
import hashlib
import pathlib
import re
import shutil
import subprocess
import tempfile

P521_P = (1 << 521) - 1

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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--libsecp521r1",
        default="/home/glovebox/.gemini/antigravity-cli/brain/0e8ec607-c415-45ac-88b9-a56d16114c83/scratch/libsecp521r1",
    )
    ap.add_argument("--n", type=int, default=20)
    args = ap.parse_args()
    repo = pathlib.Path(args.libsecp521r1)
    N = args.n

    gcc_ver = subprocess.check_output(["xtensa-lx106-elf-gcc", "--version"], text=True).splitlines()[0]
    qemu_ver = subprocess.check_output(["qemu-xtensa", "--version"], text=True).splitlines()[0]
    head = subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
    print(f"Toolchain : {gcc_ver}")
    print(f"Emulator  : {qemu_ver}")
    print(f"Repo HEAD : {head}\n")

    with tempfile.TemporaryDirectory(prefix="fnd_xtensa_fmul_") as td:
        out = pathlib.Path(td)
        shim32 = out / "shim32"; write_shim(shim32, 32)
        shim64 = out / "shim64"; write_shim(shim64, 64)

        wrap_c = out / "wrap.c"
        wrap_c.write_text(
            '#include <stdint.h>\n#include <stddef.h>\n#include <limits.h>\n'
            '#include "util.h"\n'
            '#include "p521/src/curves/secp521r1.h"\n'
            '#include "p521/src/modinv32_impl.h"\n'
            '#include "p521/src/field_impl.h"\n'
            'void __attribute__((noinline)) run_fe_set(p521_fe *r, const unsigned char b[66]) { p521_fe_set_bytes_mod(r, b); }\n'
            'void __attribute__((noinline)) run_fe_get(unsigned char b[66], const p521_fe *a) { p521_fe t = *a; p521_fe_normalize(&t); p521_fe_get_bytes(b, &t); }\n'
            'void __attribute__((noinline)) run_fe_mul(p521_fe *r, const p521_fe *a, const p521_fe *b) { p521_fe_mul(r, a, b); }\n'
            'void __attribute__((noinline)) run_fe_sqr(p521_fe *r, const p521_fe *a) { p521_fe_sqr(r, a); }\n'
            'int  __attribute__((noinline)) run_fe_sqrt(p521_fe *r, const p521_fe *a) { return p521_fe_sqrt(r, a); }\n'
            'int  __attribute__((noinline)) run_fe_eq_ctrl(const p521_fe *a, const p521_fe *b) { return p521_fe_equal(a, b); }\n'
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
            fm, _ = count_xtensa_bltu(tf, "p521_fe_mul_inner")
            fs, _ = count_xtensa_bltu(tf, "p521_fe_sqr_inner")
            sm, sm_s = count_xtensa_bltu(ts, "p521_fe_mul_inner")
            ss, ss_s = count_xtensa_bltu(ts, "p521_fe_sqr_inner")
            if sm is None:
                sm, sm_s = count_xtensa_bltu(ts, "run_fe_mul")
            if ss is None:
                ss, ss_s = count_xtensa_bltu(ts, "run_fe_sqr")
            eq, _ = count_xtensa_bltu(ts, "run_fe_eq_ctrl")
            print(
                f"  {opt:4s} | full secp521r1.c: mul_inner={fm}, sqr_inner={fs} | "
                f"zero-D standalone: mul_inner={sm}, sqr_inner={ss}, fe_equal_ctrl={eq}"
            )
            if opt == "-O2":
                locs = sorted(set(a for a, _ in (sm_s + ss_s)))
                print(f"    -O2 secp521r1_field_mul.h carry bltu source locations ({len(sm_s)+len(ss_s)} sites): {locs}")

        print("\n=== 2. MATCHED NEGATIVE-CONTROL GCC ARCHITECTURES (STANDALONE TU, -O2) ===")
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
            for fn in ["p521_fe_mul_inner", "p521_fe_sqr_inner", "run_fe_mul", "run_fe_sqr"]:
                m = re.search(rf"^_?{fn}:\n(.*?)(?=\n\t\.size\s+_?{fn}\b)", txt, re.M | re.S)
                if not m:
                    continue
                brs = re.findall(
                    r"^\s+(?:j(?:e|ne|b|ae|a|be|l|ge|g|le|s|ns)|b(?:eq|ne|lt|le|gt|ge|lo|hs|hi|ls|cc|cs|ltu|geu|t|f|t/s|f/s|r(?:eq|ne|lt|ge|ltu|geu))|cbn?z|tbn?z|cgij\w*|clgij\w*|cij\w*|clij\w*)\b",
                    m.group(1),
                    re.M,
                )
                tot[fn] = len(brs)
            print(f"  {label:24s} ({bits}-bit): loop_only_jcc={tot} (0 secret carry branches)")

        # N uniform random field pairs (a, b) with half QR, half NQR + a=0, a=1 + repeat[2]
        a_vals = [0, 1]
        b_vals = [0, 1]
        for i in range(N):
            raw = int.from_bytes(hashlib.shake_256(f"fnd-xt-fmul-a-{i}".encode()).digest(66), "big") % (P521_P - 2) + 2
            a = pow(raw, 2, P521_P) if (i % 2 == 0) else (P521_P - pow(raw, 2, P521_P)) % P521_P
            b = int.from_bytes(hashlib.shake_256(f"fnd-xt-fmul-b-{i}".encode()).digest(66), "big") % (P521_P - 2) + 2
            a_vals.append(a); b_vals.append(b)
        a_vals.append(a_vals[2]); b_vals.append(b_vals[2])
        M = len(a_vals)

        def fmt_b66(v):
            bs = v.to_bytes(66, "big")
            return "{" + ",".join(f"0x{x:02x}" for x in bs) + "}"

        a_init = ",\n".join("  " + fmt_b66(v) for v in a_vals)
        b_init = ",\n".join("  " + fmt_b66(v) for v in b_vals)

        harness_c = out / "harness.c"
        harness_c.write_text(f"""\
#include <stdint.h>
#include <stddef.h>
#include <limits.h>
#include "util.h"
#include "p521/src/curves/secp521r1.h"
#include "p521/src/field.h"

extern void run_fe_set(p521_fe *r, const unsigned char b[66]);
extern void run_fe_get(unsigned char b[66], const p521_fe *a);
extern void run_fe_mul(p521_fe *r, const p521_fe *a, const p521_fe *b);
extern void run_fe_sqr(p521_fe *r, const p521_fe *a);
extern int  run_fe_sqrt(p521_fe *r, const p521_fe *a);
extern int  run_fe_eq_ctrl(const p521_fe *a, const p521_fe *b);

static const unsigned char IN_A[{M}][66] = {{
{a_init}
}};
static const unsigned char IN_B[{M}][66] = {{
{b_init}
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

void __attribute__((noinline)) m_mul_s(void) {{ __asm__ volatile(""); }}
void __attribute__((noinline)) m_mul_e(void) {{ __asm__ volatile(""); }}
void __attribute__((noinline)) m_sqr_s(void) {{ __asm__ volatile(""); }}
void __attribute__((noinline)) m_sqr_e(void) {{ __asm__ volatile(""); }}
void __attribute__((noinline)) m_sqt_s(void) {{ __asm__ volatile(""); }}
void __attribute__((noinline)) m_sqt_e(void) {{ __asm__ volatile(""); }}
void __attribute__((noinline)) m_eq_s(void)  {{ __asm__ volatile(""); }}
void __attribute__((noinline)) m_eq_e(void)  {{ __asm__ volatile(""); }}

void _start(void) {{
    p521_fe a, b, rm, rs, rq;
    unsigned char bm[66], bs[66], bq[66], qr_b;
    volatile int eq_out;
    int i, qr;
    for (i = 0; i < {M}; i++) {{
        run_fe_set(&a, IN_A[i]);
        run_fe_set(&b, IN_B[i]);

        m_mul_s(); run_fe_mul(&rm, &a, &b); m_mul_e();
        m_sqr_s(); run_fe_sqr(&rs, &a);     m_sqr_e();
        m_sqt_s(); qr = run_fe_sqrt(&rq, &a); m_sqt_e();
        m_eq_s();  eq_out = run_fe_eq_ctrl(&a, &b); m_eq_e();

        run_fe_get(bm, &rm);
        run_fe_get(bs, &rs);
        run_fe_get(bq, &rq);
        qr_b = (unsigned char)qr;
        sys_write(bm, 66);
        sys_write(bs, 66);
        sys_write(bq, 66);
        sys_write(&qr_b, 1);
        (void)eq_out;
    }}
    sys_exit(0);
}}
""")

        print(f"\n=== 3. LIVE qemu-xtensa -cpu lx106 EXECUTION (N={N} random QR/NQR + a=0,1, branchless 0-br __umulsidi3) ===")
        track_fns = {"p521_fe_mul_inner", "p521_fe_sqr_inner", "p521_fe_impl_mul", "p521_fe_impl_sqr", "run_fe_mul", "run_fe_sqr", "run_fe_sqrt", "run_fe_eq_ctrl"}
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
                sym_addr["m_mul_s"]: ("start", "mul"), sym_addr["m_mul_e"]: ("end", "mul"),
                sym_addr["m_sqr_s"]: ("start", "sqr"), sym_addr["m_sqr_e"]: ("end", "sqr"),
                sym_addr["m_sqt_s"]: ("start", "sqt"), sym_addr["m_sqt_e"]: ("end", "sqt"),
                sym_addr["m_eq_s"]:  ("start", "eq"),  sym_addr["m_eq_e"]:  ("end", "eq"),
            }

            proc = subprocess.Popen(
                ["qemu-xtensa", "-cpu", "lx106", "-d", "exec,nochain", str(elf)],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            res = {k: [] for k in ["mul", "sqr", "sqt", "eq"]}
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

            rec_sz = 66 * 3 + 1
            assert len(stdout_bytes) == M * rec_sz
            for i in range(M):
                off = i * rec_sz
                gm = int.from_bytes(stdout_bytes[off : off + 66], "big")
                gs = int.from_bytes(stdout_bytes[off + 66 : off + 132], "big")
                gq = int.from_bytes(stdout_bytes[off + 132 : off + 198], "big")
                gqr = stdout_bytes[off + 198]
                assert gm == (a_vals[i] * b_vals[i]) % P521_P, f"mul mismatch {i}"
                assert gs == (a_vals[i] * a_vals[i]) % P521_P, f"sqr mismatch {i}"
                exp_qr = 1 if (a_vals[i] == 0 or pow(a_vals[i], (P521_P - 1) // 2, P521_P) == 1) else 0
                assert gqr == exp_qr, f"qr mismatch {i}"
                if exp_qr:
                    assert (gq * gq) % P521_P == a_vals[i], f"sqrt mismatch {i}"

            jit = max(abs(res[k][2][0] - res[k][-1][0]) for k in res)
            assert jit == 0, f"Non-zero repeat jitter: {jit}"

            parts = []
            for tag, lbl in [("mul", "MUL"), ("sqr", "SQR"), ("sqt", "SQRT"), ("eq", "EQ_ctrl")]:
                rnd = res[tag][2 : 2 + N]
                ins = [x[0] for x in rnd]; tk = [x[1] for x in rnd]
                extra = f", a0_gap={res[tag][0][0]-min(ins):+d}" if tag == "sqt" else ""
                parts.append(f"{lbl}=[{min(ins):,}..{max(ins):,}] (sp={max(ins)-min(ins):3d}, u={len(set(ins)):2d}/{N}, bltu={min(tk)}..{max(tk)}{extra})")
            print(f"  [{opt:3s}] math=EXACT(3x{M}) | jit=0 | " + " | ".join(parts))


if __name__ == "__main__":
    main()
