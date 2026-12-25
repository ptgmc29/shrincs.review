#!/usr/bin/env python3
"""Clean-room live cycle-accurate simavr reproducer for AVR avr-gcc 14.2.0
secret 2-instruction branches (brne .+4 / breq .+4) causing REAL hardware clock-cycle
timing leaks in p521_scalar_negate, p521_scalar_cond_negate, p521_scalar_is_zero,
and p521_scalar_eq (p521/src/scalar_impl.h:486-553) EVEN ON HARDWARE-MUL AVR CORES
(-mmcu=atmega2560, avr6 multilib) across -O1, -O2, -O3, and -Os.

Compiles unmodified rbitcoin-org/libsecp521r1 (commit 5576d1da62415864b2046e0e208ad63f89d95258)
and executes linked atmega2560 ELF firmware live in cycle-accurate libsimavr 1.6,
recording exact 64-bit hardware clock cycles (avr->cycle), instruction counts, and
FNV-1a PC execution-trace hashes across all secret classes (r==0 vs r!=0, flag=0 vs 1,
a==b vs a!=b), contrasted against same-file matched negative control p521_scalar_cmov.

Usage:
  python3 repro_avr_scalar_negate.py --repo /path/to/libsecp521r1
"""
import argparse, pathlib, re, subprocess, tempfile

RUNNER_C = r'''
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <simavr/sim_avr.h>
#include <simavr/sim_elf.h>

int main(int argc, char **argv) {
    if (argc < 5) return 2;
    const char *mcu = argv[1];
    const char *elf = argv[2];
    uint32_t ms_pc = (uint32_t)strtoul(argv[3], NULL, 16);
    uint32_t me_pc = (uint32_t)strtoul(argv[4], NULL, 16);

    elf_firmware_t f = {{0}};
    if (elf_read_firmware(elf, &f) != 0) {
        fprintf(stderr, "elf_read_firmware failed\n");
        return 3;
    }
    avr_t *avr = avr_make_mcu_by_name(mcu);
    if (!avr) {
        fprintf(stderr, "avr_make_mcu_by_name(%s) failed\n", mcu);
        return 4;
    }
    avr->log = LOG_NONE;
    avr_init(avr);
    avr_load_firmware(avr, &f);
    avr->frequency = 16000000;

    int active = 0;
    uint64_t t0 = 0;
    uint64_t pc_hash = 0;
    uint64_t insns = 0;

    uint64_t max_steps = 500000000ULL;
    for (uint64_t step = 0; step < max_steps; step++) {
        uint32_t pc = avr->pc;
        if (active) {
            pc_hash = (pc_hash ^ (uint64_t)pc) * 1099511628211ULL;
            insns++;
        }
        if (pc == ms_pc && !active) {
            active = 1;
            t0 = avr->cycle;
            pc_hash = 14695981039346656037ULL;
            insns = 0;
        } else if (pc == me_pc && active) {
            printf("REC cyc=%llu insns=%llu hash=%016llx\n",
                   (unsigned long long)(avr->cycle - t0),
                   (unsigned long long)insns,
                   (unsigned long long)pc_hash);
            active = 0;
        }
        int state = avr_run(avr);
        if (state == cpu_Done || state == cpu_Crashed) {
            uint8_t status = avr->data[0x3e]; /* GPIOR0 */
            printf("DONE state=%d status=%u total_cycles=%llu\n", state, (unsigned)status, (unsigned long long)avr->cycle);
            return (state == cpu_Done && status == 0xAA) ? 0 : 5;
        }
    }
    fprintf(stderr, "timeout\n");
    return 6;
}
'''

FIRMWARE_C = r'''
#include <avr/io.h>
#include <avr/interrupt.h>
#include <avr/sleep.h>
#include <stdint.h>
#include <stddef.h>
#include <string.h>

#include "assumptions.h"
#include "util.h"
#include "p521/src/modinv32_impl.h"
#include "p521/src/scalar_impl.h"

__attribute__((noinline)) void measure_start(void) { __asm__ volatile("nop" ::: "memory"); }
__attribute__((noinline)) void measure_end(void)   { __asm__ volatile("nop" ::: "memory"); }

static volatile int g_sink;

__attribute__((noinline))
int wrap_cond_neg(p521_scalar *r, int flag) {
    int res;
    measure_start();
    res = p521_scalar_cond_negate(r, flag);
    g_sink = res;
    measure_end();
    return res;
}

__attribute__((noinline))
void wrap_neg(p521_scalar *r, const p521_scalar *a) {
    measure_start();
    p521_scalar_negate(r, a);
    measure_end();
}

__attribute__((noinline))
int wrap_is_zero(const p521_scalar *a) {
    int res;
    measure_start();
    res = p521_scalar_is_zero(a);
    g_sink = res;
    measure_end();
    return res;
}

__attribute__((noinline))
int wrap_eq(const p521_scalar *a, const p521_scalar *b) {
    int res;
    measure_start();
    res = p521_scalar_eq(a, b);
    g_sink = res;
    measure_end();
    return res;
}

__attribute__((noinline))
void wrap_cmov(p521_scalar *r, const p521_scalar *a, int flag) {
    measure_start();
    p521_scalar_cmov(r, a, flag);
    measure_end();
}

static p521_scalar g_zero, g_one, g_two, g_tmp;

int main(void) {
    int ok = 1;
    int k, rep;

    p521_scalar_set_int(&g_zero, 0);
    p521_scalar_set_int(&g_one, 1);
    p521_scalar_set_int(&g_two, 2);

    /* 1. p521_scalar_cond_negate: 4 combos (r in {0, 1}) x (flag in {0, 1}) x 2 reps */
    for (k = 0; k < 4; k++) {
        volatile int vf = k & 1;
        for (rep = 0; rep < 2; rep++) {
            g_tmp = (k < 2) ? g_zero : g_one;
            int ret = wrap_cond_neg(&g_tmp, vf);
            if (ret != (vf ? -1 : 1)) ok = 0;
            if (k < 2 && g_tmp.d[0] != 0) ok = 0;
            if (k == 2 && g_tmp.d[0] != 1) ok = 0;
            if (k == 3 && g_tmp.d[0] != (p521_sc_n[0] - 1)) ok = 0;
        }
    }

    /* 2. p521_scalar_negate: (a in {0, 1}) x 2 reps */
    for (k = 0; k < 2; k++) {
        for (rep = 0; rep < 2; rep++) {
            wrap_neg(&g_tmp, (k == 0) ? &g_zero : &g_one);
            if (k == 0 && g_tmp.d[0] != 0) ok = 0;
            if (k == 1 && g_tmp.d[0] != (p521_sc_n[0] - 1)) ok = 0;
        }
    }

    /* 3. p521_scalar_is_zero: (a in {0, 1}) x 2 reps */
    for (k = 0; k < 2; k++) {
        for (rep = 0; rep < 2; rep++) {
            int z = wrap_is_zero((k == 0) ? &g_zero : &g_one);
            if (z != (k == 0 ? 1 : 0)) ok = 0;
        }
    }

    /* 4. p521_scalar_eq: (equal vs unequal) x 2 reps */
    for (k = 0; k < 2; k++) {
        for (rep = 0; rep < 2; rep++) {
            int eq = wrap_eq(&g_one, (k == 0) ? &g_one : &g_two);
            if (eq != (k == 0 ? 1 : 0)) ok = 0;
        }
    }

    /* 5. Same-file matched negative control: p521_scalar_cmov (flag in {0, 1}) x 2 reps */
    for (k = 0; k < 2; k++) {
        volatile int vf = k;
        for (rep = 0; rep < 2; rep++) {
            g_tmp = g_one;
            wrap_cmov(&g_tmp, &g_two, vf);
            if (g_tmp.d[0] != (uint64_t)(vf ? 2 : 1)) ok = 0;
        }
    }

    GPIOR0 = ok ? 0xAA : 0x55;
    cli();
    sleep_cpu();
    return 0;
}
'''

def get_sym_addr(elf, sym):
    out = subprocess.check_output(["avr-nm", elf], text=True)
    for line in out.splitlines():
        parts = line.split()
        if len(parts) == 3 and parts[2] == sym:
            return parts[0]
    raise RuntimeError(f"Symbol {sym} not found in {elf}")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    args = ap.parse_args()
    repo = pathlib.Path(args.repo).resolve()

    ver = subprocess.check_output(["avr-gcc", "--version"], text=True).splitlines()[0]
    print(f"Compiler: {ver}")

    with tempfile.TemporaryDirectory() as td:
        tdp = pathlib.Path(td)
        runner_c = tdp / "runner.c"
        runner_bin = tdp / "runner"
        runner_c.write_text(RUNNER_C)
        subprocess.check_call(["gcc", "-O2", str(runner_c), "-lsimavr", "-o", str(runner_bin)])

        fw_c = tdp / "fw.c"
        fw_c.write_text(FIRMWARE_C)

        for opt in ["-O1", "-O2", "-O3", "-Os"]:
            elf = tdp / f"scneg_atmega2560_{opt[1:]}.elf"
            cmd = [
                "avr-gcc", "-mmcu=atmega2560", opt,
                f"-I{repo / 'src'}", f"-I{repo / 'include'}", f"-I{repo}",
                "-DSECP256K1_WIDEMUL_INT64", "-DECMULT_WINDOW_SIZE=2",
                str(fw_c), "-o", str(elf),
            ]
            subprocess.check_call(cmd)

            ms = get_sym_addr(str(elf), "measure_start")
            me = get_sym_addr(str(elf), "measure_end")
            out = subprocess.check_output([str(runner_bin), "atmega2560", str(elf), ms, me], text=True)
            recs = [(int(m.group(1)), int(m.group(2)), m.group(3))
                    for m in re.finditer(r"^REC cyc=(\d+) insns=(\d+) hash=([0-9a-f]+)$", out, re.M)]
            assert len(recs) == 24, f"Expected 24 records, got {len(recs)}"
            vals = []
            for i in range(12):
                assert recs[2*i] == recs[2*i+1], f"Repeat jitter on pair {i}: {recs[2*i]} vs {recs[2*i+1]}"
                vals.append(recs[2*i])

            def fmt(arr):
                c = [v[0] for v in arr]
                ins = [v[1] for v in arr]
                h = [v[2] for v in arr]
                return f"cyc={min(c)}..{max(c)}(sp={max(c)-min(c)}),ins={min(ins)}..{max(ins)}(sp={max(ins)-min(ins)}),tr={len(set(h))}/{len(arr)}"

            print(
                f"atmega2560 {opt} | CNEG(4): {fmt(vals[0:4])} | NEG(2): {fmt(vals[4:6])} | "
                f"IS0(2): {fmt(vals[6:8])} | EQ(2): {fmt(vals[8:10])} | CMOV(2): {fmt(vals[10:12])}"
            )

if __name__ == "__main__":
    main()
