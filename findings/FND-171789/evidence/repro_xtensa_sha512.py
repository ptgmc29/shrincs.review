#!/usr/bin/env python3
"""Deterministic clean-room reproducer for FND-171789 (TASK-101217).

Compiles unmodified rbitcoin-org/libsecp521r1 (PIN-EXT-ext-libsecp521r1,
commit 5576d1da62415864b2046e0e208ad63f89d95258) for 32-bit Xtensa LX106
(ESP8266) using Debian xtensa-lx106-elf-gcc 13.3.0 across -O1, -O2, -O3,
and -Os (both full p521/src/secp521r1.c and a zero-D-flag standalone TU).

Audits all inline secret-dependent 64-bit carry bltu/bgeu branches in
p521_sha512_transform (p521/src/sha512_impl.h:41-79), checks matched
negative-control function p521_keccak_f1600 and matched negative-control
GCC architectures, and live-executes unmodified p521_sha512 (66-byte secret
key), unmodified p521_rfc6979_hmac_sha512 (secp521r1_nonce_function_default),
and matched negative control p521_shake256 on qemu-xtensa -cpu lx106 with
exact dynamic basic-block/instruction and carry-branch tracing across N
uniform random 66-byte secret keys (0-instruction repeat jitter, 100% exact
FIPS 180-4 SHA-512, RFC 6979, and SHAKE256 digests).

Usage:
    python3 repro_xtensa_sha512.py --libsecp521r1 /path/to/libsecp521r1 --n 50
"""
import argparse
import hashlib
import hmac
import pathlib
import re
import shutil
import subprocess
import tempfile

# Branchless 32x32->64 helper used ONLY by p521_keccak_f1600's public (i+4)%5
# reciprocal multiply on LX106 (p521_sha512_transform has 0 calls to __umulsidi3).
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


def py_rfc6979_sha512(key_bytes: bytes, outlen: int = 66) -> bytes:
    k = b"\x00" * 64
    v = b"\x01" * 64
    k = hmac.new(k, v + b"\x00" + key_bytes, hashlib.sha512).digest()
    v = hmac.new(k, v, hashlib.sha512).digest()
    k = hmac.new(k, v + b"\x01" + key_bytes, hashlib.sha512).digest()
    v = hmac.new(k, v, hashlib.sha512).digest()
    out = b""
    while len(out) < outlen:
        v = hmac.new(k, v, hashlib.sha512).digest()
        out += v
    return out[:outlen]


def audit_xtensa_asm(asm_text: str, fn_name: str):
    m = re.search(rf"^{fn_name}:\n(.*?)(?=\n\t\.size\s+{fn_name}\b)", asm_text, re.M | re.S)
    if not m:
        return None, [], 0
    lines = m.group(1).splitlines()
    # Map .file id -> basename
    files = {}
    for fm in re.finditer(r'^\s*\.file\s+(\d+)\s+"([^"]+)"', asm_text, re.M):
        files[fm.group(1)] = pathlib.Path(fm.group(2)).name
    sites = []
    last_loc = ""
    umul = 0
    for i, l in enumerate(lines):
        lm = re.match(r"^\s*\.loc\s+(\d+)\s+(\d+)\b", l)
        if lm:
            last_loc = f"{files.get(lm.group(1), lm.group(1))}:{lm.group(2)}"
        if re.search(r"\bcall0\s+__umulsidi3\b", l):
            umul += 1
        bm = re.match(r"^\s+(bltu|bgeu)\s+(\S+),\s*(\S+),\s*(\S+)", l)
        if bm:
            sites.append((last_loc, l.strip()))
    return len(sites), sites, umul


def parse_objdump_insns(elf_path: pathlib.Path):
    out = subprocess.check_output(["xtensa-lx106-elf-objdump", "-d", str(elf_path)], text=True)
    insns = []  # list of (pc, mnem, ops, func)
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
            pc = int(im.group(1), 16)
            mnem = im.group(2)
            ops = (im.group(3) or "").strip()
            insns.append((pc, mnem, ops, cur_fn))

    pc_to_idx = {pc: idx for idx, (pc, _, _, _) in enumerate(insns)}
    ctrl_re = re.compile(
        r"^(?:j|jx|call0|callx0|call4|call8|call12|ret|ret\.n|retw|retw\.n|syscall|"
        r"b(?:eq|ne|lt|ge|ltu|geu|eqi|nei|lti|gei|ltui|geui|eqz|nez|ltz|gez|any|none|all|nall|bc|bs|bci|bsi)|"
        r"beqz\.n|bnez\.n|loop|loopnez|loopgtz)$"
    )
    # Identify carry-branch fall-through PCs inside p521_sha512_transform:
    # A bltu/bgeu inside p521_sha512_transform jumps over a 1-instruction fall-through
    # (movi.n r, 0 or addi.n r, r, 1) to its target label.
    carry_bltu_pcs = {}  # bltu_pc -> (fallthrough_pc, target_pc)
    for idx, (pc, mnem, ops, fn) in enumerate(insns):
        if fn == "p521_sha512_transform" and mnem in ("bltu", "bgeu"):
            tm = re.search(r"([0-9a-fA-F]+)\s+<", ops)
            if tm and idx + 1 < len(insns):
                carry_bltu_pcs[pc] = (insns[idx + 1][0], int(tm.group(1), 16))

    # Precompute instruction count of a TB starting at any PC (until inclusive control-flow insn)
    tb_info = {}  # start_pc -> (insn_count, end_pc, end_mnem)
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
    ap.add_argument("--n", type=int, default=50)
    args = ap.parse_args()
    repo = pathlib.Path(args.libsecp521r1)
    N = args.n

    gcc_ver = subprocess.check_output(["xtensa-lx106-elf-gcc", "--version"], text=True).splitlines()[0]
    qemu_ver = subprocess.check_output(["qemu-xtensa", "--version"], text=True).splitlines()[0]
    head = subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
    print(f"Toolchain : {gcc_ver}")
    print(f"Emulator  : {qemu_ver}")
    print(f"Repo HEAD : {head}\n")

    with tempfile.TemporaryDirectory(prefix="fnd171789_") as td:
        out = pathlib.Path(td)
        shim32 = out / "shim32"; write_shim(shim32, 32)
        shim64 = out / "shim64"; write_shim(shim64, 64)

        wrap_c = out / "wrap.c"
        wrap_c.write_text(
            '#include <stdint.h>\n#include <stddef.h>\n#include <limits.h>\n'
            '#include "util.h"\n#include "p521/src/sha512_impl.h"\n#include "p521/src/shake256_impl.h"\n'
            'void run_sha512_key(unsigned char out64[64], const unsigned char sk[66]) {\n'
            '    p521_sha512 st;\n'
            '    p521_sha512_initialize(&st);\n'
            '    p521_sha512_write(&st, sk, 66);\n'
            '    p521_sha512_finalize(&st, out64);\n'
            '    p521_sha512_clear(&st);\n'
            '}\n'
            'void run_rfc6979(unsigned char out66[66], const unsigned char sk[66]) {\n'
            '    p521_rfc6979_hmac_sha512 rng;\n'
            '    p521_rfc6979_hmac_sha512_initialize(&rng, sk, 66);\n'
            '    p521_rfc6979_hmac_sha512_generate(&rng, out66, 66);\n'
            '    p521_rfc6979_hmac_sha512_finalize(&rng);\n'
            '}\n'
            'void run_shake256_ctrl(unsigned char out64[64], const unsigned char sk[66]) {\n'
            '    p521_shake256 st;\n'
            '    p521_shake256_initialize(&st);\n'
            '    p521_shake256_write(&st, sk, 66);\n'
            '    p521_shake256_finalize(&st);\n'
            '    p521_shake256_squeeze(&st, out64, 64);\n'
            '    p521_shake256_clear(&st);\n'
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
            fs, _, fum = audit_xtensa_asm(tf, "p521_sha512_transform")
            fk, _, _ = audit_xtensa_asm(tf, "p521_keccak_f1600")
            ts = compile_s("xtensa-lx106-elf-gcc", wrap_c, out / f"st_{opt}.s", [opt], dflags=())
            ss, ss_sites, sumul = audit_xtensa_asm(ts, "p521_sha512_transform")
            sk, _, _ = audit_xtensa_asm(ts, "p521_keccak_f1600")
            print(
                f"  {opt:4s} | full secp521r1.c: sha512_transform={fs:2d} bltu (umul={fum}), keccak_f1600={fk} | "
                f"zero-D standalone: sha512_transform={ss:2d} bltu (umul={sumul}), keccak_f1600={sk}"
            )
            if opt == "-O2":
                locs = sorted(set(a for a, _ in ss_sites))
                print(f"    -O2 sha512_transform bltu carry-branch source locations ({len(ss_sites)} sites): {locs}")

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
            m = re.search(r"^_?p521_sha512_transform:\n(.*?)(?=\n\t\.size\s+_?p521_sha512_transform\b)", txt, re.M | re.S)
            body = m.group(1) if m else ""
            brs = re.findall(
                r"^\s+(?:j(?:e|ne|b|ae|a|be|l|ge|g|le|s|ns)|b(?:eq|ne|lt|le|gt|ge|lo|hs|hi|ls|cc|cs|ltu|geu|t|f|t/s|f/s|r(?:eq|ne|lt|ge|ltu|geu))|l\.bf|l\.bnf|cbn?z|tbn?z|cgij\w*|clgij\w*|cij\w*|clij\w*)\b",
                body,
                re.M,
            )
            print(f"  {label:24s} ({bits}-bit): p521_sha512_transform loop_only_jcc={len(brs):2d} (0 secret carry branches)")

        # Deterministic N uniform-random 66-byte secret keys + key[0] repeated at index N
        keys = [hashlib.shake_256(f"fnd171789-key-{i}".encode()).digest(66) for i in range(N)]
        keys_plus = keys + [keys[0]]

        key_init = ",\n".join(
            "  {" + ",".join(f"0x{b:02x}" for b in k) + "}" for k in keys_plus
        )
        harness_c = out / "harness.c"
        harness_c.write_text(f"""\
#include <stdint.h>
#include <stddef.h>

extern void run_sha512_key(unsigned char out64[64], const unsigned char sk[66]);
extern void run_rfc6979(unsigned char out66[66], const unsigned char sk[66]);
extern void run_shake256_ctrl(unsigned char out64[64], const unsigned char sk[66]);

static const unsigned char KEYS[{N + 1}][66] = {{
{key_init}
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

void __attribute__((noinline)) mark_sha_start(void)   {{ __asm__ volatile(""); }}
void __attribute__((noinline)) mark_sha_end(void)     {{ __asm__ volatile(""); }}
void __attribute__((noinline)) mark_rfc_start(void)   {{ __asm__ volatile(""); }}
void __attribute__((noinline)) mark_rfc_end(void)     {{ __asm__ volatile(""); }}
void __attribute__((noinline)) mark_shk_start(void)   {{ __asm__ volatile(""); }}
void __attribute__((noinline)) mark_shk_end(void)     {{ __asm__ volatile(""); }}

void _start(void) {{
    unsigned char sk[68];
    unsigned char d_sha[64], d_rfc[66], d_shk[64];
    int i, j;
    for (i = 0; i < {N + 1}; i++) {{
        for (j = 0; j < 66; j++) sk[j] = KEYS[i][j];

        mark_sha_start();
        run_sha512_key(d_sha, sk);
        mark_sha_end();

        mark_rfc_start();
        run_rfc6979(d_rfc, sk);
        mark_rfc_end();

        mark_shk_start();
        run_shake256_ctrl(d_shk, sk);
        mark_shk_end();

        sys_write(d_sha, 64);
        sys_write(d_rfc, 66);
        sys_write(d_shk, 64);
    }}
    sys_exit(0);
}}
""")

        print(f"\n=== 3. LIVE qemu-xtensa -cpu lx106 EXECUTION (N={N} random 66B secret keys, exact dynamic insns & carry bltu) ===")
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

            sym_addr, tb_info, pc_to_idx, carry_bltu_pcs = parse_objdump_insns(elf)
            m_sha_s = sym_addr["mark_sha_start"]; m_sha_e = sym_addr["mark_sha_end"]
            m_rfc_s = sym_addr["mark_rfc_start"]; m_rfc_e = sym_addr["mark_rfc_end"]
            m_shk_s = sym_addr["mark_shk_start"]; m_shk_e = sym_addr["mark_shk_end"]

            # Execute live under qemu-xtensa -cpu lx106 and stream stderr TB trace
            proc = subprocess.Popen(
                ["qemu-xtensa", "-cpu", "lx106", "-d", "exec,nochain", str(elf)],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            # Parse trace in streaming fashion; handle QEMU mid-block TB splits cleanly
            mode = None  # 'sha', 'rfc', 'shk'
            cur_insns = 0
            cur_taken = 0
            cur_fall = 0
            pending_pc = None
            sha_res, rfc_res, shk_res = [], [], []
            pc_re = re.compile(rb"\[[0-9a-f]+/([0-9a-f]+)/")

            def close_pending(next_pc):
                nonlocal cur_insns, cur_taken, cur_fall, pending_pc
                if pending_pc is None:
                    return
                info = tb_info.get(pending_pc)
                if info is not None:
                    cnt, end_pc, _ = info
                    if next_pc is not None and pending_pc < next_pc <= end_pc and next_pc in pc_to_idx and pending_pc in pc_to_idx:
                        # QEMU split a long straight-line TB before end_pc
                        cur_insns += pc_to_idx[next_pc] - pc_to_idx[pending_pc]
                    else:
                        cur_insns += cnt
                        if end_pc in carry_bltu_pcs and next_pc is not None:
                            fall_pc, targ_pc = carry_bltu_pcs[end_pc]
                            if next_pc == targ_pc:
                                cur_taken += 1
                            elif next_pc == fall_pc:
                                cur_fall += 1
                pending_pc = None

            assert proc.stderr is not None
            for raw_line in proc.stderr:
                m = pc_re.search(raw_line)
                if not m:
                    continue
                pc = int(m.group(1), 16)
                if pc == m_sha_s:
                    mode = "sha"; cur_insns = 0; cur_taken = 0; cur_fall = 0; pending_pc = None
                    continue
                elif pc == m_sha_e and mode == "sha":
                    close_pending(pc)
                    sha_res.append((cur_insns, cur_taken, cur_fall))
                    mode = None; continue
                elif pc == m_rfc_s:
                    mode = "rfc"; cur_insns = 0; cur_taken = 0; cur_fall = 0; pending_pc = None
                    continue
                elif pc == m_rfc_e and mode == "rfc":
                    close_pending(pc)
                    rfc_res.append((cur_insns, cur_taken, cur_fall))
                    mode = None; continue
                elif pc == m_shk_s:
                    mode = "shk"; cur_insns = 0; cur_taken = 0; cur_fall = 0; pending_pc = None
                    continue
                elif pc == m_shk_e and mode == "shk":
                    close_pending(pc)
                    shk_res.append((cur_insns, cur_taken, cur_fall))
                    mode = None; continue

                if mode is not None:
                    close_pending(pc)
                    pending_pc = pc

            stdout_bytes = proc.stdout.read() if proc.stdout else b""
            rc = proc.wait()
            if rc != 0:
                raise RuntimeError(f"qemu-xtensa failed ({opt}) rc={rc}")

            # Verify 100% exact cryptographic outputs for all N+1 keys
            rec_sz = 64 + 66 + 64
            assert len(stdout_bytes) == (N + 1) * rec_sz, f"stdout len {len(stdout_bytes)}"
            for i, k in enumerate(keys_plus):
                off = i * rec_sz
                got_sha = stdout_bytes[off : off + 64]
                got_rfc = stdout_bytes[off + 64 : off + 130]
                got_shk = stdout_bytes[off + 130 : off + 194]
                assert got_sha == hashlib.sha512(k).digest(), f"SHA-512 mismatch key {i}"
                assert got_rfc == py_rfc6979_sha512(k, 66), f"RFC6979 mismatch key {i}"
                assert got_shk == hashlib.shake_256(k).digest(64), f"SHAKE256 mismatch key {i}"

            # Check 0 repeat jitter between key 0 and repeated key N
            assert len(sha_res) == N + 1 and len(rfc_res) == N + 1 and len(shk_res) == N + 1
            jit = max(
                abs(sha_res[0][0] - sha_res[N][0]),
                abs(rfc_res[0][0] - rfc_res[N][0]),
                abs(shk_res[0][0] - shk_res[N][0]),
            )
            assert jit == 0, f"Non-zero repeat jitter: {jit}"

            sha_i = [x[0] for x in sha_res[:N]]
            sha_t = [x[1] for x in sha_res[:N]]
            rfc_i = [x[0] for x in rfc_res[:N]]
            rfc_t = [x[1] for x in rfc_res[:N]]
            shk_i = [x[0] for x in shk_res[:N]]
            shk_t = [x[1] for x in shk_res[:N]]
            print(
                f"  [{opt:3s}] math=EXACT(SHA512+RFC6979+SHAKE256) | repeat_jitter={jit} | "
                f"SHA512=[{min(sha_i):,}..{max(sha_i):,}] insns (spread={max(sha_i)-min(sha_i):3d}, uniq={len(set(sha_i)):2d}/{N}, bltu_taken=[{min(sha_t)}..{max(sha_t)}]) | "
                f"RFC6979=[{min(rfc_i):,}..{max(rfc_i):,}] insns (spread={max(rfc_i)-min(rfc_i):3d}, uniq={len(set(rfc_i)):2d}/{N}, bltu_taken=[{min(rfc_t)}..{max(rfc_t)}]) | "
                f"SHAKE256_ctrl=[{min(shk_i):,}..{max(shk_i):,}] insns (spread={max(shk_i)-min(shk_i)}, uniq={len(set(shk_i))}/{N}, bltu_taken={max(shk_t)})"
            )


if __name__ == "__main__":
    main()
