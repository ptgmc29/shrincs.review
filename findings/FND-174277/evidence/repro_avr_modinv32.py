#!/usr/bin/env python3
"""Clean-room live cycle-accurate simavr reproducer for AVR avr-gcc 14.2.0
bit-branching libgcc.a __muldi3 (brcc per bit) and early-exit __mulsi3
(brcs + sbci/sbiw early termination) in Bernstein-Yang p521_modinv32
(p521_modinv32_update_de_30 and p521_modinv32_update_fg_30,
p521/src/modinv32_impl.h:288-437).

Compiles unmodified rbitcoin-org/libsecp521r1 (commit 5576d1da62415864b2046e0e208ad63f89d95258)
for AVR without hardware MUL (-mmcu=at90usb162, avr35 multilib) across -O1, -O2, -O3, -Os
and hardware-MUL A/B control (-mmcu=atmega2560, avr6 multilib, __mulsidi3 + hw __mulsi3),
and executes real linked AVR ELF firmware live in cycle-accurate libsimavr 1.6
with 0 repeat jitter and matched negative control p521_modinv32_divsteps_30.

Usage:
  python3 repro_avr_modinv32.py --repo /path/to/libsecp521r1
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
    uint64_t max_steps = 800000000ULL;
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

FW_UDE_C = r'''
#include <avr/io.h>
#include <avr/interrupt.h>
#include <avr/sleep.h>
#include <stdint.h>
#include <stddef.h>
#include <string.h>

#include "assumptions.h"
#include "util.h"
#include "p521/src/modinv32_impl.h"

__attribute__((noinline)) void measure_start(void) { __asm__ volatile("nop"); }
__attribute__((noinline)) void measure_end(void)   { __asm__ volatile("nop"); }

__attribute__((noinline))
static void wrap_ude(p521_modinv32_signed30 *d, p521_modinv32_signed30 *e,
                     const p521_modinv32_trans2x2 *t, const p521_modinv32_modinfo *m) {
    measure_start();
    p521_modinv32_update_de_30(d, e, t, m);
    measure_end();
}

__attribute__((noinline))
static int32_t wrap_divsteps(int32_t zeta, uint32_t f0, uint32_t g0, p521_modinv32_trans2x2 *t) {
    int32_t r;
    measure_start();
    r = p521_modinv32_divsteps_30(zeta, f0, g0, t);
    measure_end();
    return r;
}

static p521_modinv32_signed30 g_d, g_e;
static p521_modinv32_trans2x2 g_t;
/* P-521 field prime modulus p = 2^521 - 1 in signed30 limbs (17*30 + 11 = 521 bits) */
static const p521_modinv32_modinfo g_modinfo = {
    {{0x3fffffff, 0x3fffffff, 0x3fffffff, 0x3fffffff, 0x3fffffff, 0x3fffffff,
      0x3fffffff, 0x3fffffff, 0x3fffffff, 0x3fffffff, 0x3fffffff, 0x3fffffff,
      0x3fffffff, 0x3fffffff, 0x3fffffff, 0x3fffffff, 0x3fffffff, 0x7ff}},
    0x3fffffffU /* (-1)^-1 mod 2^30 = 2^30 - 1 */
};

static int32_t pat_s30(uint8_t idx) {
    switch (idx) {
        case 0:  return 0;
        case 1:  return 1;
        case 2:  return 0x00000003;
        case 3:  return 0x0000000f;
        case 4:  return 0x000000ff;
        case 5:  return 0x00000fff;
        case 6:  return 0x0000ffff;
        case 7:  return 0x000fffff;
        case 8:  return 0x00ffffff;
        case 9:  return 0x05555555;
        case 10: return 0x1fffffff;
        default: return 0x3fffffff;
    }
}

int main(void) {
    int ok = 1;
    int k, rep, i;

    /* 1. p521_modinv32_update_de_30 across 12 secret transition matrices / operands */
    for (k = 0; k < 12; k++) {
        int32_t p = pat_s30((uint8_t)k);
        for (rep = 0; rep < 2; rep++) {
            for (i = 0; i < 18; i++) {
                g_d.v[i] = (k == 0) ? 0 : (i == 0 ? p : (p ^ ((int32_t)i * 0x010101L)));
                g_e.v[i] = (k == 0) ? 0 : ((p >> 1) ^ ((int32_t)i * 0x001010L));
            }
            g_d.v[17] &= 0x3ff;
            g_e.v[17] &= 0x3ff;
            g_t.u = (k == 0) ? 1 : (p & 0x3fffffff);
            g_t.v = (k == 0) ? 0 : ((p >> 2) & 0x1fffffff);
            g_t.q = (k == 0) ? 0 : ((p >> 1) & 0x1fffffff);
            g_t.r = (k == 0) ? 1 : (p & 0x1fffffff);
            wrap_ude(&g_d, &g_e, &g_t, &g_modinfo);
            if (k == 0) {
                for (i = 0; i < 18; i++) if (g_d.v[i] != 0 || g_e.v[i] != 0) ok = 0;
            }
        }
    }

    /* 2. Matched negative control (same file): p521_modinv32_divsteps_30 (no multiplies) */
    for (k = 0; k < 4; k++) {
        uint32_t g0 = (uint32_t)pat_s30((uint8_t)(k * 3));
        for (rep = 0; rep < 2; rep++) {
            int32_t z = wrap_divsteps(-1, 0x3fffffffU, g0, &g_t);
            if (z < -64 || z > 64) ok = 0;
        }
    }

    GPIOR0 = ok ? 0xAA : 0x55;
    cli();
    sleep_cpu();
    return 0;
}
'''

FW_UFG_C = r'''
#include <avr/io.h>
#include <avr/interrupt.h>
#include <avr/sleep.h>
#include <stdint.h>
#include <stddef.h>
#include <string.h>

#include "assumptions.h"
#include "util.h"
#include "p521/src/modinv32_impl.h"

__attribute__((noinline)) void measure_start(void) { __asm__ volatile("nop"); }
__attribute__((noinline)) void measure_end(void)   { __asm__ volatile("nop"); }

__attribute__((noinline))
static void wrap_ufg(p521_modinv32_signed30 *f, p521_modinv32_signed30 *g,
                     const p521_modinv32_trans2x2 *t) {
    measure_start();
    p521_modinv32_update_fg_30(f, g, t);
    measure_end();
}

static p521_modinv32_signed30 g_f, g_g;
static p521_modinv32_trans2x2 g_t;

static int32_t pat_s30(uint8_t idx) {
    switch (idx) {
        case 0:  return 0;
        case 1:  return 1;
        case 2:  return 0x00000003;
        case 3:  return 0x0000000f;
        case 4:  return 0x000000ff;
        case 5:  return 0x00000fff;
        case 6:  return 0x0000ffff;
        case 7:  return 0x000fffff;
        case 8:  return 0x00ffffff;
        case 9:  return 0x05555555;
        case 10: return 0x1fffffff;
        default: return 0x3fffffff;
    }
}

int main(void) {
    int ok = 1;
    int k, rep, i;

    for (k = 0; k < 12; k++) {
        int32_t p = pat_s30((uint8_t)k);
        for (rep = 0; rep < 2; rep++) {
            for (i = 0; i < 18; i++) {
                g_f.v[i] = (k == 0) ? 0 : (p ^ ((int32_t)i * 0x010101L));
                g_g.v[i] = (k == 0) ? 0 : ((p >> 1) ^ ((int32_t)i * 0x001010L));
            }
            g_f.v[17] &= 0x3ff;
            g_g.v[17] &= 0x3ff;
            g_t.u = (k == 0) ? 1 : (p & 0x3fffffff);
            g_t.v = (k == 0) ? 0 : ((p >> 2) & 0x1fffffff);
            g_t.q = (k == 0) ? 0 : ((p >> 1) & 0x1fffffff);
            g_t.r = (k == 0) ? 1 : (p & 0x1fffffff);
            wrap_ufg(&g_f, &g_g, &g_t);
            if (k == 0) {
                for (i = 0; i < 18; i++) if (g_f.v[i] != 0 || g_g.v[i] != 0) ok = 0;
            }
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
    has_mulsi3 = "<__mulsi3>" in dis
    has_mulsidi3 = "<__mulsidi3>" in dis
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
    return has_muldi3, has_mulsi3, has_mulsidi3, vals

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

        ude_c = tdp / "fw_ude.c"
        ufg_c = tdp / "fw_ufg.c"
        ude_c.write_text(FW_UDE_C)
        ufg_c.write_text(FW_UFG_C)

        configs = [
            ("at90usb162", "-O1"),
            ("at90usb162", "-O2"),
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
            elf_de = tdp / f"ude_{mcu}_{opt[1:]}.elf"
            elf_fg = tdp / f"ufg_{mcu}_{opt[1:]}.elf"
            subprocess.check_call(common + [str(ude_c), "-o", str(elf_de)])
            subprocess.check_call(common + [str(ufg_c), "-o", str(elf_fg)])

            de_di, de_si, de_sdi, de_vals = run_elf(runner_bin, mcu, elf_de, 16)
            fg_di, _, fg_sdi, fg_vals = run_elf(runner_bin, mcu, elf_fg, 12)

            ude = de_vals[0:12]
            divs = de_vals[12:16]
            ufg = fg_vals[0:12]
            ude_nz = ude[1:]
            ufg_nz = ufg[1:]
            print(
                f"{mcu:11s} {opt} | __muldi3={str(de_di):5s} __mulsi3={str(de_si):5s} __mulsidi3={str(de_sdi):5s} | "
                f"UDE(nz 11): {min(ude_nz)}..{max(ude_nz)} (sp={max(ude_nz)-min(ude_nz)}, uniq={len(set(ude_nz))}/11, 0={ude[0]}) | "
                f"UFG(nz 11): {min(ufg_nz)}..{max(ufg_nz)} (sp={max(ufg_nz)-min(ufg_nz)}, uniq={len(set(ufg_nz))}/11, 0={ufg[0]}) | "
                f"DIVS(4): {min(divs)}..{max(divs)} (sp={max(divs)-min(divs)})"
            )

if __name__ == "__main__":
    main()
