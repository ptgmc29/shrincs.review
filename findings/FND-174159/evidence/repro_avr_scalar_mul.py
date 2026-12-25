#!/usr/bin/env python3
"""Clean-room live cycle-accurate simavr reproducer for AVR avr-gcc 14.2.0
bit-branching libgcc.a __muldi3 (brcc per multiplier bit) in p521_scalar_mul
(via p521_mul_acc / p521_mul64) and p521_scalar_set_b66_wide
(p521/src/scalar_impl.h:105-207, 288-332).

Compiles unmodified rbitcoin-org/libsecp521r1 (commit 5576d1da62415864b2046e0e208ad63f89d95258)
for AVR without hardware MUL (-mmcu=at90usb162, avr35 multilib) across -O1, -O2, -O3, -Os
and hardware-MUL A/B control (-mmcu=atmega2560, avr6 multilib, __umulsidi3),
links real AVR ELF firmware, and executes live in cycle-accurate libsimavr 1.6
recording exact 64-bit hardware clock cycles (avr->cycle) with 0 repeat jitter.

Usage:
  python3 repro_avr_scalar_mul.py --repo /path/to/libsecp521r1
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
    uint64_t max_steps = 900000000ULL;
    for (uint64_t step = 0; step < max_steps; step++) {
        uint32_t pc = avr->pc;
        if (pc == ms_pc && !active) {
            active = 1;
            t0 = avr->cycle;
        } else if (pc == me_pc && active) {
            printf("CYC %llu\n", (unsigned long long)(avr->cycle - t0));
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

FW_MACC_C = r'''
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

__attribute__((noinline)) void measure_start(void) { __asm__ volatile("nop"); }
__attribute__((noinline)) void measure_end(void)   { __asm__ volatile("nop"); }

__attribute__((noinline))
static void wrap_mul_acc(uint64_t *acc, const uint64_t *a, const uint64_t *b) {
    measure_start();
    p521_mul_acc(acc, 10, a, 5, b, 5);
    measure_end();
}

__attribute__((noinline))
static void wrap_scalar_cmov(p521_scalar *r, const p521_scalar *a, int flag) {
    measure_start();
    p521_scalar_cmov(r, a, flag);
    measure_end();
}

static union {
    struct {
        uint64_t acc[10];
        uint64_t a[5];
        uint64_t b[5];
    } m;
    struct {
        p521_scalar r;
        p521_scalar a;
    } c;
} g;

static uint64_t pat_u64(uint8_t idx) {
    switch (idx) {
        case 0:  return 0x0000000000000000ULL;
        case 1:  return 0x0000000000000001ULL;
        case 2:  return 0x0000000100000001ULL;
        case 3:  return 0x0001000100010001ULL;
        case 4:  return 0x0101010101010101ULL;
        case 5:  return 0x1111111111111111ULL;
        case 6:  return 0x3333333333333333ULL;
        case 7:  return 0x5555555555555555ULL;
        case 8:  return 0x7777777777777777ULL;
        case 9:  return 0x0f0f0f0f0f0f0f0fULL;
        case 10: return 0xaaaaaaaaaaaaaaaaULL;
        default: return 0xffffffffffffffffULL;
    }
}

int main(void) {
    int ok = 1;
    int t, rep, i;

    for (i = 0; i < 5; i++) g.m.a[i] = 0x123456789abcdef1ULL ^ ((uint64_t)i * 0x0101010101010101ULL);

    /* 1. p521_mul_acc(acc, 10, a, 5, b, 5) — exact 5x5->10 call at scalar_impl.h:320 */
    for (t = 0; t < 12; t++) {
        uint64_t p = pat_u64((uint8_t)t);
        for (i = 0; i < 5; i++) g.m.b[i] = (t == 1) ? (i == 0 ? 1ULL : 0ULL) : p;
        for (rep = 0; rep < 2; rep++) {
            memset(g.m.acc, 0, sizeof(g.m.acc));
            wrap_mul_acc(g.m.acc, g.m.a, g.m.b);
            if (t == 0) {
                for (i = 0; i < 10; i++) if (g.m.acc[i] != 0) ok = 0;
            } else if (t == 1) {
                for (i = 0; i < 5; i++) if (g.m.acc[i] != g.m.a[i]) ok = 0;
                for (i = 5; i < 10; i++) if (g.m.acc[i] != 0) ok = 0;
            }
        }
    }

    /* 2. Matched negative control: p521_scalar_cmov (flag=0, 1) */
    for (i = 0; i < 8; i++) g.c.a.d[i] = 0xffffffffffffffffULL;
    g.c.a.d[8] = 0x0ffULL;
    for (t = 0; t < 2; t++) {
        for (rep = 0; rep < 2; rep++) {
            for (i = 0; i < 8; i++) g.c.r.d[i] = 0x123456789abcdef1ULL;
            g.c.r.d[8] = 0x055ULL;
            wrap_scalar_cmov(&g.c.r, &g.c.a, t);
            if (t == 0 && g.c.r.d[0] != 0x123456789abcdef1ULL) ok = 0;
            if (t == 1 && g.c.r.d[0] != g.c.a.d[0]) ok = 0;
        }
    }

    GPIOR0 = ok ? 0xAA : 0x55;
    cli();
    sleep_cpu();
    return 0;
}
'''

FW_WIDE_C = r'''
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

__attribute__((noinline)) void measure_start(void) { __asm__ volatile("nop"); }
__attribute__((noinline)) void measure_end(void)   { __asm__ volatile("nop"); }

__attribute__((noinline))
static void wrap_set_b66_wide(p521_scalar *r, const unsigned char *bin) {
    measure_start();
    p521_scalar_set_b66_wide(r, bin);
    measure_end();
}

static p521_scalar g_r;
static unsigned char g_bin[66];

static uint8_t top_byte(uint8_t idx) {
    switch (idx) {
        case 0:  return 0x00;
        case 1:  return 0x02;
        case 2:  return 0x04;
        case 3:  return 0x06;
        case 4:  return 0x0e;
        case 5:  return 0x1e;
        case 6:  return 0x3e;
        case 7:  return 0x54;
        case 8:  return 0x7e;
        case 9:  return 0xaa;
        case 10: return 0xfc;
        default: return 0xfe;
    }
}

int main(void) {
    int ok = 1;
    int t, rep;

    for (t = 0; t < 12; t++) {
        memset(g_bin, 0, sizeof(g_bin));
        g_bin[0] = top_byte((uint8_t)t);
        g_bin[65] = 0x05;
        for (rep = 0; rep < 2; rep++) {
            wrap_set_b66_wide(&g_r, g_bin);
            if (t == 0 && (g_r.d[0] != 5 || g_r.d[8] != 0)) ok = 0;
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

def run_elf(runner_bin, mcu, elf, expected_pairs):
    dis = subprocess.check_output(["avr-objdump", "-d", str(elf)], text=True)
    has_muldi3 = "<__muldi3>" in dis
    has_umulsidi3 = "<__umulsidi3>" in dis
    ms = get_sym_addr(str(elf), "measure_start")
    me = get_sym_addr(str(elf), "measure_end")
    out = subprocess.check_output([str(runner_bin), mcu, str(elf), ms, me], text=True)
    cycs = [int(m.group(1)) for m in re.finditer(r"^CYC (\d+)$", out, re.M)]
    assert len(cycs) == expected_pairs * 2, f"Expected {expected_pairs*2}, got {len(cycs)}"
    vals = []
    for i in range(expected_pairs):
        a, b = cycs[2*i], cycs[2*i+1]
        assert a == b, f"Repeat jitter on pair {i}: {a} vs {b}"
        vals.append(a)
    return has_muldi3, has_umulsidi3, vals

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

        macc_c = tdp / "fw_macc.c"
        wide_c = tdp / "fw_wide.c"
        macc_c.write_text(FW_MACC_C)
        wide_c.write_text(FW_WIDE_C)

        configs = [
            ("at90usb162", "-O1"),
            ("at90usb162", "-O2"),
            ("at90usb162", "-O3"),
            ("at90usb162", "-Os"),
            ("atmega2560", "-O2"),
            ("atmega2560", "-Os"),
        ]

        for mcu, opt in configs:
            common = [
                "avr-gcc", f"-mmcu={mcu}", opt,
                f"-I{repo / 'src'}", f"-I{repo / 'include'}", f"-I{repo}",
                "-DSECP256K1_WIDEMUL_INT64", "-DECMULT_WINDOW_SIZE=2",
            ]
            elf_m = tdp / f"macc_{mcu}_{opt[1:]}.elf"
            elf_w = tdp / f"wide_{mcu}_{opt[1:]}.elf"
            subprocess.check_call(common + [str(macc_c), "-o", str(elf_m)])
            subprocess.check_call(common + [str(wide_c), "-o", str(elf_w)])

            m_di, m_umi, m_vals = run_elf(runner_bin, mcu, elf_m, 14)
            w_di, w_umi, w_vals = run_elf(runner_bin, mcu, elf_w, 12)
            assert m_di == w_di and m_umi == w_umi

            macc = m_vals[0:12]
            cmov = m_vals[12:14]
            wide = w_vals[0:12]
            macc_nz = macc[1:]
            wide_nz = wide[1:]
            print(
                f"{mcu:11s} {opt} | __muldi3={str(m_di):5s} __umulsidi3={str(m_umi):5s} | "
                f"MACC5x5(nz 11): {min(macc_nz)}..{max(macc_nz)} (sp={max(macc_nz)-min(macc_nz)}, uniq={len(set(macc_nz))}/11, 0={macc[0]}) | "
                f"WIDE(nz 11): {min(wide_nz)}..{max(wide_nz)} (sp={max(wide_nz)-min(wide_nz)}, uniq={len(set(wide_nz))}/11, 0={wide[0]}) | "
                f"SCMOV: {min(cmov)}..{max(cmov)} (sp={max(cmov)-min(cmov)})"
            )

if __name__ == "__main__":
    main()
