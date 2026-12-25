#!/usr/bin/env python3
"""Deterministic clean-room reproducer for FND-170493.

Compiles unmodified rbitcoin-org/libsecp521r1 (commit 5576d1da62415864b2046e0e208ad63f89d95258)
p521/src/secp521r1.c (with precomputed tables) for 32-bit HP PA-RISC using
hppa-linux-gnu-gcc-12 across -march=1.0 (-O1, -O2, -O3, -Os), -msoft-float (-O2),
and the PA-RISC 1.1 matched control (-march=1.1 -O2).

Verifies 100/100 real public-API Schnorr sign+verify operations on qemu-hppa, then traces
live basic-block visits, PA-RISC executed instruction counts, and distinct jump-table PCs
inside libgcc millicode $$mulI during pure constant-time secp521r1_ec_pubkey_create calls
(which invoke p521_fe_impl_inv -> p521_modinv32 -> p521_modinv32_update_de_30 -> $$mulI).

Usage:
    python3 repro_hppa_muli.py --libsecp521r1 /path/to/libsecp521r1 [--cases 100]
"""

import argparse
import hashlib
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile

P521_P = (1 << 521) - 1

DRIVER_C = """\
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>

#include "p521/include/secp521r1.h"
#include "p521/include/secp521r1_extrakeys.h"
#include "p521/include/secp521r1_schnorrsig.h"
#include "fe_inputs.h"

int main(int argc, char **argv) {
    int mode = (argc > 1) ? atoi(argv[1]) : 0;
    int idx  = (argc > 2) ? atoi(argv[2]) : 0;
    secp521r1_context *ctx = secp521r1_context_create(SECP521R1_CONTEXT_NONE);
    int i, ok = 0;
    unsigned char msg[32];
    memset(msg, 0x42, sizeof(msg));

    if (mode == 1) {
        secp521r1_pubkey pk;
        unsigned char sk[66];
        memcpy(sk, fe_bytes[idx], 66);
        sk[0] = 0x00;
        sk[65] |= 0x01;
        ok = secp521r1_ec_pubkey_create(ctx, &pk, sk);
        secp521r1_context_destroy(ctx);
        return ok ? 0 : 1;
    }

    for (i = 0; i < NUM_FE; i++) {
        secp521r1_keypair kp;
        secp521r1_pubkey pk;
        unsigned char sig[132];
        unsigned char sk[66];
        memcpy(sk, fe_bytes[i], 66);
        sk[0] = 0x00;
        sk[65] |= 0x01;
        if (secp521r1_keypair_create(ctx, &kp, sk) &&
            secp521r1_ec_pubkey_create(ctx, &pk, sk) &&
            secp521r1_schnorrsig_sign(ctx, sig, msg, sizeof(msg), &kp, NULL) &&
            secp521r1_schnorrsig_verify(ctx, sig, msg, sizeof(msg), &pk)) {
            ok++;
        }
    }
    secp521r1_context_destroy(ctx);
    printf("VERIFIED %d/%d real Schnorr sign+verify exact\\n", ok, NUM_FE);
    return (ok == NUM_FE) ? 0 : 1;
}
"""


def find_sym_range(nm_tool, binpath, sym):
    lines = subprocess.check_output([nm_tool, "-n", binpath], text=True).splitlines()
    for i, l in enumerate(lines):
        parts = l.split()
        if len(parts) >= 3 and parts[2] == sym:
            return int(parts[0], 16), int(lines[i + 1].split()[0], 16)
    return None, None


def parse_in_asm(stderr_text, tb_size):
    cur_pc = None
    cnt = 0
    for l in stderr_text.splitlines():
        if l.startswith("IN:"):
            if cur_pc is not None:
                tb_size[cur_pc] = cnt
            cur_pc = None
            cnt = 0
        elif re.match(r"^0x[0-9a-f]+:", l):
            pc = int(l.split(":")[0], 16)
            if cur_pc is None:
                cur_pc = pc
            cnt += 1
    if cur_pc is not None:
        tb_size[cur_pc] = cnt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--libsecp521r1", required=True, help="Path to unmodified libsecp521r1 at commit 5576d1da")
    ap.add_argument("--cases", type=int, default=100, help="Number of random secret keys for primary -march=1.0 -O2 trace")
    args = ap.parse_args()
    repo = os.path.abspath(args.libsecp521r1)

    for tool in ("hppa-linux-gnu-gcc-12", "hppa-linux-gnu-nm", "qemu-hppa"):
        if not shutil.which(tool):
            sys.exit(f"Missing required tool: {tool}")

    rng = random.Random(20261222)
    vals = [rng.randrange(1, P521_P) for _ in range(max(100, args.cases))]

    with tempfile.TemporaryDirectory(prefix="fnd170493_") as work:
        with open(os.path.join(work, "fe_inputs.h"), "w") as f:
            f.write(f"#define NUM_FE {len(vals)}\n")
            f.write("static const unsigned char fe_bytes[NUM_FE][66] = {\n")
            for v in vals:
                bs = v.to_bytes(66, "big")
                f.write("  { " + ", ".join(f"0x{b:02x}" for b in bs) + " },\n")
            f.write("};\n")

        drv = os.path.join(work, "driver.c")
        with open(drv, "w") as f:
            f.write(DRIVER_C)

        configs = [
            ("pa10_O1", ["-O1", "-march=1.0"], min(15, args.cases)),
            ("pa10_O2", ["-O2", "-march=1.0"], args.cases),
            ("pa10_O3", ["-O3", "-march=1.0"], min(15, args.cases)),
            ("pa10_Os", ["-Os", "-march=1.0"], min(15, args.cases)),
            ("soft_O2", ["-O2", "-msoft-float"], min(15, args.cases)),
            ("pa11_O2", ["-O2", "-march=1.1"], min(20, args.cases)),
        ]
        pc_re = re.compile(r"\[[0-9a-f]+/([0-9a-f]+)/")

        for tag, flags, ncases in configs:
            out_bin = os.path.join(work, f"pub_{tag}")
            subprocess.check_call(
                [
                    "hppa-linux-gnu-gcc-12",
                    *flags,
                    "-static",
                    f"-I{repo}/include",
                    f"-I{repo}/src",
                    f"-I{repo}",
                    f"-I{repo}/p521/include",
                    f"-I{repo}/p521/src",
                    f"-I{work}",
                    "-DSECP256K1_WIDEMUL_INT64",
                    "-DENABLE_MODULE_SCHNORRSIG",
                    "-DENABLE_MODULE_EXTRAKEYS",
                    f"{repo}/p521/src/secp521r1.c",
                    f"{repo}/p521/src/precomputed_ecmult.c",
                    f"{repo}/p521/src/precomputed_ecmult_gen.c",
                    drv,
                    "-o",
                    out_bin,
                ]
            )
            ver = subprocess.check_output(["qemu-hppa", out_bin, "0"], text=True).strip()
            muli_start, muli_end = find_sym_range("hppa-linux-gnu-nm", out_bin, "$$mulI")
            if muli_start is None:
                ranges = []
                for sym in ("p521_modinv32", "p521_modinv32_update_de_30", "p521_modinv32_normalize_30"):
                    lo, hi = find_sym_range("hppa-linux-gnu-nm", out_bin, sym)
                    if lo is not None:
                        ranges.append((lo, hi))
                ctrl_counts, ctrl_traces = [], set()
                for idx in range(ncases):
                    p = subprocess.run(["qemu-hppa", "-d", "nochain,exec", out_bin, "1", str(idx)], capture_output=True, text=True, check=True)
                    pcs = []
                    for l in p.stderr.splitlines():
                        m = pc_re.search(l)
                        if not m:
                            continue
                        pc = int(m.group(1), 16)
                        if any(lo <= pc < hi for lo, hi in ranges):
                            pcs.append(pc)
                    ctrl_counts.append(len(pcs))
                    ctrl_traces.add(hashlib.sha256(str(pcs).encode()).hexdigest())
                print(f"[{tag:7s}] {ver} | $$mulI=0 (control) | modinv32 TB={set(ctrl_counts)} distinct={len(ctrl_traces)}/{ncases}")
                continue

            tb_size = {}
            tb_counts, insn_counts, entry_counts, traces, stubs = [], [], [], set(), set()
            for idx in range(ncases):
                p = subprocess.run(["qemu-hppa", "-d", "in_asm,nochain,exec", out_bin, "1", str(idx)], capture_output=True, text=True, check=True)
                parse_in_asm(p.stderr, tb_size)
                pcs, entries, ic = [], 0, 0
                for l in p.stderr.splitlines():
                    m = pc_re.search(l)
                    if not m:
                        continue
                    pc = int(m.group(1), 16)
                    if muli_start <= pc < muli_end:
                        off = pc - muli_start
                        pcs.append(off)
                        ic += tb_size.get(pc, 0)
                        if off == 0:
                            entries += 1
                        if off >= 0x40:
                            stubs.add(off)
                tb_counts.append(len(pcs))
                insn_counts.append(ic)
                entry_counts.append(entries)
                traces.add(hashlib.sha256(str(pcs).encode()).hexdigest())
            print(
                f"[{tag:7s}] {ver} | $$mulI entries={set(entry_counts)} | "
                f"TB={min(tb_counts)}..{max(tb_counts)} (spread={max(tb_counts)-min(tb_counts)}) | "
                f"insns={min(insn_counts)}..{max(insn_counts)} (spread={max(insn_counts)-min(insn_counts)}) | "
                f"distinct={len(traces)}/{ncases} | jump-table PCs={len(stubs)}"
            )


if __name__ == "__main__":
    main()
