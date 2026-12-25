#!/usr/bin/env python3
"""Clean-room live qemu-or1k reproducer for OpenRISC GCC 14.2.0 secret l.sfeq+l.bf
table-scan branches in p521_ecmult_gen (p521/src/ecmult_gen_impl.h:87) and
p521_ecmult_const_table_get (p521/src/ecmult_const_impl.h:52).

Compiles unmodified rbitcoin-org/libsecp521r1 (commit 5576d1da62415864b2046e0e208ad63f89d95258)
with Debian or1k-elf-gcc 14.2.0 -mhard-mul -DSECP256K1_WIDEMUL_INT64 across -O1, -O2, -O3,
-Os, -Oz (and -mcmov controls), and runs bare-metal OpenRISC Linux ELFs under
qemu-or1k -d exec,nochain.

Usage:
  python3 repro_or1k_ecmult_table.py --repo /path/to/libsecp521r1
"""
import argparse, os, re, subprocess, sys, tempfile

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

void *memcpy(void *dst, const void *src, size_t n) {
    unsigned char *d = (unsigned char *)dst;
    const unsigned char *s = (const unsigned char *)src;
    while (n--) *d++ = *s++;
    return dst;
}
void *memmove(void *dst, const void *src, size_t n) {
    unsigned char *d = (unsigned char *)dst;
    const unsigned char *s = (const unsigned char *)src;
    if (d < s) { while (n--) *d++ = *s++; }
    else { while (n--) d[n] = s[n]; }
    return dst;
}
void *memset(void *dst, int c, size_t n) {
    unsigned char *d = (unsigned char *)dst;
    while (n--) *d++ = (unsigned char)c;
    return dst;
}
int memcmp(const void *a, const void *b, size_t n) {
    const unsigned char *x = (const unsigned char *)a, *y = (const unsigned char *)b;
    while (n--) { if (*x != *y) return (int)*x - (int)*y; x++; y++; }
    return 0;
}
void *malloc(size_t n) { (void)n; return NULL; }
void free(void *p) { (void)p; }
void abort(void) { __asm__ volatile("l.ori r11, r0, 94\n l.ori r3, r0, 1\n l.sys 1"); while(1){} }
int fprintf(void *f, const char *s, ...) { (void)f; (void)s; return 0; }
int printf(const char *s, ...) { (void)s; return 0; }
void *stderr = NULL;

#include "include/secp521r1.h"
#include "src/secp521r1.c"
#include "src/precomputed_ecmult.c"
#include "src/precomputed_ecmult_gen.c"

static void sys_write(const char *buf, size_t len) {
    register uint32_t r11 __asm__("r11") = 64;
    register uint32_t r3 __asm__("r3") = 1;
    register const char *r4 __asm__("r4") = buf;
    register size_t r5 __asm__("r5") = len;
    __asm__ volatile("l.sys 1" : "+r"(r3) : "r"(r11), "r"(r4), "r"(r5) : "memory");
}
static void sys_exit(int code) {
    register uint32_t r11 __asm__("r11") = 94;
    register uint32_t r3 __asm__("r3") = (uint32_t)code;
    __asm__ volatile("l.sys 1" : : "r"(r11), "r"(r3));
    while (1) {}
}

__attribute__((noinline)) void mark_start(void) { __asm__ volatile("" ::: "memory"); }
__attribute__((noinline)) void mark_end(void)   { __asm__ volatile("" ::: "memory"); }

__attribute__((noinline)) void run_table_get(p521_ge *r, const p521_ge *pre, int idx) {
    mark_start();
    p521_ecmult_const_table_get(r, pre, idx);
    mark_end();
}
__attribute__((noinline)) void run_cmov(p521_fe *r, const p521_fe *a, int flag) {
    mark_start();
    p521_fe_impl_cmov(r, a, flag);
    mark_end();
}
__attribute__((noinline)) void run_ecmult_gen(const p521_ecmult_gen_context *ctx, p521_gej *r, const p521_scalar *gn) {
    mark_start();
    p521_ecmult_gen(ctx, r, gn);
    mark_end();
}

static p521_ge g_pre[16];
static p521_ecmult_gen_context g_ctx;

void _start(void) {
    p521_ge out_ge;
    p521_gej out_gej;
    p521_fe fa, fb;
    p521_scalar sc;
    int i;

    for (i = 0; i < 16; i++) {
        p521_fe_set_int_unchecked(&g_pre[i].x, i + 1);
        p521_fe_set_int_unchecked(&g_pre[i].y, i + 17);
        g_pre[i].infinity = 0;
    }

    /* 1. Exercise p521_ecmult_const_table_get for all 16 secret indices 0..15 */
    for (i = 16; i < 32; i++) {
        run_table_get(&out_ge, g_pre, i);
    }

    /* 2. Control: p521_fe_impl_cmov for flag = 0 and 1 */
    p521_fe_set_int(&fa, 123);
    p521_fe_set_int(&fb, 456);
    run_cmov(&fa, &fb, 0);
    run_cmov(&fa, &fb, 1);

    /* 3. Exercise p521_ecmult_gen on 4 distinct secret scalars */
    p521_ecmult_gen_context_build(&g_ctx);
    for (i = 0; i < 4; i++) {
        unsigned char b[66];
        int k;
        for (k = 0; k < 66; k++) b[k] = (unsigned char)((i * 37 + k * 13 + 7) & 0xff);
        b[0] &= 1;
        p521_scalar_set_b66(&sc, b, NULL);
        run_ecmult_gen(&g_ctx, &out_gej, &sc);
    }

    /* Verify last output matches g_pre[15] */
    p521_fe_normalize(&out_ge.x);
    if (out_ge.x.n[0] == 16 && !p521_gej_is_infinity(&out_gej)) {
        sys_write("OK\n", 3);
        sys_exit(0);
    }
    sys_exit(2);
}
'''

def run_opt(repo, extra_flags, label):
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
            cfile, "-o", elf, "-lgcc",
        ]
        subprocess.run(cmd, check=True)
        dis = subprocess.check_output(["or1k-elf-objdump", "-d", elf], text=True)

        # Parse disassembly: symbols, instruction sequence, l.sfeq+l.bf & l.cmov per function
        pc_list, pc_to_idx, syms = [], {}, {}
        fn_stats = {}
        cur_fn = None
        for line in dis.splitlines():
            ms = re.match(r'^([0-9a-f]+) <([^>]+)>:', line)
            if ms:
                cur_fn = ms.group(2)
                syms[cur_fn] = int(ms.group(1), 16)
                fn_stats[cur_fn] = {"sfeq": 0, "bf": 0, "cmov": 0, "insns": []}
                continue
            mi = re.match(r'^\s*([0-9a-f]+):\s+(?:[0-9a-f]{2}\s+){4}\s*(.*)$', line)
            if mi:
                pc = int(mi.group(1), 16)
                ins = mi.group(2).strip()
                pc_to_idx[pc] = len(pc_list)
                pc_list.append((pc, ins))
                if cur_fn in fn_stats:
                    fn_stats[cur_fn]["insns"].append((pc, ins))
                    if re.match(r'^l\.sfeq\b', ins): fn_stats[cur_fn]["sfeq"] += 1
                    if re.match(r'^l\.bn?f\b', ins): fn_stats[cur_fn]["bf"] += 1
                    if re.match(r'^l\.cmov\b', ins): fn_stats[cur_fn]["cmov"] += 1

        # Find exact table-scan branch (l.sfeq followed by l.bf/l.bnf in table_get and ecmult_gen)
        def find_table_branch(fn):
            insns = fn_stats.get(fn, {}).get("insns", [])
            hits = []
            for i, (pc, ins) in enumerate(insns):
                if re.match(r'^l\.sfeq\b', ins):
                    for d in (1, 2):
                        if i + d < len(insns):
                            pc2, ins2 = insns[i + d]
                            m = re.match(r'^l\.(bf|bnf)\s+([0-9a-f]+)', ins2)
                            if m:
                                hits.append((pc2, m.group(1), int(m.group(2), 16), pc2 + 8))
                                break
            return hits

        tget_brs = find_table_branch("p521_ecmult_const_table_get")
        egen_brs = find_table_branch("p521_ecmult_gen")

        # Build basic block instruction counts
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
        active, cur_cnt, cur_pcs, pending = False, 0, [], None
        call_counts, call_traces = [], []
        trace_re = re.compile(r'Trace 0:\s+0x[0-9a-f]+\s+\[[0-9a-f]+/([0-9a-f]+)/')
        for raw_line in p.stderr:
            m = trace_re.search(raw_line.decode("latin1"))
            if not m: continue
            pc = int(m.group(1), 16)
            if pending is not None:
                p_pc, p_cnt, p_end = pending
                cur_cnt += (pc_to_idx[pc] - pc_to_idx[p_pc]) if (p_pc < pc <= p_end and pc in pc_to_idx) else p_cnt
                pending = None
            if pc == ms_pc:
                active, cur_cnt, cur_pcs = True, 0, []
            elif pc == me_pc:
                if active:
                    call_counts.append(cur_cnt)
                    call_traces.append(cur_pcs)
                active = False
            if active and pc in block_insns:
                cnt, end_pc = block_insns[pc]
                pending = (pc, cnt, end_pc)
                cur_pcs.append(pc)
        stdout_data = p.stdout.read()
        p.wait()
        assert p.returncode == 0 and stdout_data.strip() == b"OK", f"rc={p.returncode} out={stdout_data!r}"
        assert len(call_traces) == 22, f"Expected 22 calls, got {len(call_traces)}"

        tget_tr, cmov_tr, egen_tr = call_traces[:16], call_traces[16:18], call_traces[18:22]
        tget_cnt, cmov_cnt, egen_cnt = call_counts[:16], call_counts[16:18], call_counts[18:22]

        # Attempt exact recovery of secret index 0..15 directly from qemu-or1k PC trace of p521_ecmult_const_table_get!
        rec_indices = []
        if tget_brs:
            br_pc, op, tgt_pc, ft_pc = tget_brs[0]
            for tr in tget_tr:
                # For each occurrence of br_pc's basic block (or tgt_pc), check whether ft_pc immediately preceded tgt_pc
                # If not-taken, ft_pc is executed before tgt_pc; if taken, ft_pc is skipped!
                dec = []
                prev_was_ft = False
                for pc in tr:
                    if pc == ft_pc:
                        dec.append(False) # fallthrough executed (branch not taken)
                        prev_was_ft = True
                    elif pc == tgt_pc:
                        if not prev_was_ft:
                            dec.append(True) # jumped directly to target (branch taken)
                        prev_was_ft = False
                    else:
                        prev_was_ft = False
                if len(dec) == 15:
                    if op == "bf":
                        rec_indices.append(0 if sum(dec) == 0 else dec.index(True) + 1)
                    else:
                        rec_indices.append(0 if sum(dec) == 15 else dec.index(False) + 1)

        # Check ecmult_gen table-scan branch (exact comb-digit trace divergence across 4 scalars!)
        egen_uniq = len(set(tuple(t) for t in egen_tr))
        tget_uniq = len(set(tuple(t) for t in tget_tr))
        cmov_uniq = len(set(tuple(t) for t in cmov_tr))

        # Recover comb digits from ecmult_gen if l.sfeq+l.bf present!
        egen_comb_rec = 0
        for br_pc, op, tgt_pc, ft_pc in egen_brs:
            # Find the inner comb-table branch (runs 88 * 32 = 2816 times per ecmult_gen!)
            def extract_dec(tr):
                dec = []
                prev_ft = False
                for pc in tr:
                    if pc == ft_pc:
                        dec.append(False)
                        prev_ft = True
                    elif pc == tgt_pc:
                        if not prev_ft:
                            dec.append(True)
                        prev_ft = False
                    else:
                        prev_ft = False
                return dec
            d0 = extract_dec(egen_tr[0])
            if len(d0) == 2816:
                all_digits = []
                for tr in egen_tr:
                    dec = extract_dec(tr)
                    digits = []
                    for step in range(88):
                        chunk = dec[step*32:(step+1)*32]
                        if sum(chunk) == 1: digits.append(chunk.index(True))
                        elif sum(chunk) == 31: digits.append(chunk.index(False))
                    all_digits.append(tuple(digits))
                if all(len(d) == 88 for d in all_digits) and len(set(all_digits)) == 4:
                    egen_comb_rec = 88

        tg_s = fn_stats.get("p521_ecmult_const_table_get", {})
        eg_s = fn_stats.get("p521_ecmult_gen", {})
        print(
            f"{label:15s} | tget: sfeq={tg_s.get('sfeq',0)} cmov={tg_s.get('cmov',0)} "
            f"uniq_tr={tget_uniq:2d}/16 rec_16={rec_indices==list(range(16))} insns={min(tget_cnt)}..{max(tget_cnt)} "
            f"| egen: sfeq={eg_s.get('sfeq',0)} cmov={eg_s.get('cmov',0)} uniq_tr={egen_uniq}/4 comb88_rec={egen_comb_rec}/88 insns={min(egen_cnt)}..{max(egen_cnt)} "
            f"| cmov_ctrl: uniq_tr={cmov_uniq}/2 insns={min(cmov_cnt)}..{max(cmov_cnt)}"
        )

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default="/home/glovebox/.gemini/antigravity-cli/brain/0e8ec607-c415-45ac-88b9-a56d16114c83/scratch/libsecp521r1")
    args = ap.parse_args()
    print("Compiler:", subprocess.check_output(["or1k-elf-gcc", "--version"], text=True).splitlines()[0])
    print("QEMU:    ", subprocess.check_output(["qemu-or1k", "--version"], text=True).splitlines()[0])
    for opt in ["-O1", "-O2", "-O3", "-Os", "-Oz"]:
        run_opt(args.repo, [opt], f"default {opt}")
    for opt in ["-O2", "-Os"]:
        run_opt(args.repo, [opt, "-mcmov"], f"-mcmov {opt}")

if __name__ == "__main__":
    main()
