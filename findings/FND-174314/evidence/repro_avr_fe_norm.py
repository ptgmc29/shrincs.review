#!/usr/bin/env python3
"""Clean-room live cycle-accurate simavr reproducer for AVR avr-gcc 14.2.0
secret equality branches (breq) in 21x25 p521_fe_impl_normalize and
p521_fe_impl_normalizes_to_zero (p521/src/field_21x25_impl.h) EVEN ON
HARDWARE-MUL AVR CORES (-mmcu=atmega2560, avr6 multilib) across -O1, -O2, -O3, -Os.

Compiles unmodified rbitcoin-org/libsecp521r1 (commit 5576d1da62415864b2046e0e208ad63f89d95258)
and executes the linked atmega2560 ELF firmware live in libsimavr 1.6,
recording exact 64-bit hardware clock cycles (avr->cycle), instruction counts,
and FNV-1a PC execution-trace hashes across inputs spanning all branch classes
(0, 1, p-1, p, p+1, 2p), contrasted against same-file matched negative control
p521_fe_impl_normalize_weak.

Usage:
  python3 repro_avr_fe_norm.py --repo /path/to/libsecp521r1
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
#include "p521/src/field_impl.h"

__attribute__((noinline)) void measure_start(void) { __asm__ volatile("nop" ::: "memory"); }
__attribute__((noinline)) void measure_end(void)   { __asm__ volatile("nop" ::: "memory"); }

static volatile int g_sink;

__attribute__((noinline))
void wrap_norm(p521_fe *r) {
    measure_start();
    p521_fe_impl_normalize(r);
    measure_end();
}

__attribute__((noinline))
int wrap_n0(const p521_fe *r) {
    int res;
    measure_start();
    res = p521_fe_impl_normalizes_to_zero(r);
    g_sink = res;
    measure_end();
    return res;
}

__attribute__((noinline))
void wrap_nweak(p521_fe *r) {
    measure_start();
    p521_fe_impl_normalize_weak(r);
    measure_end();
}

static p521_fe g_fe;

/* 6 vectors covering all equality classes:
 * 0: 0
 * 1: 1 (low limbs != M, top != TOPM)
 * 2: (2^521 - 1) - 1 = p - 1 (all limbs M except n[0] = M-1)
 * 3: 2^521 - 1 = p (all low limbs == M AND top == TOPM -> reduces to 0!)
 * 4: (2^521 - 1) + 1 = p + 1 (n[0] = M+1 -> weak reduces to 1)
 * 5: 0x01ffffff on low limbs, 0 on top (low == M, top != TOPM)
 */
static void make_fe(p521_fe *f, int kind) {
    int i;
    memset(f, 0, sizeof(*f));
    if (kind == 0) {
        /* 0 */
    } else if (kind == 1) {
        f->n[0] = 1;
    } else if (kind == 2) {
        for (i = 0; i < 20; i++) f->n[i] = 0x01ffffffUL;
        f->n[0] = 0x01fffffeUL;
        f->n[20] = 0x001fffffUL;
    } else if (kind == 3) {
        for (i = 0; i < 20; i++) f->n[i] = 0x01ffffffUL;
        f->n[20] = 0x001fffffUL;
    } else if (kind == 4) {
        for (i = 0; i < 20; i++) f->n[i] = 0x01ffffffUL;
        f->n[0] = 0x02000000UL;
        f->n[20] = 0x001fffffUL;
    } else {
        for (i = 0; i < 20; i++) f->n[i] = 0x01ffffffUL;
        f->n[20] = 0;
    }
}

int main(void) {
    int ok = 1;
    int k, rep, i;

    /* 1. p521_fe_impl_normalize across 6 classes x 2 reps */
    for (k = 0; k < 6; k++) {
        for (rep = 0; rep < 2; rep++) {
            make_fe(&g_fe, k);
            wrap_norm(&g_fe);
            if (k == 0 || k == 3) {
                for (i = 0; i < 21; i++) if (g_fe.n[i] != 0) ok = 0;
            } else if (k == 1 || k == 4) {
                if (g_fe.n[0] != 1) ok = 0;
                for (i = 1; i < 21; i++) if (g_fe.n[i] != 0) ok = 0;
            }
        }
    }

    /* 2. p521_fe_impl_normalizes_to_zero across 6 classes x 2 reps */
    for (k = 0; k < 6; k++) {
        for (rep = 0; rep < 2; rep++) {
            make_fe(&g_fe, k);
            int z = wrap_n0(&g_fe);
            int exp = (k == 0 || k == 3) ? 1 : 0;
            if (z != exp) ok = 0;
        }
    }

    /* 3. Same-file matched negative control: p521_fe_impl_normalize_weak across 6 classes x 2 reps */
    for (k = 0; k < 6; k++) {
        for (rep = 0; rep < 2; rep++) {
            make_fe(&g_fe, k);
            wrap_nweak(&g_fe);
            if (k == 0 && g_fe.n[0] != 0) ok = 0;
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

def count_secret_breq(elf, wrap_sym, inner_sym):
    dis = subprocess.check_output(["avr-objdump", "-d", f"--disassemble={wrap_sym}", elf], text=True)
    n = len(re.findall(r"\b(breq|brne)\s+\.\+\d+\b", dis))
    if n == 0:
        dis2 = subprocess.check_output(["avr-objdump", "-d", f"--disassemble={inner_sym}", elf], text=True)
        n = len(re.findall(r"\b(breq|brne)\s+\.\+\d+\b", dis2))
    return n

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
            elf = tdp / f"norm_atmega2560_{opt[1:]}.elf"
            cmd = [
                "avr-gcc", "-mmcu=atmega2560", opt,
                f"-I{repo / 'src'}", f"-I{repo / 'include'}", f"-I{repo}",
                "-DSECP256K1_WIDEMUL_INT64", "-DECMULT_WINDOW_SIZE=2",
                str(fw_c), "-o", str(elf),
            ]
            subprocess.check_call(cmd)

            bn = count_secret_breq(str(elf), "wrap_norm", "p521_fe_impl_normalize")
            b0 = count_secret_breq(str(elf), "wrap_n0", "p521_fe_impl_normalizes_to_zero")
            bw = count_secret_breq(str(elf), "wrap_nweak", "p521_fe_impl_normalize_weak")

            ms = get_sym_addr(str(elf), "measure_start")
            me = get_sym_addr(str(elf), "measure_end")
            out = subprocess.check_output([str(runner_bin), "atmega2560", str(elf), ms, me], text=True)
            recs = [(int(m.group(1)), int(m.group(2)), m.group(3))
                    for m in re.finditer(r"^REC cyc=(\d+) insns=(\d+) hash=([0-9a-f]+)$", out, re.M)]
            assert len(recs) == 36, f"Expected 36 records, got {len(recs)}"
            vals = []
            for i in range(18):
                assert recs[2*i] == recs[2*i+1], f"Repeat jitter on pair {i}: {recs[2*i]} vs {recs[2*i+1]}"
                vals.append(recs[2*i])

            norm = vals[0:6]
            n0 = vals[6:12]
            nw = vals[12:18]
            def fmt(arr):
                c = [v[0] for v in arr]
                ins = [v[1] for v in arr]
                h = [v[2] for v in arr]
                return f"cyc={min(c)}..{max(c)}(sp={max(c)-min(c)}),ins={min(ins)}..{max(ins)}(sp={max(ins)-min(ins)}),tr={len(set(h))}/6"
            print(f"atmega2560 {opt} | br(norm/n0/nw)={bn}/{b0}/{bw} | NORM: {fmt(norm)} | N0: {fmt(n0)} | NWEAK: {fmt(nw)}")

if __name__ == "__main__":
    main()
