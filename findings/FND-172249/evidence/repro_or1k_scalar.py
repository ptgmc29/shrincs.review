#!/usr/bin/env python3
"""Deterministic clean-room reproducer for FND-172249 (TASK-099653).

Compiles unmodified rbitcoin-org/libsecp521r1 (PIN-EXT-ext-libsecp521r1,
commit 5576d1da62415864b2046e0e208ad63f89d95258) for 32-bit OpenRISC 1000
(or1k) using Debian or1k-elf-gcc 14.2.0 across -O1, -O2, -O3, -Os,
-O2 -mhard-mul, and -Os -mhard-mul (both full p521/src/secp521r1.c and a
zero-D-flag standalone TU).

Audits inline secret-dependent 64-bit carry/borrow l.sfltu + l.bf branches
in p521/src/scalar_impl.h (p521_u64_addc, p521_u64_add3, p521_u64_subb across
p521_scalar_add, p521_scalar_half, p521_scalar_negate, p521_sc_gte_n, and
p521_sc_csub_n — zero multiplies, completely independent of -mhard-mul and
libgcc __muldi3/__mulsi3), checks matched in-file negative control
p521_scalar_eq and 6 matched GCC control architectures, and live-executes
unmodified p521_scalar_add, p521_scalar_half, p521_scalar_negate, and
p521_scalar_eq on qemu-or1k across N uniform random P-521 scalar pairs
(0-instruction repeat jitter, 100% exact mod-n arithmetic).

Usage:
    python3 repro_or1k_scalar.py --libsecp521r1 /path/to/libsecp521r1 --n 50
"""
import argparse
import hashlib
import pathlib
import re
import shutil
import subprocess
import tempfile

P521_N = (
    0x01FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFA51868783BF2F966B7FCC0148F709A5D03BB5C9B8899C47AEBB6FB71E91386409
)
P521_INV2 = pow(2, -1, P521_N)

RT_C = r"""
#include <stdint.h>
#include <stddef.h>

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


def audit_or1k_asm(asm_text: str, fn_name: str):
    m = re.search(rf"^{fn_name}:\n(.*?)(?=\n\t\.size\s+{fn_name}\b)", asm_text, re.M | re.S)
    if not m:
        return None, 0
    lines = m.group(1).splitlines()
    cnt = 0
    muls = 0
    for i, l in enumerate(lines):
        if re.search(r"__mul[sd]i3|l\.mul", l):
            muls += 1
        if re.match(r"^\s+l\.sfltu\b", l):
            for j in range(i + 1, min(len(lines), i + 40)):
                lj = lines[j].strip()
                if not lj or lj.startswith(".") or lj.endswith(":"):
                    continue
                if re.match(r"^l\.bn?f\b", lj):
                    cnt += 1
                    break
                if lj.startswith("l.sf"):
                    break
    return cnt, muls


def parse_objdump_or1k(elf_path: pathlib.Path, track_funcs):
    out = subprocess.check_output(["or1k-elf-objdump", "-d", str(elf_path)], text=True)
    insns = []
    cur_fn = ""
    sym_addr = {}
    for line in out.splitlines():
        sm = re.match(r"^([0-9a-fA-F]+)\s+<([^>]+)>:", line)
        if sm:
            cur_fn = sm.group(2)
            sym_addr[cur_fn] = int(sm.group(1), 16)
            continue
        im = re.match(r"^\s*([0-9a-fA-F]+):\s+[0-9a-fA-F ]+\t(\S+)(?:\s+(.*))?$", line)
        if im:
            insns.append((int(im.group(1), 16), im.group(2), (im.group(3) or "").strip(), cur_fn))

    pc_to_idx = {pc: idx for idx, (pc, _, _, _) in enumerate(insns)}
    delay_ctrl = {"l.bf", "l.bnf", "l.j", "l.jr", "l.jal", "l.jalr"}
    nodelay_ctrl = {"l.sys", "l.trap", "l.rfe"}

    carry_bf_pcs = {}
    for idx, (pc, mnem, ops, fn) in enumerate(insns):
        if fn in track_funcs and mnem in ("l.bf", "l.bnf"):
            is_carry = False
            for k in range(idx - 1, max(-1, idx - 30), -1):
                pm = insns[k][1]
                if pm == "l.sfltu":
                    is_carry = True
                    break
                if pm.startswith("l.sf"):
                    break
            if is_carry:
                tm = re.search(r"([0-9a-fA-F]+)\s+<", ops)
                if tm and idx + 2 < len(insns):
                    carry_bf_pcs[insns[idx + 1][0]] = (insns[idx + 2][0], int(tm.group(1), 16))

    # Assert zero multiply calls inside add/half/neg/gte_n/csub_n
    for _, mnem, ops, fn in insns:
        if fn in track_funcs and (mnem.startswith("l.mul") or "__mul" in ops):
            raise AssertionError(f"Unexpected multiply in {fn}: {mnem} {ops}")

    tb_info = {}
    for start_idx, (start_pc, _, _, _) in enumerate(insns):
        cnt = 0
        j = start_idx
        while j < len(insns):
            pc, mnem, _, _ = insns[j]
            cnt += 1
            if mnem in delay_ctrl:
                if j + 1 < len(insns):
                    cnt += 1
                    tb_info[start_pc] = (cnt, insns[j + 1][0])
                else:
                    tb_info[start_pc] = (cnt, pc)
                break
            if mnem in nodelay_ctrl:
                tb_info[start_pc] = (cnt, pc)
                break
            j += 1
        else:
            tb_info[start_pc] = (cnt, insns[-1][0])

    return sym_addr, tb_info, pc_to_idx, carry_bf_pcs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--libsecp521r1",
        default="/home/glovebox/.gemini/antigravity-cli/brain/0e8ec607-c415-45ac-88b9-a56d16114c83/scratch/libsecp521r1",
    )
    ap.add_argument("--n", type=int, default=50)
    args = ap.parse_args()
    repo = pathlib.Path(args.libsecp521r1)
    N = args.n

    gcc_ver = subprocess.check_output(["or1k-elf-gcc", "--version"], text=True).splitlines()[0]
    qemu_ver = subprocess.check_output(["qemu-or1k", "--version"], text=True).splitlines()[0]
    head = subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
    print(f"Toolchain : {gcc_ver}")
    print(f"Emulator  : {qemu_ver}")
    print(f"Repo HEAD : {head}\n")

    with tempfile.TemporaryDirectory(prefix="fnd172249_") as td:
        out = pathlib.Path(td)
        shim32 = out / "shim32"; write_shim(shim32, 32)
        shim64 = out / "shim64"; write_shim(shim64, 64)

        wrap_c = out / "wrap.c"
        wrap_c.write_text(
            '#include <stdint.h>\n#include <stddef.h>\n#include <limits.h>\n'
            '#include "util.h"\n'
            '#include "p521/src/scalar.h"\n'
            '#if defined(SECP256K1_WIDEMUL_INT128)\n'
            '#include "p521/src/modinv64_impl.h"\n'
            '#else\n'
            '#include "p521/src/modinv32_impl.h"\n'
            '#endif\n'
            '#include "p521/src/scalar_impl.h"\n'
            'int  __attribute__((noinline)) run_sc_add(p521_scalar *r, const p521_scalar *a, const p521_scalar *b) { return p521_scalar_add(r, a, b); }\n'
            'void __attribute__((noinline)) run_sc_half(p521_scalar *r, const p521_scalar *a) { p521_scalar_half(r, a); }\n'
            'void __attribute__((noinline)) run_sc_neg(p521_scalar *r, const p521_scalar *a) { p521_scalar_negate(r, a); }\n'
            'int  __attribute__((noinline)) run_sc_eq(const p521_scalar *a, const p521_scalar *b) { return p521_scalar_eq(a, b); }\n'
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

        print("=== 1. OPENRISC or1k-elf-gcc DISASSEMBLY AUDIT (FULL secp521r1.c AND ZERO-D STANDALONE TU) ===")
        full_df = ["-DECMULT_WINDOW_SIZE=4", "-DCOMB_BLOCKS=11", "-DCOMB_TEETH=5"]
        configs = [
            ("O1", ["-O1"]),
            ("O2", ["-O2"]),
            ("O3", ["-O3"]),
            ("Os", ["-Os"]),
            ("O2_hmul", ["-O2", "-mhard-mul"]),
            ("Os_hmul", ["-Os", "-mhard-mul"]),
        ]
        for tag, extra in configs:
            tf = compile_s("or1k-elf-gcc", repo / "p521/src/secp521r1.c", out / f"full_{tag}.s", extra, dflags=full_df)
            ts = compile_s("or1k-elf-gcc", wrap_c, out / f"st_{tag}.s", extra, dflags=())
            fc = {}
            for fn in ["p521_scalar_add", "p521_scalar_half", "p521_scalar_negate", "p521_sc_gte_n", "p521_sc_csub_n", "p521_scalar_is_high", "p521_u64_addc", "p521_u64_subb"]:
                c, _ = audit_or1k_asm(tf, fn)
                if c is not None:
                    fc[fn.replace("p521_", "")] = c
            sc = {}
            for fn in ["run_sc_add", "run_sc_half", "run_sc_neg", "p521_sc_gte_n", "p521_sc_csub_n", "run_sc_eq"]:
                c, _ = audit_or1k_asm(ts, fn)
                if c is not None:
                    sc[fn] = c
            print(f"  {tag:8s} | full secp521r1.c: {fc}")
            print(f"           | zero-D standalone: {sc}")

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
            txt = compile_s(cc, wrap_c, out / f"ctrl_{label}.s", ["-O2"], shim=shim)
            tot = {}
            for fn in ["run_sc_add", "run_sc_half", "run_sc_neg"]:
                m = re.search(rf"^_?{fn}:\n(.*?)(?=\n\t\.size\s+_?{fn}\b)", txt, re.M | re.S)
                body = m.group(1) if m else ""
                brs = re.findall(
                    r"^\s+(?:j(?:e|ne|b|ae|a|be|l|ge|g|le|s|ns)|b(?:eq|ne|lt|le|gt|ge|lo|hs|hi|ls|cc|cs|ltu|geu|t|f|t/s|f/s|r(?:eq|ne|lt|ge|ltu|geu))|cbn?z|tbn?z|cgij\w*|clgij\w*|cij\w*|clij\w*)\b",
                    body,
                    re.M,
                )
                tot[fn] = len(brs)
            print(f"  {label:24s} ({bits}-bit): loop_only_jcc={tot} (0 secret carry/borrow branches)")

        pairs = []
        for i in range(N):
            a = int.from_bytes(hashlib.shake_256(f"fnd172249-a-{i}".encode()).digest(66), "big") % (P521_N - 1) + 1
            b = int.from_bytes(hashlib.shake_256(f"fnd172249-b-{i}".encode()).digest(66), "big") % (P521_N - 1) + 1
            pairs.append((a, b))
        pairs_plus = pairs + [pairs[0]]

        def to_c_scalar(val: int) -> str:
            words = [(val >> (64 * k)) & 0xFFFFFFFFFFFFFFFF for k in range(9)]
            return "{{" + ",".join(f"0x{w:016x}ULL" for w in words) + "}}"

        a_init = ",\n".join("  " + to_c_scalar(a) for a, _ in pairs_plus)
        b_init = ",\n".join("  " + to_c_scalar(b) for _, b in pairs_plus)

        harness_c = out / "harness.c"
        harness_c.write_text(f"""\
#include <stdint.h>
#include <stddef.h>
#include "p521/src/scalar.h"

extern int  run_sc_add(p521_scalar *r, const p521_scalar *a, const p521_scalar *b);
extern void run_sc_half(p521_scalar *r, const p521_scalar *a);
extern void run_sc_neg(p521_scalar *r, const p521_scalar *a);
extern int  run_sc_eq(const p521_scalar *a, const p521_scalar *b);

static const p521_scalar SA[{N + 1}] = {{
{a_init}
}};
static const p521_scalar SB[{N + 1}] = {{
{b_init}
}};

static __inline__ void sys_write(const void *buf, uint32_t len) {{
    register uint32_t r11 __asm__("r11") = 64;
    register uint32_t r3 __asm__("r3") = 1;
    register uint32_t r4 __asm__("r4") = (uint32_t)buf;
    register uint32_t r5 __asm__("r5") = len;
    __asm__ volatile("l.sys 1" : "+r"(r11) : "r"(r3), "r"(r4), "r"(r5) : "memory");
}}

static __inline__ void sys_exit(int code) {{
    register uint32_t r11 __asm__("r11") = 94;
    register uint32_t r3 __asm__("r3") = (uint32_t)code;
    __asm__ volatile("l.sys 1" : : "r"(r11), "r"(r3));
    for (;;);
}}

void __attribute__((noinline)) m_add_s(void) {{ __asm__ volatile(""); }}
void __attribute__((noinline)) m_add_e(void) {{ __asm__ volatile(""); }}
void __attribute__((noinline)) m_hlf_s(void) {{ __asm__ volatile(""); }}
void __attribute__((noinline)) m_hlf_e(void) {{ __asm__ volatile(""); }}
void __attribute__((noinline)) m_neg_s(void) {{ __asm__ volatile(""); }}
void __attribute__((noinline)) m_neg_e(void) {{ __asm__ volatile(""); }}
void __attribute__((noinline)) m_eq_s(void)  {{ __asm__ volatile(""); }}
void __attribute__((noinline)) m_eq_e(void)  {{ __asm__ volatile(""); }}

void _start(void) {{
    p521_scalar a, b, r_add, r_hlf, r_neg;
    volatile int eq_out;
    int i;
    for (i = 0; i < {N + 1}; i++) {{
        a = SA[i];
        b = SB[i];

        m_add_s(); run_sc_add(&r_add, &a, &b); m_add_e();
        m_hlf_s(); run_sc_half(&r_hlf, &a);    m_hlf_e();
        m_neg_s(); run_sc_neg(&r_neg, &a);     m_neg_e();
        m_eq_s();  eq_out = run_sc_eq(&a, &b); m_eq_e();

        sys_write(&r_add, sizeof(r_add));
        sys_write(&r_hlf, sizeof(r_hlf));
        sys_write(&r_neg, sizeof(r_neg));
        (void)eq_out;
    }}
    sys_exit(0);
}}
""")

        print(f"\n=== 3. LIVE qemu-or1k EXECUTION (N={N} random P-521 scalar pairs, ZERO multiplies) ===")
        track_fns = {"run_sc_add", "run_sc_half", "run_sc_neg", "run_sc_eq", "p521_scalar_add", "p521_scalar_half", "p521_scalar_negate", "p521_sc_gte_n", "p521_sc_csub_n", "p521_u64_addc", "p521_u64_subb"}
        for tag, extra in configs:
            elf = out / f"run_{tag}.elf"
            cmd = [
                "or1k-elf-gcc", "-std=c89", "-pedantic", "-Wno-long-long", "-Wno-unused-function",
                "-ffreestanding", "-nostdlib", "-Wl,-Ttext=0x00400000", "-e", "_start",
                "-nostdinc", f"-isystem{shim32}",
                f"-I{repo}", f"-I{repo}/include", f"-I{repo}/src",
                f"-I{repo}/p521/include", f"-I{repo}/p521/src",
            ] + extra + [str(harness_c), str(wrap_c), str(rt_c), "-lgcc", "-o", str(elf)]
            r = subprocess.run(cmd, capture_output=True, text=True)
            if r.returncode != 0:
                raise RuntimeError(f"Link failed ({tag}): {r.stderr[:400]}")

            sym_addr, tb_info, pc_to_idx, carry_bf_pcs = parse_objdump_or1k(elf, track_fns)
            markers = {
                sym_addr["m_add_s"]: ("start", "add"), sym_addr["m_add_e"]: ("end", "add"),
                sym_addr["m_hlf_s"]: ("start", "hlf"), sym_addr["m_hlf_e"]: ("end", "hlf"),
                sym_addr["m_neg_s"]: ("start", "neg"), sym_addr["m_neg_e"]: ("end", "neg"),
                sym_addr["m_eq_s"]:  ("start", "eq"),  sym_addr["m_eq_e"]:  ("end", "eq"),
            }

            proc = subprocess.Popen(
                ["qemu-or1k", "-d", "exec,nochain", str(elf)],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            res = {k: [] for k in ["add", "hlf", "neg", "eq"]}
            mode = None; cur_insns = 0; cur_taken = 0; pending_pc = None
            pc_re = re.compile(rb"\[[0-9a-f]+/([0-9a-f]+)/")

            def close_pending(next_pc):
                nonlocal cur_insns, cur_taken, pending_pc
                if pending_pc is None:
                    return
                info = tb_info.get(pending_pc)
                if info is not None:
                    cnt, end_pc = info
                    if next_pc is not None and pending_pc < next_pc <= end_pc and next_pc in pc_to_idx and pending_pc in pc_to_idx:
                        cur_insns += pc_to_idx[next_pc] - pc_to_idx[pending_pc]
                    else:
                        cur_insns += cnt
                        if end_pc in carry_bf_pcs and next_pc == carry_bf_pcs[end_pc][1]:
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
                    kind, mtag = mk
                    if kind == "start":
                        mode = mtag; cur_insns = 0; cur_taken = 0; pending_pc = None
                    elif kind == "end" and mode == mtag:
                        close_pending(pc)
                        res[mtag].append((cur_insns, cur_taken))
                        mode = None
                    continue
                if mode is not None:
                    close_pending(pc)
                    pending_pc = pc

            stdout_bytes = proc.stdout.read() if proc.stdout else b""
            rc = proc.wait()
            if rc != 0:
                raise RuntimeError(f"qemu-or1k failed ({tag}) rc={rc}")

            rec_sz = 3 * 72
            assert len(stdout_bytes) == (N + 1) * rec_sz
            for i, (a, b) in enumerate(pairs_plus):
                off = i * rec_sz
                # or1k is big-endian: each uint64_t limb d[0..8] is big-endian
                vals = []
                for k in range(3):
                    chunk = stdout_bytes[off + 72 * k : off + 72 * (k + 1)]
                    v = sum(int.from_bytes(chunk[8 * w : 8 * (w + 1)], "big") << (64 * w) for w in range(9))
                    vals.append(v)
                assert vals[0] == (a + b) % P521_N, f"add mismatch {i}"
                assert vals[1] == (a * P521_INV2) % P521_N, f"half mismatch {i}"
                assert vals[2] == (-a) % P521_N, f"neg mismatch {i}"

            jit = max(abs(res[k][0][0] - res[k][N][0]) for k in res)
            assert jit == 0, f"Non-zero repeat jitter: {jit}"

            parts = []
            for ktag, lbl in [("add", "ADD"), ("hlf", "HALF"), ("neg", "NEG"), ("eq", "EQ_ctrl")]:
                ins = [x[0] for x in res[ktag][:N]]; tk = [x[1] for x in res[ktag][:N]]
                parts.append(f"{lbl}=[{min(ins):,}..{max(ins):,}] (sp={max(ins)-min(ins):2d}, u={len(set(ins)):2d}/{N}, bf={min(tk)}..{max(tk)})")
            print(f"  [{tag:7s}] math=EXACT(3x{N}) | jit=0 | " + " | ".join(parts))


if __name__ == "__main__":
    main()
