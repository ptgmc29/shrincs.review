#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""4-lane cross-verifier and compiled 9-mutant (M1-M9) kill-matrix runner for TVS-000071.

Executes all 230 clean-room `shrincs-vector/1` vectors against:
  1. PIN-R4-libshrincs        (C99, e33b4a62, 4-byte H_grind)
  2. PIN-R4-libshrincs-hgrind (C99, db679c57, 8-byte H_grind)
  3. PIN-R4-bip-impl          (Python 3, aba7b302, 8-byte H_grind)
  4. PIN-R4-net-node          (C++20, d8b78453, 8-byte H_grind verify-only)

Then compiles and runs the 9-mutant kill matrix (M1-M9):
  - Upstream `test/wots/wots.c` on e33b4a62 & db679c57 (proves M2 & M4 survive)
  - TVS-000071 suite on e33b4a62 (C99), db679c57 (C99), aba7b302 (Python),
    and verifier mutants M5-M9 on d8b78453 (C++20) (proves 100% kill coverage).

Standard library only (Python 3.10+) plus system `gcc` and `g++`.
Zero upstream code is embedded in this script; all pinned checkouts are supplied
via CLI flags and mutated only inside a temporary build directory.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any

# Clean-room C99 stdin/stdout line-protocol harness for libshrincs (main & hgrind).
C_HARNESS_SRC = r"""
/* SPDX-License-Identifier: MIT */
#include <inttypes.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "shrincs.h"
#include "thash.h"
#include "params.h"

static int hex_val(char c) {
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'f') return c - 'a' + 10;
    if (c >= 'A' && c <= 'F') return c - 'A' + 10;
    return -1;
}

static size_t hex_decode(const char *hex, uint8_t *out, size_t max_out) {
    size_t len = strlen(hex);
    if (len % 2 != 0 || len / 2 > max_out) return (size_t)-1;
    for (size_t i = 0; i < len / 2; i++) {
        int hi = hex_val(hex[2 * i]);
        int lo = hex_val(hex[2 * i + 1]);
        if (hi < 0 || lo < 0) return (size_t)-1;
        out[i] = (uint8_t)((hi << 4) | lo);
    }
    return len / 2;
}

static void hex_print(const uint8_t *buf, size_t n) {
    static const char d[] = "0123456789abcdef";
    for (size_t i = 0; i < n; i++) {
        putchar(d[buf[i] >> 4]);
        putchar(d[buf[i] & 0x0f]);
    }
}

int main(void) {
    static char line[4096];
    while (fgets(line, sizeof(line), stdin) != NULL) {
        char cmd[32];
        if (sscanf(line, "%31s", cmd) != 1) continue;
        if (strcmp(cmd, "SIGN") == 0) {
            char sk_h[64], pk_h[64], msg_h[128];
            unsigned nh, tb, td;
            unsigned long long ni;
            if (sscanf(line, "%*s %63s %63s %127s %u %llu %u %u",
                       sk_h, pk_h, msg_h, &nh, &ni, &tb, &td) != 7) {
                puts("ERR parse");
                continue;
            }
            uint8_t sk[16], pks[16], msg[32], pk[16], sig[514], rec[16];
            if (hex_decode(sk_h, sk, 16) != 16 || hex_decode(pk_h, pks, 16) != 16 ||
                hex_decode(msg_h, msg, 32) != 32) {
                puts("ERR hex");
                continue;
            }
            shrincs_wots_c_pubkey_gen(pk, sk, pks, (uint8_t)nh, (uint64_t)ni, tb != 0, (uint8_t)td);
            int rc_s = shrincs_wots_c_sign(sig, msg, sk, pks, (uint8_t)nh, (uint64_t)ni, tb != 0, (uint8_t)td);
            int rc_v = (rc_s == SHRINCS_OK)
                ? shrincs_wots_c_pubkey_from_sig(rec, sig, msg, pks, (uint8_t)nh, (uint64_t)ni)
                : SHRINCS_VERIFY_FAILED;
            printf("OK ");
            hex_print(pk, 16);
            putchar(' ');
            if (rc_s == SHRINCS_OK) hex_print(sig, 514); else printf("NONE");
            putchar(' ');
            if (rc_v == SHRINCS_OK) hex_print(rec, 16); else printf("NONE");
            putchar('\n');
        } else if (strcmp(cmd, "VERIFY") == 0) {
            char sig_h[1200], msg_h[128], pks_h[64];
            unsigned nh;
            unsigned long long ni;
            if (sscanf(line, "%*s %1199s %127s %63s %u %llu",
                       sig_h, msg_h, pks_h, &nh, &ni) != 5) {
                puts("ERR parse");
                continue;
            }
            uint8_t sig[514], msg[32], pks[16], rec[16];
            if (hex_decode(sig_h, sig, 514) != 514 || hex_decode(msg_h, msg, 32) != 32 ||
                hex_decode(pks_h, pks, 16) != 16) {
                puts("ERR hex");
                continue;
            }
            int rc_v = shrincs_wots_c_pubkey_from_sig(rec, sig, msg, pks, (uint8_t)nh, (uint64_t)ni);
            if (rc_v == SHRINCS_OK) {
                printf("OK ");
                hex_print(rec, 16);
                putchar('\n');
            } else {
                puts("FAIL");
            }
        } else if (strcmp(cmd, "THASH") == 0) {
            char pks_h[64], msg_h[1200];
            unsigned nh, atype;
            unsigned long long ni;
            unsigned w1, w2, w3;
            if (sscanf(line, "%*s %63s %u %llu %u %u %u %u %1199s",
                       pks_h, &nh, &ni, &atype, &w1, &w2, &w3, msg_h) != 8) {
                puts("ERR parse");
                continue;
            }
            uint8_t pks[16], msg[512], addr[22], out[16];
            size_t mlen = hex_decode(msg_h, msg, 512);
            if (hex_decode(pks_h, pks, 16) != 16 || mlen == (size_t)-1) {
                puts("ERR hex");
                continue;
            }
            shrincs_adrs_pack(addr, (uint8_t)nh, (uint64_t)ni, (uint8_t)atype,
                              (uint32_t)w1, (uint32_t)w2, (uint32_t)w3);
            shrincs_thash(out, pks, addr, msg, mlen);
            printf("OK ");
            hex_print(addr, 22);
            putchar(' ');
            hex_print(out, 16);
            putchar('\n');
        }
    }
    return 0;
}
"""

# Clean-room C++20 stdin/stdout harness for bitcoin-dev src/crypto/shrincs.cpp.
# Includes a copy of shrincs.cpp in the temp dir to access internal wots_c_pubkey_from_sig
# and Hasher alongside public shrincs::Verify.
CPP_HARNESS_SRC = r"""
// SPDX-License-Identifier: MIT
#include <cstdint>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>

#include "shrincs_unit.cpp"

static std::vector<unsigned char> hex_dec(const std::string& h) {
    std::vector<unsigned char> out;
    out.reserve(h.size() / 2);
    for (size_t i = 0; i + 1 < h.size(); i += 2) {
        unsigned v = std::stoul(h.substr(i, 2), nullptr, 16);
        out.push_back(static_cast<unsigned char>(v));
    }
    return out;
}

static std::string hex_enc(std::span<const unsigned char> b) {
    static const char d[] = "0123456789abcdef";
    std::string s;
    s.reserve(b.size() * 2);
    for (unsigned char c : b) {
        s.push_back(d[c >> 4]);
        s.push_back(d[c & 0x0f]);
    }
    return s;
}

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    std::string line;
    while (std::getline(std::cin, line)) {
        if (line.empty()) continue;
        std::istringstream iss(line);
        std::string cmd;
        iss >> cmd;
        if (cmd == "WOTS_VERIFY") {
            std::string sig_h, msg_h, pks_h;
            unsigned nh;
            uint64_t ni;
            iss >> sig_h >> msg_h >> pks_h >> nh >> ni;
            auto sig = hex_dec(sig_h);
            auto msg = hex_dec(msg_h);
            auto pks = hex_dec(pks_h);
            shrincs::Hasher hasher(pks);
            auto rec = shrincs::wots_c_pubkey_from_sig(hasher, sig, msg, static_cast<uint8_t>(nh), ni);
            if (rec) {
                std::cout << "OK " << hex_enc(*rec) << "\n";
            } else {
                std::cout << "FAIL\n";
            }
        } else if (cmd == "THASH") {
            std::string pks_h, msg_h;
            unsigned nh, atype, w1, w2, w3;
            uint64_t ni;
            iss >> pks_h >> nh >> ni >> atype >> w1 >> w2 >> w3 >> msg_h;
            auto pks = hex_dec(pks_h);
            auto msg = hex_dec(msg_h);
            shrincs::Hasher hasher(pks);
            shrincs::Adrs adrs{
                static_cast<uint8_t>(nh), ni, static_cast<uint8_t>(atype), w1, w2, w3
            };
            auto packed = adrs.Pack();
            auto out = hasher.Tweaked(adrs, msg);
            std::cout << "OK " << hex_enc(packed) << " " << hex_enc(out) << "\n";
        } else if (cmd == "GRIND") {
            std::string pks_h, msg_h;
            unsigned nh, ctr;
            uint64_t ni;
            iss >> pks_h >> nh >> ni >> msg_h >> ctr;
            auto pks = hex_dec(pks_h);
            auto msg = hex_dec(msg_h);
            shrincs::Hasher hasher(pks);
            shrincs::Adrs adrs{static_cast<uint8_t>(nh), ni, shrincs::SF_WOTS_C_GRIND, 0, 0, 0};
            auto packed = adrs.Pack();
            auto out = hasher.Grind(adrs, msg, static_cast<uint16_t>(ctr));
            std::cout << "OK " << hex_enc(packed) << " " << hex_enc(out) << "\n";
        } else if (cmd == "FULL_VERIFY") {
            std::string msg_h, sig_h, ctx_h, pk_h;
            iss >> msg_h >> sig_h >> ctx_h >> pk_h;
            auto msg = (msg_h == "-") ? std::vector<unsigned char>{} : hex_dec(msg_h);
            auto sig = hex_dec(sig_h);
            auto ctx = (ctx_h == "-") ? std::vector<unsigned char>{} : hex_dec(ctx_h);
            auto pk = hex_dec(pk_h);
            bool ok = shrincs::Verify(msg, sig, ctx, pk);
            std::cout << (ok ? "VALID\n" : "INVALID\n");
        }
    }
    return 0;
}
"""

MUTANT_DESCS = {
    "M1": "Ignore tree_balanced in WotsCPrf word1",
    "M2": "Drop tree_balanced whenever tree_depth == 0 (upstream KAT survivor)",
    "M3": "Ignore tree_depth in WotsCPrf word1",
    "M4": "Drop tree_depth whenever tree_balanced == 0 (upstream KAT survivor)",
    "M5": "Truncate 64-bit node_index to low 32 bits in ADRS packing",
    "M6": "Drop node_height (force height = 0) in ADRS packing",
    "M7": "Conflate SF_WOTS_C_PRF with SF_WOTS_C_HASH (C++/verify-only: conflate SF_WOTS_C_PK with SF_WOTS_C_HASH)",
    "M8": "Drop hash_index (force word3 = 0) in WotsCHash / ADRS packing",
    "M9": "Drop chain_index (force word2 = 0) in WotsCHash / WotsCPrf / ADRS packing",
}


def mutate_c_tree(src_root: Path, dst_root: Path, mutant: str | None) -> None:
    shutil.copytree(src_root, dst_root)
    if mutant is None:
        return
    wots_p = dst_root / "src" / "wots.c"
    thash_p = dst_root / "src" / "thash.c"
    wots = wots_p.read_text(encoding="utf-8")
    thash = thash_p.read_text(encoding="utf-8")

    orig_w1 = "uint32_t word1 = ((uint32_t)tree_balanced << 24) + ((uint32_t)tree_depth << 16);"
    if mutant == "M1":
        assert orig_w1 in wots
        wots = wots.replace(orig_w1, "(void)tree_balanced; uint32_t word1 = ((uint32_t)tree_depth << 16);", 1)
    elif mutant == "M2":
        assert orig_w1 in wots
        wots = wots.replace(
            orig_w1,
            "uint32_t word1 = ((tree_depth == 0 ? 0u : (uint32_t)tree_balanced) << 24) + ((uint32_t)tree_depth << 16);",
            1,
        )
    elif mutant == "M3":
        assert orig_w1 in wots
        wots = wots.replace(orig_w1, "(void)tree_depth; uint32_t word1 = ((uint32_t)tree_balanced << 24);", 1)
    elif mutant == "M4":
        assert orig_w1 in wots
        wots = wots.replace(
            orig_w1,
            "uint32_t word1 = ((uint32_t)tree_balanced << 24) + ((!tree_balanced ? 0u : (uint32_t)tree_depth) << 16);",
            1,
        )
    elif mutant == "M5":
        old = "    addr[1] = (uint8_t)(index >> 56);"
        assert old in thash
        thash = thash.replace(old, "    index &= 0xFFFFFFFFULL;\n" + old, 1)
    elif mutant == "M6":
        old = "    addr[0] = height;"
        assert old in thash
        thash = thash.replace(old, "    (void)height; addr[0] = 0;", 1)
    elif mutant == "M7":
        old = "    shrincs_adrs_pack(addr, node_height, node_index, SF_WOTS_C_PRF, word1, chain_index, 0);"
        assert old in wots
        wots = wots.replace(
            old,
            "    shrincs_adrs_pack(addr, node_height, node_index, SF_WOTS_C_HASH, word1, chain_index, 0);",
            1,
        )
    elif mutant == "M8":
        old = "    addr[18] = (uint8_t)(word3 >> 24);"
        assert old in thash
        thash = thash.replace(old, "    word3 = 0;\n" + old, 1)
    elif mutant == "M9":
        old = "    addr[14] = (uint8_t)(word2 >> 24);"
        assert old in thash
        thash = thash.replace(old, "    word2 = 0;\n" + old, 1)
    else:
        raise ValueError(mutant)

    wots_p.write_text(wots, encoding="utf-8")
    thash_p.write_text(thash, encoding="utf-8")


def build_c_harness(tree: Path, work: Path, tag: str) -> Path:
    harness_c = work / f"harness_{tag}.c"
    harness_c.write_text(C_HARNESS_SRC, encoding="utf-8")
    objs = []
    for src in ("sha256.c", "thash.c", "util.c", "wots.c"):
        obj = work / f"{tag}_{src}.o"
        cmd = [
            "gcc", "-std=c99", "-Wall", "-Wextra", "-Wpedantic", "-Werror", "-O2",
            f"-I{tree}/include", f"-I{tree}/src",
            "-c", str(tree / "src" / src), "-o", str(obj),
        ]
        r = subprocess.run(cmd, capture_output=True, text=True)
        assert r.returncode == 0, f"C99 src compile failed ({tag}/{src}): {r.stderr}"
        objs.append(str(obj))
    exe = work / f"harness_{tag}"
    cmd = [
        "gcc", "-std=c99", "-Wall", "-Wextra", "-Wpedantic", "-Werror", "-O2",
        f"-I{tree}/include", f"-I{tree}/src",
        str(harness_c), *objs, "-o", str(exe),
    ]
    r = subprocess.run(cmd, capture_output=True, text=True)
    assert r.returncode == 0, f"C99 harness compile failed ({tag}): {r.stderr}"
    return exe


def run_upstream_c_tests(tree: Path, work: Path, tag: str) -> tuple[bool, str]:
    driver = work / f"driver_{tag}.c"
    driver.write_text("int run_wots_tests(void);\nint main(void) { return run_wots_tests() != 0; }\n", encoding="utf-8")
    exe = work / f"upstream_wots_{tag}"
    cmd = [
        "gcc", "-std=c99", "-D_POSIX_C_SOURCE=200809L",
        "-Wall", "-Wextra", "-Wpedantic", "-Werror", "-O2",
        f"-I{tree}/include", f"-I{tree}/src", f"-I{tree}/test",
        str(tree / "src" / "sha256.c"),
        str(tree / "src" / "thash.c"),
        str(tree / "src" / "util.c"),
        str(tree / "test" / "common.c"),
        str(tree / "test" / "wots" / "wots.c"),
        str(driver),
        "-o", str(exe),
    ]
    r = subprocess.run(cmd, capture_output=True, text=True)
    assert r.returncode == 0, f"Upstream test compile failed ({tag}): {r.stderr}"
    r2 = subprocess.run([str(exe)], cwd=str(tree), capture_output=True, text=True)
    return r2.returncode == 0, (r2.stdout + r2.stderr).strip()


def eval_c_lane(exe: Path, rows: list[dict[str, Any]], pad_bytes: int) -> tuple[int, list[str]]:
    """Run all applicable TVS-000071 rows through compiled C99 harness."""
    pad_key = "hgrind8" if pad_bytes == 8 else "hgrind4"
    other_pad_key = "hgrind4" if pad_bytes == 8 else "hgrind8"
    cmds: list[str] = []
    checks: list[tuple[str, str, Any]] = []

    for row in rows:
        cls = row["class"]
        inp = row["input"]
        exp = row["expected"]
        vid = row["id"]
        if cls in ("decoupled-grid", "survivor-killers", "index-height-isolation"):
            cmds.append(
                f"SIGN {inp['sk_seed']} {inp['pk_seed']} {inp['message_digest']} "
                f"{inp['node_height']} {inp['node_index']} {int(inp['tree_balanced'])} {inp['tree_depth']}"
            )
            checks.append((vid, "SIGN", (exp["pubkey"], exp[pad_key]["signature"])))
            if cls == "decoupled-grid" and pad_bytes == 8:
                # Also verify 4-byte H_grind sig is rejected by 8-byte verifier
                cmds.append(
                    f"VERIFY {exp[other_pad_key]['signature']} {inp['message_digest']} "
                    f"{inp['pk_seed']} {inp['node_height']} {inp['node_index']}"
                )
                checks.append((vid + ":crosspad", "REJECT_PK", exp["pubkey"]))
        elif cls == "adrs-isolation":
            if inp["adrs_type"] != 22:
                cmds.append(
                    f"THASH {inp['pk_seed']} {inp['node_height']} {inp['node_index']} "
                    f"{inp['adrs_type']} {inp['word1']} {inp['word2']} {inp['word3']} {inp['msg']}"
                )
                checks.append((vid, "THASH", (exp["adrs_hex"], exp["output"])))
        elif cls == "single-field-tamper":
            if inp["pad_bytes"] == pad_bytes:
                cmds.append(
                    f"VERIFY {inp['signature']} {inp['message_digest']} "
                    f"{inp['pk_seed']} {inp['node_height']} {inp['node_index']}"
                )
                checks.append((vid, "TAMPER", (exp["verify_status"], exp["recovered_pubkey"], exp["expected_pubkey"])))

    proc = subprocess.run([str(exe)], input="\n".join(cmds) + "\n", capture_output=True, text=True)
    assert proc.returncode == 0, f"C harness crashed: {proc.stderr}"
    out_lines = proc.stdout.splitlines()
    assert len(out_lines) == len(checks), f"Line mismatch: {len(out_lines)} vs {len(checks)}"

    failures: list[str] = []
    for (vid, kind, expect), got in zip(checks, out_lines):
        if kind == "SIGN":
            exp_pk, exp_sig = expect
            parts = got.split()
            if len(parts) != 4 or parts[0] != "OK" or parts[1] != exp_pk or parts[2] != exp_sig or parts[3] != exp_pk:
                failures.append(vid)
        elif kind == "REJECT_PK":
            if got.startswith("OK ") and got.split()[1] == expect:
                failures.append(vid)
        elif kind == "THASH":
            exp_adrs, exp_out = expect
            parts = got.split()
            if len(parts) != 3 or parts[0] != "OK" or parts[1] != exp_adrs or parts[2] != exp_out:
                failures.append(vid)
        elif kind == "TAMPER":
            exp_st, exp_rec, exp_pk = expect
            if exp_st == "verify_failed":
                if got != "FAIL":
                    failures.append(vid)
            else:
                parts = got.split()
                if len(parts) != 2 or parts[0] != "OK" or parts[1] != exp_rec or parts[1] == exp_pk:
                    failures.append(vid)
    return len(checks), failures


def build_cpp_harness(bdev_root: Path, work: Path, mutant: str | None) -> Path:
    tag = mutant or "honest"
    src_cpp = (bdev_root / "src" / "crypto" / "shrincs.cpp").read_text(encoding="utf-8")
    # Open the anonymous namespace so our clean-room test harness can call wots_c_pubkey_from_sig/Hasher
    src_cpp = src_cpp.replace("namespace {", "namespace /* tv71_open */", 1)
    src_cpp = src_cpp.replace("} // namespace\n", "// end tv71_open\n", 1)
    # Wait: cleanly keep `namespace shrincs {` open without nested anonymous namespace:
    src_cpp = (bdev_root / "src" / "crypto" / "shrincs.cpp").read_text(encoding="utf-8")
    src_cpp = src_cpp.replace("namespace {\n", "// anonymous namespace opened for clean-room white-box verifier test\n", 1)
    src_cpp = src_cpp.replace("} // namespace\n", "// end opened namespace\n", 1)

    if mutant == "M5":
        old = "        WriteBE64(out.data() + 1, index);"
        assert old in src_cpp
        src_cpp = src_cpp.replace(old, "        WriteBE64(out.data() + 1, index & 0xFFFFFFFFULL);", 1)
    elif mutant == "M6":
        old = "        out[0] = height;"
        assert old in src_cpp
        src_cpp = src_cpp.replace(old, "        out[0] = 0;", 1)
    elif mutant == "M7":
        old = "    return hasher.Tweaked({.height = node_height, .index = node_index, .type = SF_WOTS_C_PK}, wots_pk);"
        assert old in src_cpp
        src_cpp = src_cpp.replace(
            old,
            "    return hasher.Tweaked({.height = node_height, .index = node_index, .type = SF_WOTS_C_HASH}, wots_pk);",
            1,
        )
    elif mutant == "M8":
        old = "        WriteBE32(out.data() + 18, word3);"
        assert old in src_cpp
        src_cpp = src_cpp.replace(old, "        WriteBE32(out.data() + 18, 0);", 1)
    elif mutant == "M9":
        old = "        WriteBE32(out.data() + 14, word2);"
        assert old in src_cpp
        src_cpp = src_cpp.replace(old, "        WriteBE32(out.data() + 14, 0);", 1)
    elif mutant is not None:
        raise ValueError(mutant)

    unit_dir = work / f"cpp_{tag}"
    unit_dir.mkdir(parents=True, exist_ok=True)
    (unit_dir / "shrincs_unit.cpp").write_text(src_cpp, encoding="utf-8")
    harness_cpp = unit_dir / "harness.cpp"
    harness_cpp.write_text(CPP_HARNESS_SRC, encoding="utf-8")
    exe = unit_dir / f"bdev_harness_{tag}"
    cmd = [
        "g++", "-std=c++20", "-O2",
        f"-I{unit_dir}", f"-I{bdev_root}/src",
        str(harness_cpp),
        str(bdev_root / "src" / "crypto" / "sha256.cpp"),
        str(bdev_root / "src" / "crypto" / "sha256_sse4.cpp"),
        "-o", str(exe),
    ]
    r = subprocess.run(cmd, capture_output=True, text=True)
    assert r.returncode == 0, f"C++20 compile failed ({tag}): {r.stderr}"
    return exe


def eval_cpp_lane(exe: Path, rows: list[dict[str, Any]]) -> tuple[int, list[str]]:
    cmds: list[str] = []
    checks: list[tuple[str, str, Any]] = []
    for row in rows:
        cls = row["class"]
        inp = row["input"]
        exp = row["expected"]
        vid = row["id"]
        if cls in ("decoupled-grid", "survivor-killers", "index-height-isolation"):
            cmds.append(
                f"WOTS_VERIFY {exp['hgrind8']['signature']} {inp['message_digest']} "
                f"{inp['pk_seed']} {inp['node_height']} {inp['node_index']}"
            )
            checks.append((vid, "WOTS_OK", exp["pubkey"]))
            if cls == "decoupled-grid":
                cmds.append(
                    f"WOTS_VERIFY {exp['hgrind4']['signature']} {inp['message_digest']} "
                    f"{inp['pk_seed']} {inp['node_height']} {inp['node_index']}"
                )
                checks.append((vid + ":crosspad", "REJECT_PK", exp["pubkey"]))
        elif cls == "adrs-isolation":
            if inp["adrs_type"] == 22:
                cmds.append(
                    f"GRIND {inp['pk_seed']} {inp['node_height']} {inp['node_index']} {inp['msg']} {inp['counter']}"
                )
                checks.append((vid, "THASH", (exp["adrs_hex"], exp["output_hgrind8"])))
            else:
                cmds.append(
                    f"THASH {inp['pk_seed']} {inp['node_height']} {inp['node_index']} "
                    f"{inp['adrs_type']} {inp['word1']} {inp['word2']} {inp['word3']} {inp['msg']}"
                )
                checks.append((vid, "THASH", (exp["adrs_hex"], exp["output"])))
        elif cls == "single-field-tamper":
            if inp["pad_bytes"] == 8:
                cmds.append(
                    f"WOTS_VERIFY {inp['signature']} {inp['message_digest']} "
                    f"{inp['pk_seed']} {inp['node_height']} {inp['node_index']}"
                )
                checks.append((vid, "TAMPER", (exp["verify_status"], exp["recovered_pubkey"], exp["expected_pubkey"])))
        elif cls in ("stateful-bridge-valid", "stateful-bridge-tamper"):
            mh = inp["message"] or "-"
            ch = inp["ctx"] or "-"
            cmds.append(f"FULL_VERIFY {mh} {inp['signature']} {ch} {inp['pubkey']}")
            checks.append((vid, "FULL", exp["valid"]))

    proc = subprocess.run([str(exe)], input="\n".join(cmds) + "\n", capture_output=True, text=True)
    assert proc.returncode == 0, f"C++ harness crashed: {proc.stderr}"
    out_lines = proc.stdout.splitlines()
    assert len(out_lines) == len(checks), f"C++ line mismatch: {len(out_lines)} vs {len(checks)}"

    failures: list[str] = []
    for (vid, kind, expect), got in zip(checks, out_lines):
        if kind == "WOTS_OK":
            parts = got.split()
            if len(parts) != 2 or parts[0] != "OK" or parts[1] != expect:
                failures.append(vid)
        elif kind == "REJECT_PK":
            if got.startswith("OK ") and got.split()[1] == expect:
                failures.append(vid)
        elif kind == "THASH":
            exp_adrs, exp_out = expect
            parts = got.split()
            if len(parts) != 3 or parts[0] != "OK" or parts[1] != exp_adrs or parts[2] != exp_out:
                failures.append(vid)
        elif kind == "TAMPER":
            exp_st, exp_rec, exp_pk = expect
            if exp_st == "verify_failed":
                if got != "FAIL":
                    failures.append(vid)
            else:
                parts = got.split()
                if len(parts) != 2 or parts[0] != "OK" or parts[1] != exp_rec or parts[1] == exp_pk:
                    failures.append(vid)
        elif kind == "FULL":
            if got != ("VALID" if expect else "INVALID"):
                failures.append(vid)
    return len(checks), failures


def load_python_lane(bip_impl_path: Path, work: Path, mutant: str | None) -> Any:
    tag = mutant or "honest"
    src = bip_impl_path.read_text(encoding="utf-8")
    old_w1 = "word1=(self.tree_shape << 24) + (self.tree_depth << 16),"
    if mutant == "M1":
        assert old_w1 in src
        src = src.replace(old_w1, "word1=(self.tree_depth << 16),", 1)
    elif mutant == "M2":
        assert old_w1 in src
        src = src.replace(
            old_w1,
            "word1=((0 if self.tree_depth == 0 else self.tree_shape) << 24) + (self.tree_depth << 16),",
            1,
        )
    elif mutant == "M3":
        assert old_w1 in src
        src = src.replace(old_w1, "word1=(self.tree_shape << 24),", 1)
    elif mutant == "M4":
        assert old_w1 in src
        src = src.replace(
            old_w1,
            "word1=(self.tree_shape << 24) + ((0 if self.tree_shape == 0 else self.tree_depth) << 16),",
            1,
        )
    elif mutant == "M5":
        old = "+ to_bytes(self.index, 8)"
        assert old in src
        src = src.replace(old, "+ to_bytes(self.index & 0xFFFFFFFF, 8)", 1)
    elif mutant == "M6":
        old = "(to_bytes(self.height, 1)"
        assert old in src
        src = src.replace(old, "(to_bytes(0, 1)", 1)
    elif mutant == "M7":
        old = "      SF_WOTS_C_PRF,\n"
        assert old in src
        src = src.replace(old, "      SF_WOTS_C_HASH,\n", 1)
    elif mutant == "M8":
        old = "+ to_bytes(word3, 4))"
        assert old in src
        src = src.replace(old, "+ to_bytes(0, 4))", 1)
    elif mutant == "M9":
        old = "+ to_bytes(word2, 4)"
        assert old in src
        src = src.replace(old, "+ to_bytes(0, 4)", 1)
    elif mutant is not None:
        raise ValueError(mutant)

    mod_path = work / f"shrincs_bip_{tag}.py"
    mod_path.write_text(src, encoding="utf-8")
    spec = importlib.util.spec_from_file_location(f"shrincs_bip_{tag}", mod_path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def eval_python_lane(mod: Any, rows: list[dict[str, Any]]) -> tuple[int, list[str]]:
    checked = 0
    failures: list[str] = []
    for row in rows:
        cls = row["class"]
        inp = row["input"]
        exp = row["expected"]
        vid = row["id"]
        if cls in ("decoupled-grid", "survivor-killers", "index-height-isolation"):
            checked += 1
            sk = bytes.fromhex(inp["sk_seed"])
            pks = bytes.fromhex(inp["pk_seed"])
            msg = bytes.fromhex(inp["message_digest"])
            pk = mod.wots_c_pubkey_gen(sk, pks, inp["node_height"], inp["node_index"], inp["tree_balanced"], inp["tree_depth"])
            sig = mod.wots_c_sign(msg, sk, pks, inp["node_height"], inp["node_index"], inp["tree_balanced"], inp["tree_depth"])
            rec = mod.wots_c_pubkey_from_sig(sig, msg, pks, inp["node_height"], inp["node_index"])
            if pk.hex() != exp["pubkey"] or sig.hex() != exp["hgrind8"]["signature"] or rec is None or rec.hex() != exp["pubkey"]:
                failures.append(vid)
            if cls == "decoupled-grid":
                checked += 1
                cross = mod.wots_c_pubkey_from_sig(
                    bytes.fromhex(exp["hgrind4"]["signature"]), msg, pks, inp["node_height"], inp["node_index"]
                )
                if cross is not None and cross.hex() == exp["pubkey"]:
                    failures.append(vid + ":crosspad")
        elif cls == "adrs-isolation":
            checked += 1
            pks = bytes.fromhex(inp["pk_seed"])
            m = bytes.fromhex(inp["msg"])
            at = inp["adrs_type"]
            if at == 22:
                adrs = mod.WotsCGrind(inp["node_height"], inp["node_index"])
                out = mod.H_grind(pks, adrs, m, inp["counter"])
                if adrs.serialize().hex() != exp["adrs_hex"] or out.hex() != exp["output_hgrind8"]:
                    failures.append(vid)
            elif at == 16:
                adrs = mod.WotsCHash(inp["node_height"], inp["node_index"], inp["word2"], inp["word3"])
                out = mod.F(pks, adrs, m)
                if adrs.serialize().hex() != exp["adrs_hex"] or out.hex() != exp["output"]:
                    failures.append(vid)
            elif at == 21:
                adrs = mod.WotsCPrf(
                    inp["node_height"],
                    inp["node_index"],
                    (inp["word1"] >> 24) & 0xFF,
                    (inp["word1"] >> 16) & 0xFF,
                    inp["word2"],
                )
                out = mod.PRF(pks, m, adrs)
                if adrs.serialize().hex() != exp["adrs_hex"] or out.hex() != exp["output"]:
                    failures.append(vid)
            elif at == 17:
                adrs = mod.WotsCPk(inp["node_height"], inp["node_index"])
                out = mod.T_sf(pks, adrs, m)
                if adrs.serialize().hex() != exp["adrs_hex"] or out.hex() != exp["output"]:
                    failures.append(vid)
            else:
                raise ValueError(f"Unexpected adrs_type {at}")
        elif cls == "single-field-tamper":
            if inp["pad_bytes"] == 8:
                checked += 1
                rec = mod.wots_c_pubkey_from_sig(
                    bytes.fromhex(inp["signature"]),
                    bytes.fromhex(inp["message_digest"]),
                    bytes.fromhex(inp["pk_seed"]),
                    inp["node_height"],
                    inp["node_index"],
                )
                if exp["verify_status"] == "verify_failed":
                    if rec is not None:
                        failures.append(vid)
                else:
                    if rec is None or rec.hex() != exp["recovered_pubkey"] or rec.hex() == exp["expected_pubkey"]:
                        failures.append(vid)
        elif cls in ("stateful-bridge-valid", "stateful-bridge-tamper"):
            checked += 1
            ok = mod.shrincs_verify(
                bytes.fromhex(inp["message"]),
                bytes.fromhex(inp["signature"]),
                bytes.fromhex(inp["ctx"]),
                bytes.fromhex(inp["pubkey"]),
            )
            if bool(ok) != bool(exp["valid"]):
                failures.append(vid)
    return checked, failures


def main() -> int:
    ap = argparse.ArgumentParser(description="4-lane cross-verifier and 9-mutant kill matrix for TVS-000071.")
    ap.add_argument("--vectors", required=True, help="Path to vectors.jsonl")
    ap.add_argument("--libshrincs-main", required=True, help="Pinned PIN-R4-libshrincs checkout dir (e33b4a62)")
    ap.add_argument("--libshrincs-hgrind", required=True, help="Pinned PIN-R4-libshrincs-hgrind checkout dir (db679c57)")
    ap.add_argument("--bip-impl", required=True, help="Pinned PIN-R4-bip-impl impl/shrincs.py file (aba7b302)")
    ap.add_argument("--bitcoin-dev", required=True, help="Pinned PIN-R4-net-node checkout dir (d8b78453)")
    ap.add_argument("--report", required=True, help="Output JSON kill matrix report path")
    args = ap.parse_args()

    vp = Path(args.vectors)
    vfiles = ([vp / "vectors.jsonl"] + sorted(vp.glob("vectors-*.jsonl"))) if vp.is_dir() else [vp]
    rows = [
        json.loads(line)
        for vf in vfiles
        for line in vf.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    main_dir = Path(args.libshrincs_main)
    hgrind_dir = Path(args.libshrincs_hgrind)
    bip_py = Path(args.bip_impl)
    bdev_dir = Path(args.bitcoin_dev)

    report: dict[str, Any] = {
        "tvs_id": "TVS-000071",
        "vector_count": len(rows),
        "honest_lanes": {},
        "upstream_mutant_survival": {"e33b4a62": {}, "db679c57": {}},
        "tvs_mutant_kills": {"e33b4a62": {}, "db679c57": {}, "aba7b302": {}, "d8b78453": {}},
    }

    with tempfile.TemporaryDirectory(prefix="tvs71_") as tmp:
        work = Path(tmp)

        # 1. Honest 4-lane verification
        for lane_id, src_dir, pad_b in [
            ("PIN-R4-libshrincs@e33b4a62", main_dir, 4),
            ("PIN-R4-libshrincs-hgrind@db679c57", hgrind_dir, 8),
        ]:
            t_dir = work / f"honest_{pad_b}"
            mutate_c_tree(src_dir, t_dir, None)
            exe = build_c_harness(t_dir, work, f"honest_{pad_b}")
            n_chk, fails = eval_c_lane(exe, rows, pad_b)
            assert not fails, f"Honest C lane {lane_id} failed: {fails[:5]}"
            report["honest_lanes"][lane_id] = {"checked": n_chk, "failures": 0}
            print(f"HONEST {lane_id}: {n_chk}/{n_chk} PASS")

        py_honest = load_python_lane(bip_py, work, None)
        n_chk, fails = eval_python_lane(py_honest, rows)
        assert not fails, f"Honest Python lane failed: {fails[:5]}"
        report["honest_lanes"]["PIN-R4-bip-impl@aba7b302"] = {"checked": n_chk, "failures": 0}
        print(f"HONEST PIN-R4-bip-impl@aba7b302: {n_chk}/{n_chk} PASS")

        cpp_honest = build_cpp_harness(bdev_dir, work, None)
        n_chk, fails = eval_cpp_lane(cpp_honest, rows)
        assert not fails, f"Honest C++ lane failed: {fails[:5]}"
        report["honest_lanes"]["PIN-R4-net-node@d8b78453"] = {"checked": n_chk, "failures": 0}
        print(f"HONEST PIN-R4-net-node@d8b78453: {n_chk}/{n_chk} PASS")

        # 2. 9-mutant matrix across both C pins (upstream tests + TVS-000071) & Python
        for mut in ["M1", "M2", "M3", "M4", "M5", "M6", "M7", "M8", "M9"]:
            for key, src_dir, pad_b in [("e33b4a62", main_dir, 4), ("db679c57", hgrind_dir, 8)]:
                m_dir = work / f"{key}_{mut}"
                mutate_c_tree(src_dir, m_dir, mut)
                up_ok, up_out = run_upstream_c_tests(m_dir, work, f"{key}_{mut}")
                report["upstream_mutant_survival"][key][mut] = {
                    "survived_upstream_tests": up_ok,
                    "description": MUTANT_DESCS[mut],
                }
                exe = build_c_harness(m_dir, work, f"{key}_{mut}")
                n_chk, fails = eval_c_lane(exe, rows, pad_b)
                report["tvs_mutant_kills"][key][mut] = {
                    "killed": len(fails) > 0,
                    "failing_checks": len(fails),
                    "total_checks": n_chk,
                    "first_killer": fails[0] if fails else None,
                }
                assert len(fails) > 0, f"TVS-000071 failed to kill {mut} on {key}!"

            py_mut = load_python_lane(bip_py, work, mut)
            n_chk, fails = eval_python_lane(py_mut, rows)
            report["tvs_mutant_kills"]["aba7b302"][mut] = {
                "killed": len(fails) > 0,
                "failing_checks": len(fails),
                "total_checks": n_chk,
                "first_killer": fails[0] if fails else None,
            }
            assert len(fails) > 0, f"TVS-000071 failed to kill {mut} on Python!"
            print(
                f"MUTANT {mut}: upstream(e33b)={'SURVIVED' if report['upstream_mutant_survival']['e33b4a62'][mut]['survived_upstream_tests'] else 'killed'} "
                f"upstream(db67)={'SURVIVED' if report['upstream_mutant_survival']['db679c57'][mut]['survived_upstream_tests'] else 'killed'} | "
                f"TVS kills: e33b={report['tvs_mutant_kills']['e33b4a62'][mut]['failing_checks']} "
                f"db67={report['tvs_mutant_kills']['db679c57'][mut]['failing_checks']} "
                f"py={report['tvs_mutant_kills']['aba7b302'][mut]['failing_checks']}"
            )

        # 3. 5 verifier mutants (M5-M9) on compiled C++20 bitcoin-dev shrincs.cpp
        for mut in ["M5", "M6", "M7", "M8", "M9"]:
            cpp_mut = build_cpp_harness(bdev_dir, work, mut)
            n_chk, fails = eval_cpp_lane(cpp_mut, rows)
            report["tvs_mutant_kills"]["d8b78453"][mut] = {
                "killed": len(fails) > 0,
                "failing_checks": len(fails),
                "total_checks": n_chk,
                "first_killer": fails[0] if fails else None,
            }
            assert len(fails) > 0, f"TVS-000071 failed to kill {mut} on C++20!"
            print(f"MUTANT {mut} (C++20 d8b78453): KILLED ({len(fails)}/{n_chk}, first={fails[0]})")

    # Verify M2 and M4 survived upstream on both C pins
    for key in ("e33b4a62", "db679c57"):
        assert report["upstream_mutant_survival"][key]["M2"]["survived_upstream_tests"] is True
        assert report["upstream_mutant_survival"][key]["M4"]["survived_upstream_tests"] is True

    out_p = Path(args.report)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"\nALL 4 HONEST LANES PASSED AND 100% MUTANTS KILLED (9/9, 9/9, 9/9, 5/5)! Report: {out_p}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
