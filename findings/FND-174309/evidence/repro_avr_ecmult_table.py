#!/usr/bin/env python3
"""Clean-room live cycle-accurate simavr reproducer for AVR avr-gcc 14.2.0
secret equality branches (cp/cpc + breq/brne) in p521_ecmult_const_table_get
(p521/src/ecmult_const_impl.h:41-58) EVEN ON HARDWARE-MUL AVR CORES
(-mmcu=atmega2560, avr6 multilib, 8 KB SRAM) across -O1, -O2, -O3, and -Os.

Compiles unmodified rbitcoin-org/libsecp521r1 (commit 5576d1da62415864b2046e0e208ad63f89d95258)
and executes the real linked atmega2560 ELF firmware live in libsimavr 1.6,
recording BOTH exact 64-bit hardware clock cycles (avr->cycle) AND exact
FNV-1a hash of the live PC execution trace + exact branch-direction bitmask
at the secret cp/cpc + breq/brne instruction across all 16 secret indices 0..15,
contrasted against matched negative control p521_fe_impl_cmov (flag in {0, 1}).

Usage:
  python3 repro_avr_ecmult_table.py --repo /path/to/libsecp521r1
"""
import argparse, pathlib, re, subprocess, tempfile

RUNNER_C = r'''
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <simavr/sim_avr.h>
#include <simavr/sim_elf.h>

int main(int argc, char **argv) {
    if (argc < 6) return 2;
    const char *mcu = argv[1];
    const char *elf = argv[2];
    uint32_t ms_pc = (uint32_t)strtoul(argv[3], NULL, 16);
    uint32_t me_pc = (uint32_t)strtoul(argv[4], NULL, 16);
    uint32_t br_pc = (uint32_t)strtoul(argv[5], NULL, 16);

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
    uint32_t br_mask = 0;
    int br_idx = 0;
    int wait_br = 0;

    uint64_t max_steps = 500000000ULL;
    for (uint64_t step = 0; step < max_steps; step++) {
        uint32_t pc = avr->pc;
        if (active) {
            if (wait_br) {
                /* Branch was taken iff next PC != br_pc + 2 */
                if (pc != br_pc + 2) {
                    if (br_idx < 32) br_mask |= (1U << br_idx);
                }
                br_idx++;
                wait_br = 0;
            }
            if (pc == br_pc) {
                wait_br = 1;
            }
            pc_hash = (pc_hash ^ (uint64_t)pc) * 1099511628211ULL;
            insns++;
        }
        if (pc == ms_pc && !active) {
            active = 1;
            t0 = avr->cycle;
            pc_hash = 14695981039346656037ULL;
            insns = 0;
            br_mask = 0;
            br_idx = 0;
            wait_br = 0;
        } else if (pc == me_pc && active) {
            printf("REC cyc=%llu insns=%llu hash=%016llx brmask=%08x brcnt=%d\n",
                   (unsigned long long)(avr->cycle - t0),
                   (unsigned long long)insns,
                   (unsigned long long)pc_hash,
                   (unsigned)br_mask,
                   br_idx);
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
#include "p521/src/scalar_impl.h"
#include "p521/src/group_impl.h"
#include "p521/src/ecmult_const_impl.h"

__attribute__((noinline)) void measure_start(void) { __asm__ volatile("nop"); }
__attribute__((noinline)) void measure_end(void)   { __asm__ volatile("nop"); }

__attribute__((noinline))
void wrap_tget(p521_ge *r, const p521_ge *pre, unsigned int bits) {
    measure_start();
    p521_ecmult_const_table_get(r, pre, bits);
    measure_end();
}

__attribute__((noinline))
void wrap_cmov(p521_fe *r, const p521_fe *a, int flag) {
    measure_start();
    p521_fe_impl_cmov(r, a, flag);
    measure_end();
}

static p521_ge g_pre[16];
static p521_ge g_r;
static p521_fe g_a, g_b;

int main(void) {
    int ok = 1;
    int idx, rep, i;

    /* Populate 16 distinct table entries with recognizable x.n[0] / y.n[0] tags */
    for (idx = 0; idx < 16; idx++) {
        memset(&g_pre[idx], 0, sizeof(g_pre[idx]));
        for (i = 0; i < 20; i++) {
            g_pre[idx].x.n[i] = ((uint32_t)(idx + 1) << 8) | (uint32_t)i;
            g_pre[idx].y.n[i] = ((uint32_t)(idx + 0x21) << 8) | (uint32_t)i;
        }
        g_pre[idx].x.n[20] = (uint32_t)(idx + 1);
        g_pre[idx].y.n[20] = (uint32_t)(idx + 0x21);
        g_pre[idx].infinity = 0;
    }

    /* 1. Test all 16 secret indices 0..15 (bits = 16 + idx -> negative=0, index=idx) x 2 reps */
    for (idx = 0; idx < 16; idx++) {
        volatile unsigned int vbits = (unsigned int)(16 + idx);
        for (rep = 0; rep < 2; rep++) {
            memset(&g_r, 0, sizeof(g_r));
            wrap_tget(&g_r, g_pre, vbits);
            if (g_r.x.n[0] != g_pre[idx].x.n[0] || g_r.y.n[0] != g_pre[idx].y.n[0] || g_r.infinity != 0) {
                ok = 0;
            }
        }
    }

    /* 2. Matched negative control: p521_fe_impl_cmov (flag=0, 1) x 2 reps */
    for (i = 0; i < 21; i++) {
        g_a.n[i] = 0x00123456UL + (uint32_t)i;
        g_b.n[i] = 0x00fedcbaUL - (uint32_t)i;
    }
    for (idx = 0; idx < 2; idx++) {
        for (rep = 0; rep < 2; rep++) {
            p521_fe dst = g_a;
            wrap_cmov(&dst, &g_b, idx);
            if (idx == 0 && dst.n[0] != g_a.n[0]) ok = 0;
            if (idx == 1 && dst.n[0] != g_b.n[0]) ok = 0;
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

def find_secret_branch_pc(elf):
    dis = subprocess.check_output(["avr-objdump", "-d", "--disassemble=wrap_tget", elf], text=True)
    insns = [l for l in dis.splitlines() if re.match(r"^\s*[0-9a-fA-F]+:", l)]
    for i in range(2, len(insns)):
        if re.search(r"\b(breq|brne)\s+\.\+\d+\b", insns[i]):
            if re.search(r"\bcpc\b", insns[i-1]) and re.search(r"\bcp\b", insns[i-2]):
                m = re.match(r"^\s*([0-9a-fA-F]+):", insns[i])
                if m:
                    mnem = re.search(r"\b(breq|brne)\s+(\.\+\d+)", insns[i]).group(0)
                    return m.group(1), mnem
    # Fallback: check p521_ecmult_const_table_get if not inlined
    dis2 = subprocess.check_output(["avr-objdump", "-d", "--disassemble=p521_ecmult_const_table_get", elf], text=True)
    insns = [l for l in dis2.splitlines() if re.match(r"^\s*[0-9a-fA-F]+:", l)]
    for i in range(2, len(insns)):
        if re.search(r"\b(breq|brne)\s+\.\+\d+\b", insns[i]):
            if re.search(r"\bcpc\b", insns[i-1]) and re.search(r"\bcp\b", insns[i-2]):
                m = re.match(r"^\s*([0-9a-fA-F]+):", insns[i])
                if m:
                    mnem = re.search(r"\b(breq|brne)\s+(\.\+\d+)", insns[i]).group(0)
                    return m.group(1), mnem
    raise RuntimeError(f"Secret cp/cpc+breq/brne not found in {elf}")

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
            elf = tdp / f"tget_atmega2560_{opt[1:]}.elf"
            cmd = [
                "avr-gcc", "-mmcu=atmega2560", opt,
                f"-I{repo / 'src'}", f"-I{repo / 'include'}", f"-I{repo}",
                "-DSECP256K1_WIDEMUL_INT64", "-DECMULT_WINDOW_SIZE=2",
                str(fw_c), "-o", str(elf),
            ]
            subprocess.check_call(cmd)

            br_pc, mnem = find_secret_branch_pc(str(elf))
            ms = get_sym_addr(str(elf), "measure_start")
            me = get_sym_addr(str(elf), "measure_end")

            out = subprocess.check_output([str(runner_bin), "atmega2560", str(elf), ms, me, br_pc], text=True)
            recs = []
            for m in re.finditer(r"^REC cyc=(\d+) insns=(\d+) hash=([0-9a-f]+) brmask=([0-9a-f]+) brcnt=(\d+)$", out, re.M):
                recs.append((int(m.group(1)), int(m.group(2)), m.group(3), int(m.group(4), 16), int(m.group(5))))
            assert len(recs) == 36, f"Expected 36 records, got {len(recs)}"

            # Verify 0 repeat jitter on all 18 pairs (cyc, insns, hash, brmask)
            vals = []
            for i in range(18):
                assert recs[2*i] == recs[2*i+1], f"Repeat jitter on pair {i}: {recs[2*i]} vs {recs[2*i+1]}"
                vals.append(recs[2*i])

            tget = vals[0:16]
            cmov = vals[16:18]

            cycs = [v[0] for v in tget]
            insns = [v[1] for v in tget]
            hashes = [v[2] for v in tget]
            masks = [v[3] for v in tget]
            cmov_cycs = [v[0] for v in cmov]
            cmov_hashes = [v[2] for v in cmov]

            print(
                f"atmega2560 {opt} | branch@{br_pc} ({mnem}) | "
                f"TGET(16): cyc={min(cycs)}..{max(cycs)} (sp={max(cycs)-min(cycs)}), "
                f"insns={min(insns)}..{max(insns)} (sp={max(insns)-min(insns)}), "
                f"uniq_traces={len(set(hashes))}/16, uniq_brmasks={len(set(masks))}/16 | "
                f"CMOV(2): cyc={min(cmov_cycs)}..{max(cmov_cycs)} (sp={max(cmov_cycs)-min(cmov_cycs)}), "
                f"uniq_traces={len(set(cmov_hashes))}/2"
            )

if __name__ == "__main__":
    main()
