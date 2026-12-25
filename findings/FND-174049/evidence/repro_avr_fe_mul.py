#!/usr/bin/env python3
"""Clean-room live cycle-accurate simavr reproducer for AVR avr-gcc 14.2.0
bit-branching libgcc.a __muldi3 (brcc per multiplier bit) in 21x25
p521_fe_mul_inner and p521_fe_sqr_inner (p521/src/curves/secp521r1_field_mul.h).

Compiles unmodified rbitcoin-org/libsecp521r1 (commit 5576d1da62415864b2046e0e208ad63f89d95258)
for AVR without hardware MUL (-mmcu=at90usb162, avr35 multilib) across -O1, -O2, -O3, -Os
and for hardware-MUL A/B control (-mmcu=atmega2560, avr6 multilib, straight-line mul),
and executes the real linked AVR ELF firmware live in libsimavr (cycle-accurate AVR simulator)
recording exact 64-bit hardware clock cycles (avr->cycle) per call with 0 repeat jitter.

Usage:
  python3 repro_avr_fe_mul.py --repo /path/to/libsecp521r1
"""
import argparse, os, pathlib, re, subprocess, sys, tempfile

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
    uint64_t max_steps = 500000000ULL;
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

__attribute__((noinline)) void mark_start(void) { __asm__ volatile("nop" ::: "memory"); }
__attribute__((noinline)) void mark_end(void)   { __asm__ volatile("nop" ::: "memory"); }

__attribute__((noinline)) void run_mul(p521_fe *r, const p521_fe *a, const p521_fe *b) {
    mark_start();
    p521_fe_impl_mul(r, a, b);
    mark_end();
}
__attribute__((noinline)) void run_sqr(p521_fe *r, const p521_fe *a) {
    mark_start();
    p521_fe_impl_sqr(r, a);
    mark_end();
}
__attribute__((noinline)) void run_cmov(p521_fe *r, const p521_fe *a, int f) {
    mark_start();
    p521_fe_impl_cmov(r, a, f);
    mark_end();
}

static p521_fe g_a, g_b, g_r;

static void fill_fe(p521_fe *x, uint8_t kind) {
    uint8_t j;
    memset(x, 0, sizeof(*x));
    if (kind == 0) {
        /* 0 (popcount 0) */
    } else if (kind == 1) {
        x->n[0] = 1UL;
    } else if (kind == 2) {
        x->n[0] = 2UL;
    } else if (kind == 3) {
        /* All 25-bit limbs = 0x1ffffff, top = 0x1ffffe (p - 1, max popcount!) */
        for (j = 0; j < 20; j++) x->n[j] = 0x1ffffffUL;
        x->n[20] = 0x1ffffeUL;
    } else {
        uint32_t s = (uint32_t)kind * 2654435761UL + 17UL;
        for (j = 0; j < 20; j++) {
            s = s * 1664525UL + 1013904223UL;
            x->n[j] = s & 0x1ffffffUL;
        }
        s = s * 1664525UL + 1013904223UL;
        x->n[20] = s & 0x1fffffUL;
    }
}

int main(void) {
    uint8_t i;

    /* 1. 12 distinct field multiplies a * b (fixed nonzero b = p-1 / random) */
    fill_fe(&g_b, 9);
    for (i = 0; i < 12; i++) {
        fill_fe(&g_a, i);
        run_mul(&g_r, &g_a, &g_b);
        /* Verify 0*b == 0 and 1*b == b */
        if (i == 0) {
            p521_fe_impl_normalize(&g_r);
            if (!p521_fe_impl_is_zero(&g_r)) { _SFR_MEM8(0x3e) = 0x01; goto done; }
        } else if (i == 1) {
            p521_fe_impl_normalize(&g_r);
            p521_fe_impl_normalize(&g_b);
            if (memcmp(g_r.n, g_b.n, sizeof(g_r.n)) != 0) { _SFR_MEM8(0x3e) = 0x02; goto done; }
        }
    }

    /* 2. 12 distinct field squarings a^2 */
    for (i = 0; i < 12; i++) {
        fill_fe(&g_a, i);
        run_sqr(&g_r, &g_a);
        if (i == 2) {
            p521_fe_impl_normalize(&g_r);
            if (g_r.n[0] != 4UL) { _SFR_MEM8(0x3e) = 0x03; goto done; }
        }
    }

    /* 3. Matched negative control: p521_fe_impl_cmov(flag = 0, 1) */
    fill_fe(&g_a, 4);
    fill_fe(&g_b, 5);
    run_cmov(&g_a, &g_b, 0);
    run_cmov(&g_a, &g_b, 1);

    _SFR_MEM8(0x3e) = 0xAA; /* success sentinel */
done:
    cli();
    sleep_enable();
    sleep_cpu();
    return 0;
}
'''

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default="/home/glovebox/.gemini/antigravity-cli/brain/0e8ec607-c415-45ac-88b9-a56d16114c83/scratch/libsecp521r1")
    args = ap.parse_args()
    repo = pathlib.Path(args.repo)
    print("Compiler:", subprocess.check_output(["avr-gcc", "--version"], text=True).splitlines()[0])

    with tempfile.TemporaryDirectory() as td:
        tdp = pathlib.Path(td)
        rc = tdp / "runner.c"
        rbin = tdp / "runner"
        rc.write_text(RUNNER_C)
        subprocess.run(["gcc", "-O2", str(rc), "-lsimavr", "-o", str(rbin)], check=True)

        fc = tdp / "fw.c"
        fc.write_text(FIRMWARE_C)

        for mcu, opts in [("at90usb162", ["-O1", "-O2", "-O3", "-Os"]), ("atmega2560", ["-O2", "-Os"])]:
            for opt in opts:
                elf = tdp / f"fw_{mcu}_{opt[1:]}.elf"
                cmd = [
                    "avr-gcc", f"-mmcu={mcu}", opt, "-ffunction-sections", "-fdata-sections",
                    "-Wl,--gc-sections", "-DECMULT_WINDOW_SIZE=2",
                    f"-I{repo}", f"-I{repo}/include", f"-I{repo}/src",
                    f"-I{repo}/p521/include", f"-I{repo}/p521/src",
                    "-DSECP256K1_WIDEMUL_INT64", str(fc), "-o", str(elf)
                ]
                r = subprocess.run(cmd, capture_output=True, text=True)
                if r.returncode != 0:
                    print(f"{mcu} {opt}: BUILD FAIL: {r.stderr[:250]}")
                    continue
                nm = subprocess.check_output(["avr-nm", str(elf)], text=True)
                syms = {}
                for line in nm.splitlines():
                    ps = line.split()
                    if len(ps) >= 3: syms[ps[2]] = int(ps[0], 16)
                has_muldi3 = "__muldi3" in syms
                has_umul = "__umulsidi3" in syms
                ms_pc = f"{syms['mark_start']:x}"
                me_pc = f"{syms['mark_end']:x}"

                out1 = subprocess.check_output([str(rbin), mcu, str(elf), ms_pc, me_pc], text=True)
                # Verify 0 repeat jitter
                out2 = subprocess.check_output([str(rbin), mcu, str(elf), ms_pc, me_pc], text=True)
                assert out1 == out2, "Repeat jitter detected!"
                cycs = [int(l.split()[1]) for l in out1.splitlines() if l.startswith("CYC ")]
                assert len(cycs) == 26, f"Expected 26 calls, got {len(cycs)}"
                mul_c, sqr_c, cmov_c = cycs[:12], cycs[12:24], cycs[24:26]
                mul_nz, sqr_nz = mul_c[1:], sqr_c[1:]
                print(
                    f"{mcu:11s} {opt} | __muldi3={str(has_muldi3):5s} __umulsidi3={str(has_umul):5s} "
                    f"| MUL(nz 11): {min(mul_nz)}..{max(mul_nz)} (sp={max(mul_nz)-min(mul_nz)}, uniq={len(set(mul_nz))}/11, 0={mul_c[0]}) "
                    f"| SQR(nz 11): {min(sqr_nz)}..{max(sqr_nz)} (sp={max(sqr_nz)-min(sqr_nz)}, uniq={len(set(sqr_nz))}/11, 0={sqr_c[0]}) "
                    f"| CMOV: {cmov_c[0]}..{cmov_c[1]} (sp={abs(cmov_c[1]-cmov_c[0])})"
                )

if __name__ == "__main__":
    main()
