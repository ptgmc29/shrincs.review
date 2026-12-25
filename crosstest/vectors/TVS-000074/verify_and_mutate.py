#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""4-lane verification and 9-mutant kill-matrix runner for TVS-000074 (TASK-116134, slot 2).

Designed to run inside a `--network none` container with all four pinned R4
repositories mounted read-only:
  - --libshrincs-main   PIN-R4-libshrincs        (e33b4a62a686330f68b043e1c75ff70deeb8db71)
  - --libshrincs-hgrind PIN-R4-libshrincs-hgrind (db679c5747bb63d21c9f4e6859b92b4729a0b672)
  - --bip-impl          PIN-R4-bip-impl          (aba7b302fbd97059a52f06c3feb2acde9d3f56e0)
  - --net-node          PIN-R4-net-node          (d8b78453361927175ce9c3c4465bd9294659f26a)

Does NOT modify any pinned checkout. Compiles C99 with:
  gcc -std=c99 -Wall -Wextra -Wpedantic -Werror -O2
(adding -D_POSIX_C_SOURCE=200809L only for upstream test sources using getline)
and C++20 with:
  g++ -std=c++20 -O2 -DDISABLE_OPTIMIZED_SHA256

All acceptance-critical invariants use explicit RuntimeError checks (unaffected
by `python3 -O`) and fail closed with a non-zero exit status on any discrepancy.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import types
from collections import Counter
from pathlib import Path

EXPECTED_PINS = {
    "libshrincs_main": "e33b4a62a686330f68b043e1c75ff70deeb8db71",
    "libshrincs_hgrind": "db679c5747bb63d21c9f4e6859b92b4729a0b672",
    "bip_impl": "aba7b302fbd97059a52f06c3feb2acde9d3f56e0",
    "net_node": "d8b78453361927175ce9c3c4465bd9294659f26a",
}

EXPECTED_BLOBS = [
    ("libshrincs_main", "src/wots.c", "d0db3c28eadc26b2223f9b7ed020b97979503176"),
    ("libshrincs_main", "src/thash.c", "6a8ec13a6345620d144a56056629e4587ce85068"),
    ("libshrincs_main", "test/wots/wots.c", "c95f590331b38c33036d65324a75166d200d1ddf"),
    ("libshrincs_main", "test/spec/vectors/wots_c.kat", "b082d3a07d192cf5344adde03c5fe049c37ab0ed"),
    ("libshrincs_hgrind", "src/wots.c", "8d81ad3ea14c124067a5d65f4013bf82bd4da92f"),
    ("libshrincs_hgrind", "test/spec/vectors/wots_c.kat", "3c579fbde5bbab5c4477b827ad0aeea3805ef18b"),
    ("bip_impl", "impl/shrincs.py", "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"),
    ("net_node", "src/crypto/shrincs.cpp", "74d6838f409dd5d9856c448f94de7663683cc78b"),
]

REQUIRED_CLASSES = {
    "cross_shape_grid": 72,
    "killer_pairs_m2_m4": 8,
    "index_height_isolation": 16,
    "adrs_type_word_separation": 16,
    "single_field_tamper": 44,
    "stateful_py_to_cpp_bridge": 60,
}

SUPPORTED_OPS = {
    "wots_c_cross_shape",
    "wots_c_shape_pair",
    "wots_c_index_iso",
    "wots_c_height_iso",
    "adrs_primitive",
    "wots_c_prf",
    "wots_c_f",
    "wots_c_t_sf",
    "adrs_type_collision_check",
    "wots_c_tamper",
    "wots_c_hgrind_cross_pad",
    "shrincs_stateful_verify",
}

TRIPLE_OPS = {
    "wots_c_cross_shape",
    "wots_c_shape_pair",
    "wots_c_index_iso",
    "wots_c_height_iso",
}

C_DRIVER_SRC = r"""
#include <inttypes.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* Include wots.c directly to exercise both public API and static ADRS/PRF/F/T_sf/H_grind helpers. */
#include "wots.c"

static int hex_val(char c) {
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'f') return c - 'a' + 10;
    if (c >= 'A' && c <= 'F') return c - 'A' + 10;
    return -1;
}

static int from_hex(const char *s, uint8_t *out, size_t max_len, size_t *out_len) {
    size_t n = strlen(s);
    if (n % 2 != 0 || n / 2 > max_len) return -1;
    for (size_t i = 0; i < n / 2; i++) {
        int hi = hex_val(s[2 * i]);
        int lo = hex_val(s[2 * i + 1]);
        if (hi < 0 || lo < 0) return -1;
        out[i] = (uint8_t)((hi << 4) | lo);
    }
    *out_len = n / 2;
    return 0;
}

static void print_hex(const uint8_t *b, size_t n) {
    for (size_t i = 0; i < n; i++) printf("%02x", b[i]);
}

static uint64_t parse_u64(const char *s) {
    return (uint64_t)strtoull(s, NULL, 10);
}

static uint32_t parse_u32(const char *s) {
    return (uint32_t)strtoul(s, NULL, 10);
}

int main(void) {
    char line[4096];
    while (fgets(line, sizeof(line), stdin) != NULL) {
        size_t len = strlen(line);
        while (len > 0 && (line[len - 1] == '\n' || line[len - 1] == '\r')) line[--len] = '\0';
        if (len == 0) continue;

        char *tok[16];
        int nt = 0;
        char *p = strtok(line, " ");
        while (p != NULL && nt < 16) {
            tok[nt++] = p;
            p = strtok(NULL, " ");
        }
        if (nt < 2) return 2;
        const char *op = tok[0];
        const char *vid = tok[1];

        if (strcmp(op, "TRIPLE") == 0) {
            uint8_t sk[16], pk_seed[16], dig[32], pk[16], sig[514], rec[16];
            size_t sl = 0, pl = 0, dl = 0;
            if (nt != 9 || from_hex(tok[2], sk, 16, &sl) || sl != 16 ||
                from_hex(tok[3], pk_seed, 16, &pl) || pl != 16 ||
                from_hex(tok[4], dig, 32, &dl) || dl != 32) return 3;
            uint8_t h = (uint8_t)parse_u32(tok[5]);
            uint64_t idx = parse_u64(tok[6]);
            bool bal = parse_u32(tok[7]) != 0;
            uint8_t depth = (uint8_t)parse_u32(tok[8]);
            shrincs_wots_c_pubkey_gen(pk, sk, pk_seed, h, idx, bal, depth);
            int s_rc = shrincs_wots_c_sign(sig, dig, sk, pk_seed, h, idx, bal, depth);
            int v_rc = shrincs_wots_c_pubkey_from_sig(rec, sig, dig, pk_seed, h, idx);
            uint32_t ctr = ((uint32_t)sig[0] << 8) | (uint32_t)sig[1];
            printf("TRIPLE %s %d %d %u ", vid, s_rc, v_rc, ctr);
            print_hex(pk, 16); putchar(' ');
            print_hex(sig, 514); putchar(' ');
            print_hex(rec, 16); putchar('\n');
        } else if (strcmp(op, "RECOVER") == 0 || strcmp(op, "XPAD_RECOVER") == 0) {
            uint8_t sig[514], dig[32], pk_seed[16], rec[16];
            size_t sgl = 0, dl = 0, pl = 0;
            if (nt != 7 || from_hex(tok[2], sig, 514, &sgl) || sgl != 514 ||
                from_hex(tok[3], dig, 32, &dl) || dl != 32 ||
                from_hex(tok[4], pk_seed, 16, &pl) || pl != 16) return 4;
            uint8_t h = (uint8_t)parse_u32(tok[5]);
            uint64_t idx = parse_u64(tok[6]);
            uint32_t ctr = ((uint32_t)sig[0] << 8) | (uint32_t)sig[1];
            uint8_t hashed[16], digits[32];
            shrincs_wots_c_h_grind(hashed, pk_seed, h, idx, dig, ctr);
            shrincs_wots_c_base_2b(digits, hashed);
            uint32_t sum = 0;
            for (int i = 0; i < 32; i++) sum += digits[i];
            int rc = shrincs_wots_c_pubkey_from_sig(rec, sig, dig, pk_seed, h, idx);
            printf("%s %s %d %u ", op, vid, rc, sum);
            if (rc == SHRINCS_OK) print_hex(rec, 16); else printf("NONE");
            putchar('\n');
        } else if (strcmp(op, "THASH") == 0) {
            uint8_t pk_seed[16], msg[512], addr[22], out[16];
            size_t pl = 0, ml = 0;
            if (nt != 10 || from_hex(tok[2], pk_seed, 16, &pl) || pl != 16 ||
                from_hex(tok[9], msg, 512, &ml)) return 5;
            shrincs_adrs_pack(addr, (uint8_t)parse_u32(tok[3]), parse_u64(tok[4]),
                              (uint8_t)parse_u32(tok[5]), parse_u32(tok[6]), parse_u32(tok[7]), parse_u32(tok[8]));
            shrincs_thash(out, pk_seed, addr, msg, ml);
            printf("THASH %s ", vid); print_hex(addr, 22); putchar(' '); print_hex(out, 16); putchar('\n');
        } else if (strcmp(op, "HGRIND") == 0) {
            uint8_t pk_seed[16], dig[32], out[16];
            size_t pl = 0, dl = 0;
            if (nt != 7 || from_hex(tok[2], pk_seed, 16, &pl) || pl != 16 ||
                from_hex(tok[5], dig, 32, &dl) || dl != 32) return 6;
            shrincs_wots_c_h_grind(out, pk_seed, (uint8_t)parse_u32(tok[3]), parse_u64(tok[4]), dig, parse_u32(tok[6]));
            printf("HGRIND %s ", vid); print_hex(out, 16); putchar('\n');
        } else if (strcmp(op, "PRF") == 0) {
            uint8_t pk_seed[16], sk_seed[16], out[16];
            size_t pl = 0, sl = 0;
            if (nt != 9 || from_hex(tok[2], pk_seed, 16, &pl) || pl != 16 ||
                from_hex(tok[3], sk_seed, 16, &sl) || sl != 16) return 7;
            shrincs_wots_c_prf(out, pk_seed, sk_seed, (uint8_t)parse_u32(tok[4]), parse_u64(tok[5]),
                               parse_u32(tok[6]) != 0, (uint8_t)parse_u32(tok[7]), parse_u32(tok[8]));
            printf("PRF %s ", vid); print_hex(out, 16); putchar('\n');
        } else if (strcmp(op, "FSTEP") == 0) {
            uint8_t pk_seed[16], msg[16], out[16];
            size_t pl = 0, ml = 0;
            if (nt != 8 || from_hex(tok[2], pk_seed, 16, &pl) || pl != 16 ||
                from_hex(tok[7], msg, 16, &ml) || ml != 16) return 8;
            shrincs_wots_c_f(out, pk_seed, (uint8_t)parse_u32(tok[3]), parse_u64(tok[4]),
                             parse_u32(tok[5]), parse_u32(tok[6]), msg);
            printf("FSTEP %s ", vid); print_hex(out, 16); putchar('\n');
        } else if (strcmp(op, "TSF") == 0) {
            uint8_t pk_seed[16], tips[512], out[16];
            size_t pl = 0, tl = 0;
            if (nt != 6 || from_hex(tok[2], pk_seed, 16, &pl) || pl != 16 ||
                from_hex(tok[5], tips, 512, &tl) || tl != 512) return 9;
            shrincs_wots_c_t_sf(out, pk_seed, (uint8_t)parse_u32(tok[3]), parse_u64(tok[4]), tips);
            printf("TSF %s ", vid); print_hex(out, 16); putchar('\n');
        } else {
            return 10;
        }
    }
    return 0;
}
"""

CPP_DRIVER_FOOTER = r"""
#include <cstdlib>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>

static int drv_hex_val(char c) {
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'f') return c - 'a' + 10;
    if (c >= 'A' && c <= 'F') return c - 'A' + 10;
    return -1;
}

static std::vector<unsigned char> drv_from_hex(const std::string& s) {
    if (s == "-") return {};
    std::vector<unsigned char> out;
    out.reserve(s.size() / 2);
    for (size_t i = 0; i < s.size(); i += 2) {
        int hi = drv_hex_val(s[i]);
        int lo = drv_hex_val(s[i + 1]);
        out.push_back(static_cast<unsigned char>((hi << 4) | lo));
    }
    return out;
}

static std::string drv_to_hex(std::span<const unsigned char> b) {
    static constexpr char H[] = "0123456789abcdef";
    std::string out;
    out.reserve(b.size() * 2);
    for (unsigned char c : b) {
        out.push_back(H[c >> 4]);
        out.push_back(H[c & 0x0f]);
    }
    return out;
}

int main() {
    std::string line;
    while (std::getline(std::cin, line)) {
        if (line.empty()) continue;
        std::istringstream iss(line);
        std::string op, vid;
        iss >> op >> vid;
        if (op == "VERIFY") {
            std::string msg_h, sig_h, ctx_h, pk_h;
            iss >> msg_h >> sig_h >> ctx_h >> pk_h;
            auto msg = drv_from_hex(msg_h);
            auto sig = drv_from_hex(sig_h);
            auto ctx = drv_from_hex(ctx_h);
            auto pk = drv_from_hex(pk_h);
            bool ok = shrincs::Verify(msg, sig, ctx, pk);
            std::cout << "VERIFY " << vid << " " << (ok ? 1 : 0) << "\n";
        } else if (op == "RECOVER" || op == "XPAD_RECOVER") {
            std::string sig_h, dig_h, pk_h;
            unsigned h = 0;
            uint64_t idx = 0;
            iss >> sig_h >> dig_h >> pk_h >> h >> idx;
            auto sig = drv_from_hex(sig_h);
            auto dig = drv_from_hex(dig_h);
            auto pk_seed = drv_from_hex(pk_h);
            shrincs::Hasher hasher{pk_seed};
            uint16_t ctr = static_cast<uint16_t>((uint16_t(sig[0]) << 8) | uint16_t(sig[1]));
            auto hashed = hasher.Grind({.height = static_cast<uint8_t>(h), .index = idx, .type = shrincs::SF_WOTS_C_GRIND}, dig, ctr);
            auto nibs = shrincs::Nibbles<shrincs::WOTS_C_CHAIN_COUNT>(hashed);
            unsigned sum = 0;
            for (uint8_t d : nibs) sum += d;
            auto rec = shrincs::wots_c_pubkey_from_sig(hasher, sig, dig, static_cast<uint8_t>(h), idx);
            std::cout << op << " " << vid << " " << (rec ? 0 : -1) << " " << sum << " "
                      << (rec ? drv_to_hex(*rec) : "NONE") << "\n";
        } else if (op == "THASH") {
            std::string pk_h, msg_h;
            unsigned h = 0, ty = 0;
            uint64_t idx = 0;
            uint32_t w1 = 0, w2 = 0, w3 = 0;
            iss >> pk_h >> h >> idx >> ty >> w1 >> w2 >> w3 >> msg_h;
            auto pk_seed = drv_from_hex(pk_h);
            auto msg = drv_from_hex(msg_h);
            shrincs::Hasher hasher{pk_seed};
            shrincs::Adrs a{.height = static_cast<uint8_t>(h), .index = idx, .type = static_cast<uint8_t>(ty), .word1 = w1, .word2 = w2, .word3 = w3};
            auto packed = a.Pack();
            auto out = hasher.Tweaked(a, msg);
            std::cout << "THASH " << vid << " " << drv_to_hex(packed) << " " << drv_to_hex(out) << "\n";
        } else if (op == "HGRIND") {
            std::string pk_h, dig_h;
            unsigned h = 0, ctr = 0;
            uint64_t idx = 0;
            iss >> pk_h >> h >> idx >> dig_h >> ctr;
            auto pk_seed = drv_from_hex(pk_h);
            auto dig = drv_from_hex(dig_h);
            shrincs::Hasher hasher{pk_seed};
            shrincs::Adrs a{.height = static_cast<uint8_t>(h), .index = idx, .type = shrincs::SF_WOTS_C_GRIND};
            auto out = hasher.Grind(a, dig, static_cast<uint16_t>(ctr));
            std::cout << "HGRIND " << vid << " " << drv_to_hex(out) << "\n";
        } else if (op == "FSTEP") {
            std::string pk_h, msg_h;
            unsigned h = 0;
            uint64_t idx = 0;
            uint32_t ci = 0, hi = 0;
            iss >> pk_h >> h >> idx >> ci >> hi >> msg_h;
            auto pk_seed = drv_from_hex(pk_h);
            auto msg = drv_from_hex(msg_h);
            shrincs::Hasher hasher{pk_seed};
            shrincs::Node node{};
            std::copy_n(msg.begin(), shrincs::N, node.begin());
            hasher.Chain({.height = static_cast<uint8_t>(h), .index = idx, .type = shrincs::SF_WOTS_C_HASH, .word2 = ci, .word3 = hi}, node);
            std::cout << "FSTEP " << vid << " " << drv_to_hex(node) << "\n";
        } else if (op == "TSF") {
            std::string pk_h, tips_h;
            unsigned h = 0;
            uint64_t idx = 0;
            iss >> pk_h >> h >> idx >> tips_h;
            auto pk_seed = drv_from_hex(pk_h);
            auto tips = drv_from_hex(tips_h);
            shrincs::Hasher hasher{pk_seed};
            auto out = hasher.Tweaked({.height = static_cast<uint8_t>(h), .index = idx, .type = shrincs::SF_WOTS_C_PK}, tips);
            std::cout << "TSF " << vid << " " << drv_to_hex(out) << "\n";
        } else {
            return 2;
        }
    }
    return 0;
}
"""

C_MUTANTS = [
    ("M1", "ignore tree_balanced", "src/wots.c",
     "uint32_t word1 = ((uint32_t)tree_balanced << 24) + ((uint32_t)tree_depth << 16);",
     "(void)tree_balanced; uint32_t word1 = ((uint32_t)tree_depth << 16);"),
    ("M2", "drop tree_balanced when tree_depth == 0 (upstream survivor)", "src/wots.c",
     "uint32_t word1 = ((uint32_t)tree_balanced << 24) + ((uint32_t)tree_depth << 16);",
     "uint32_t word1 = ((uint32_t)(tree_depth == 0 ? 0 : tree_balanced) << 24) + ((uint32_t)tree_depth << 16);"),
    ("M3", "ignore tree_depth", "src/wots.c",
     "uint32_t word1 = ((uint32_t)tree_balanced << 24) + ((uint32_t)tree_depth << 16);",
     "(void)tree_depth; uint32_t word1 = ((uint32_t)tree_balanced << 24);"),
    ("M4", "drop tree_depth when tree_balanced == 0 (upstream survivor)", "src/wots.c",
     "uint32_t word1 = ((uint32_t)tree_balanced << 24) + ((uint32_t)tree_depth << 16);",
     "uint32_t word1 = ((uint32_t)tree_balanced << 24) + ((uint32_t)(tree_balanced ? tree_depth : 0) << 16);"),
    ("M5", "truncate node_index to 32 bits", "src/thash.c",
     "addr[0] = height;",
     "addr[0] = height; index &= UINT64_C(0xffffffff);"),
    ("M6", "drop node_height", "src/thash.c",
     "addr[0] = height;",
     "(void)height; addr[0] = 0;"),
    ("M7", "conflate SF_WOTS_C_PRF (21) with SF_WOTS_C_HASH (16)", "src/thash.c",
     "addr[9] = address_type;",
     "addr[9] = (address_type == 21 ? 16 : address_type);"),
    ("M8", "drop hash_index in shrincs_wots_c_f", "src/wots.c",
     "shrincs_adrs_pack(addr, node_height, node_index, SF_WOTS_C_HASH, 0, chain_index, hash_index);",
     "(void)hash_index; shrincs_adrs_pack(addr, node_height, node_index, SF_WOTS_C_HASH, 0, chain_index, 0);"),
    ("M9", "drop chain_index in shrincs_wots_c_f", "src/wots.c",
     "shrincs_adrs_pack(addr, node_height, node_index, SF_WOTS_C_HASH, 0, chain_index, hash_index);",
     "(void)chain_index; shrincs_adrs_pack(addr, node_height, node_index, SF_WOTS_C_HASH, 0, 0, hash_index);"),
]

# Verify-only C++ lane has four exact task mutants (M5, M6, M8, M9) plus one
# distinct verify-only domain-conflation substitute because shrincs.cpp does not define SF_WOTS_C_PRF.
CPP_MUTANTS = [
    ("M5", "exact", "truncate node_index to 32 bits in Adrs::Pack",
     "WriteBE64(out.data() + 1, index);",
     "WriteBE64(out.data() + 1, index & 0xffffffffULL);"),
    ("M6", "exact", "drop node_height in Adrs::Pack",
     "out[0] = height;",
     "out[0] = 0;"),
    ("M7_verify_only_pk_hash_conflation", "verify_only_substitute",
     "conflate SF_WOTS_C_PK (17) with SF_WOTS_C_HASH (16) in Adrs::Pack (substitute; verify-only lane lacks SF_WOTS_C_PRF)",
     "out[9] = type;",
     "out[9] = (type == SF_WOTS_C_PK ? SF_WOTS_C_HASH : type);"),
    ("M8", "exact", "drop hash_index in wots_c_pubkey_from_sig",
     "hasher.Chain({.height = node_height, .index = node_index, .type = SF_WOTS_C_HASH, .word2 = i, .word3 = j}, node);",
     "hasher.Chain({.height = node_height, .index = node_index, .type = SF_WOTS_C_HASH, .word2 = i, .word3 = 0}, node);"),
    ("M9", "exact", "drop chain_index in wots_c_pubkey_from_sig",
     "hasher.Chain({.height = node_height, .index = node_index, .type = SF_WOTS_C_HASH, .word2 = i, .word3 = j}, node);",
     "hasher.Chain({.height = node_height, .index = node_index, .type = SF_WOTS_C_HASH, .word2 = 0, .word3 = j}, node);"),
]

PY_MUTANTS = [
    ("M1", "ignore tree_shape in WotsCPrf",
     "word1=(self.tree_shape << 24) + (self.tree_depth << 16),",
     "word1=(self.tree_depth << 16),"),
    ("M2", "drop tree_shape when tree_depth == 0 in WotsCPrf",
     "word1=(self.tree_shape << 24) + (self.tree_depth << 16),",
     "word1=((0 if self.tree_depth == 0 else self.tree_shape) << 24) + (self.tree_depth << 16),"),
    ("M3", "ignore tree_depth in WotsCPrf",
     "word1=(self.tree_shape << 24) + (self.tree_depth << 16),",
     "word1=(self.tree_shape << 24),"),
    ("M4", "drop tree_depth when tree_shape == 0 in WotsCPrf",
     "word1=(self.tree_shape << 24) + (self.tree_depth << 16),",
     "word1=(self.tree_shape << 24) + ((self.tree_depth if self.tree_shape else 0) << 16),"),
    ("M5", "truncate node_index to 32 bits in Address.pack",
     "to_bytes(self.index, 8)",
     "to_bytes(self.index & 0xffffffff, 8)"),
    ("M6", "drop node_height in Address.pack",
     "to_bytes(self.height, 1)",
     "to_bytes(0, 1)"),
    ("M7", "conflate SF_WOTS_C_PRF (21) with SF_WOTS_C_HASH (16) in WotsCPrf.serialize",
     "return self.pack(\n      SF_WOTS_C_PRF,",
     "return self.pack(\n      SF_WOTS_C_HASH,"),
    ("M8", "drop hash_index in WotsCHash.serialize",
     "return self.pack(SF_WOTS_C_HASH, word2=self.chain_index, word3=self.hash_index)",
     "return self.pack(SF_WOTS_C_HASH, word2=self.chain_index, word3=0)"),
    ("M9", "drop chain_index in WotsCHash.serialize",
     "return self.pack(SF_WOTS_C_HASH, word2=self.chain_index, word3=self.hash_index)",
     "return self.pack(SF_WOTS_C_HASH, word2=0, word3=self.hash_index)"),
]


def require(cond: bool, msg: str) -> None:
    if not cond:
        raise RuntimeError(msg)


def _git_head(repo: Path) -> str:
    head_file = repo / ".git" / "HEAD"
    raw = head_file.read_text(encoding="utf-8").strip()
    if raw.startswith("ref: "):
        ref = raw[5:].strip()
        ref_path = repo / ".git" / ref
        if ref_path.is_file():
            return ref_path.read_text(encoding="utf-8").strip()
        packed = repo / ".git" / "packed-refs"
        if packed.is_file():
            for line in packed.read_text(encoding="utf-8").splitlines():
                if line.endswith(" " + ref) and not line.startswith("#"):
                    return line.split()[0].strip()
    return raw


def _git_blob_sha1(path: Path) -> str:
    data = path.read_bytes()
    return hashlib.sha1(f"blob {len(data)}\0".encode("ascii") + data).hexdigest()


def _validate_vectors(rows: list[dict]) -> tuple[dict[str, dict], dict[str, int]]:
    require(len(rows) > 0, "vectors.jsonl is empty")
    rows_by_id: dict[str, dict] = {}
    cat_counts: Counter[str] = Counter()
    bridge_valid = 0
    bridge_tamper = 0

    for idx, r in enumerate(rows, start=1):
        require(isinstance(r, dict), f"line {idx}: row must be object")
        require(r.get("format") == "shrincs-vector/1", f"line {idx}: invalid format")
        vid = r.get("id")
        require(isinstance(vid, str) and vid.strip() != "", f"line {idx}: missing id")
        require(vid not in rows_by_id, f"duplicate vector id: {vid}")
        op = r.get("op")
        require(op in SUPPORTED_OPS, f"{vid}: unsupported op {op!r}")
        cat = r.get("category")
        require(isinstance(cat, str) and cat.strip() != "", f"{vid}: missing category")
        rows_by_id[vid] = r
        cat_counts[cat] += 1
        if op == "shrincs_stateful_verify":
            if r["expected"]["valid"] is True:
                bridge_valid += 1
            else:
                bridge_tamper += 1

    for cat, min_n in REQUIRED_CLASSES.items():
        require(cat_counts[cat] >= min_n, f"class {cat}: {cat_counts[cat]} < required {min_n}")
    require(bridge_valid >= 36, f"stateful bridge valid count {bridge_valid} < 36")
    require(bridge_tamper >= 24, f"stateful bridge tamper count {bridge_tamper} < 24")

    # Relational check on killer pairs
    pair_rows = [r for r in rows if r["category"] == "killer_pairs_m2_m4"]
    for r in pair_rows:
        pid = r["input"]["partner_id"]
        require(pid in rows_by_id, f"{r['id']}: missing partner_id {pid}")
        partner = rows_by_id[pid]
        for k in ("sk_seed", "pk_seed", "message_digest", "node_height", "node_index"):
            require(r["input"][k] == partner["input"][k], f"{r['id']}: pair anchor mismatch on {k}")
        require(r["expected"]["pk"] != partner["expected"]["pk"], f"{r['id']}: pair PK collision")
        require(r["expected"]["partner_pk"] == partner["expected"]["pk"], f"{r['id']}: partner_pk mismatch")

    # F04: Enforce unique tamper operational inputs across all single-field tamper rows
    seen_tamper_keys: set[tuple] = set()
    for r in rows:
        if r["op"] in ("wots_c_tamper", "wots_c_hgrind_cross_pad"):
            inp = r["input"]
            tkey = (
                inp["expected_pk"],
                inp["signature"],
                inp["message_digest"],
                inp["pk_seed"],
                inp["node_height"],
                inp["node_index"],
            )
            require(tkey not in seen_tamper_keys, f"duplicate tamper operational input: {r['id']}")
            seen_tamper_keys.add(tkey)

    # F03: Enforce zero WOTS+C one-time-key reuse across valid stateful bridge rows
    seen_ots_keys: set[tuple[str, int, int]] = set()
    for r in rows:
        if r["op"] == "shrincs_stateful_verify" and r["expected"]["valid"] is True:
            inp = r["input"]
            ots_key = (inp["pubkey"], inp["leaf_height"], inp["leaf_index"])
            require(ots_key not in seen_ots_keys, f"WOTS+C OTS reuse on valid bridge row: {r['id']}")
            seen_ots_keys.add(ots_key)

    return rows_by_id, dict(sorted(cat_counts.items()))


def _build_c_requests(rows: list[dict]) -> tuple[str, set[tuple[str, str]]]:
    lines: list[str] = []
    expected_keys: set[tuple[str, str]] = set()

    def add(req_op: str, key_id: str, line: str) -> None:
        lines.append(line)
        key = (req_op, key_id)
        require(key not in expected_keys, f"duplicate C request key {key}")
        expected_keys.add(key)

    for r in rows:
        vid = r["id"]
        op = r["op"]
        inp = r["input"]
        if op in TRIPLE_OPS:
            add(
                "TRIPLE", vid,
                f"TRIPLE {vid} {inp['sk_seed']} {inp['pk_seed']} {inp['message_digest']} "
                f"{inp['node_height']} {inp['node_index']} {inp['tree_balanced']} {inp['tree_depth']}",
            )
        elif op == "adrs_primitive":
            if inp["addr_type"] == 22:
                add(
                    "HGRIND", vid,
                    f"HGRIND {vid} {inp['pk_seed']} {inp['node_height']} {inp['node_index']} "
                    f"{inp['digest']} {inp['counter']}",
                )
            else:
                add(
                    "THASH", vid,
                    f"THASH {vid} {inp['pk_seed']} {inp['node_height']} {inp['node_index']} "
                    f"{inp['addr_type']} {inp['word1']} {inp['word2']} {inp['word3']} {inp['msg']}",
                )
        elif op == "wots_c_prf":
            add(
                "PRF", vid,
                f"PRF {vid} {inp['pk_seed']} {inp['sk_seed']} {inp['node_height']} {inp['node_index']} "
                f"{inp['tree_balanced']} {inp['tree_depth']} {inp['chain_index']}",
            )
        elif op == "wots_c_f":
            add(
                "FSTEP", vid,
                f"FSTEP {vid} {inp['pk_seed']} {inp['node_height']} {inp['node_index']} "
                f"{inp['chain_index']} {inp['hash_index']} {inp['msg']}",
            )
        elif op == "wots_c_t_sf":
            add(
                "TSF", vid,
                f"TSF {vid} {inp['pk_seed']} {inp['node_height']} {inp['node_index']} {inp['tips']}",
            )
        elif op == "adrs_type_collision_check":
            add(
                "THASH", f"{vid}#prf",
                f"THASH {vid}#prf {inp['pk_seed']} {inp['node_height']} {inp['node_index']} "
                f"21 {inp['word1']} {inp['word2']} {inp['word3']} {inp['msg']}",
            )
            add(
                "THASH", f"{vid}#hash",
                f"THASH {vid}#hash {inp['pk_seed']} {inp['node_height']} {inp['node_index']} "
                f"16 {inp['word1']} {inp['word2']} {inp['word3']} {inp['msg']}",
            )
        elif op in ("wots_c_tamper", "wots_c_hgrind_cross_pad"):
            add(
                "RECOVER", vid,
                f"RECOVER {vid} {inp['signature']} {inp['message_digest']} {inp['pk_seed']} "
                f"{inp['node_height']} {inp['node_index']}",
            )
    return "\n".join(lines) + "\n", expected_keys


def _build_cpp_requests(rows: list[dict]) -> tuple[str, set[tuple[str, str]]]:
    lines: list[str] = []
    expected_keys: set[tuple[str, str]] = set()

    def add(req_op: str, key_id: str, line: str) -> None:
        lines.append(line)
        key = (req_op, key_id)
        require(key not in expected_keys, f"duplicate C++ request key {key}")
        expected_keys.add(key)

    for r in rows:
        vid = r["id"]
        op = r["op"]
        inp = r["input"]
        if op == "shrincs_stateful_verify":
            msg_h = inp["message"] or "-"
            ctx_h = inp["ctx"] or "-"
            add("VERIFY", vid, f"VERIFY {vid} {msg_h} {inp['signature']} {ctx_h} {inp['pubkey']}")
        elif op in TRIPLE_OPS:
            add(
                "RECOVER", vid,
                f"RECOVER {vid} {r['expected']['sig_8b']} {inp['message_digest']} {inp['pk_seed']} "
                f"{inp['node_height']} {inp['node_index']}",
            )
        elif op in ("wots_c_tamper", "wots_c_hgrind_cross_pad"):
            add(
                "RECOVER", vid,
                f"RECOVER {vid} {inp['signature']} {inp['message_digest']} {inp['pk_seed']} "
                f"{inp['node_height']} {inp['node_index']}",
            )
        elif op == "adrs_primitive":
            if inp["addr_type"] == 22:
                add(
                    "HGRIND", vid,
                    f"HGRIND {vid} {inp['pk_seed']} {inp['node_height']} {inp['node_index']} "
                    f"{inp['digest']} {inp['counter']}",
                )
            elif inp["addr_type"] != 21:
                add(
                    "THASH", vid,
                    f"THASH {vid} {inp['pk_seed']} {inp['node_height']} {inp['node_index']} "
                    f"{inp['addr_type']} {inp['word1']} {inp['word2']} {inp['word3']} {inp['msg']}",
                )
        elif op == "wots_c_f":
            add(
                "FSTEP", vid,
                f"FSTEP {vid} {inp['pk_seed']} {inp['node_height']} {inp['node_index']} "
                f"{inp['chain_index']} {inp['hash_index']} {inp['msg']}",
            )
        elif op == "wots_c_t_sf":
            add(
                "TSF", vid,
                f"TSF {vid} {inp['pk_seed']} {inp['node_height']} {inp['node_index']} {inp['tips']}",
            )
    return "\n".join(lines) + "\n", expected_keys


def _build_xpad_requests(rows: list[dict], sig_by_id: dict[str, str]) -> tuple[str, set[tuple[str, str]]]:
    lines: list[str] = []
    expected_keys: set[tuple[str, str]] = set()
    for r in rows:
        if r["op"] not in TRIPLE_OPS:
            continue
        vid = r["id"]
        inp = r["input"]
        sig_h = sig_by_id[vid]
        lines.append(
            f"XPAD_RECOVER {vid} {sig_h} {inp['message_digest']} {inp['pk_seed']} "
            f"{inp['node_height']} {inp['node_index']}"
        )
        expected_keys.add(("XPAD_RECOVER", vid))
    return "\n".join(lines) + "\n", expected_keys


def _eval_c_output(
    stdout: str,
    expected_keys: set[tuple[str, str]],
    rows_by_id: dict[str, dict],
    pad_bytes: int,
    collect_triples: bool = False,
) -> tuple[int, int, str | None, str | None, dict[str, dict]]:
    seen_keys: set[tuple[str, str]] = set()
    checked = 0
    matched = 0
    first_mismatch: str | None = None
    first_detail: str | None = None
    triples: dict[str, dict] = {}

    for line in stdout.splitlines():
        if not line.strip():
            continue
        parts = line.split()
        op, vid = parts[0], parts[1]
        key = (op, vid)
        require(key in expected_keys, f"unexpected C response key {key}")
        require(key not in seen_keys, f"duplicate C response key {key}")
        seen_keys.add(key)

        if op == "THASH" and (vid.endswith("#prf") or vid.endswith("#hash")):
            base_id, tag = vid.split("#", 1)
            row = rows_by_id[base_id]
            checked += 1
            exp_hex = row["expected"]["out_prf" if tag == "prf" else "out_hash"]
            got_hex = parts[3]
            if got_hex == exp_hex:
                matched += 1
            elif first_mismatch is None:
                first_mismatch = base_id
                first_detail = f"type_byte9_{tag}: got {got_hex[:16]} != exp {exp_hex[:16]}"
            continue

        row = rows_by_id[vid]
        exp = row["expected"]
        checked += 1
        ok = True
        detail = ""
        if op == "TRIPLE":
            s_rc, v_rc, ctr = int(parts[2]), int(parts[3]), int(parts[4])
            pk_g, sig_g, rec_g = parts[5], parts[6], parts[7]
            if collect_triples:
                triples[vid] = {"s_rc": s_rc, "v_rc": v_rc, "ctr": ctr, "pk": pk_g, "sig": sig_g, "rec": rec_g}
            exp_sig = exp["sig_8b"] if pad_bytes == 8 else exp["sig_4b"]
            exp_ctr = exp["counter_8b"] if pad_bytes == 8 else exp["counter_4b"]
            if s_rc != 0 or v_rc != 0 or pk_g != exp["pk"] or rec_g != exp["pk"]:
                ok = False
                detail = f"pk_mismatch: got {pk_g[:16]} != exp {exp['pk'][:16]}"
            elif sig_g != exp_sig or ctr != exp_ctr:
                ok = False
                detail = f"sig_mismatch (pad={pad_bytes}): ctr {ctr} != {exp_ctr}"
        elif op == "RECOVER":
            rc, sm, rec_g = int(parts[2]), int(parts[3]), parts[4]
            if row["op"] == "wots_c_hgrind_cross_pad" and row["input"]["verifier_pad_bytes"] != pad_bytes:
                checked -= 1
                continue
            if row["op"] == "wots_c_tamper" and pad_bytes != 8:
                checked -= 1
                continue
            exp_valid = exp["valid"]
            exp_rec = exp["recovered_pk"]
            got_ok = (rc == 0 and rec_g == row["input"]["expected_pk"])
            if got_ok != exp_valid or sm != exp["digest_sum"] or (rc == 0 and rec_g != exp_rec) or (rc != 0 and exp_rec is not None):
                ok = False
                detail = f"recover_mismatch: rc={rc} sum={sm} exp_sum={exp['digest_sum']}"
        elif op == "THASH":
            if parts[2] != exp["adrs"] or parts[3] != exp["out"]:
                ok = False
                detail = f"thash_mismatch: got {parts[3][:16]} != exp {exp['out'][:16]}"
        elif op == "HGRIND":
            exp_h = exp["out_8b"] if pad_bytes == 8 else exp["out_4b"]
            if parts[2] != exp_h:
                ok = False
                detail = f"hgrind_mismatch: got {parts[2][:16]} != exp {exp_h[:16]}"
        elif op in ("PRF", "FSTEP", "TSF"):
            if parts[2] != exp["out"]:
                ok = False
                detail = f"{op.lower()}_mismatch: got {parts[2][:16]} != exp {exp['out'][:16]}"
        else:
            raise RuntimeError(f"unknown C op {op}")

        if ok:
            matched += 1
        elif first_mismatch is None:
            first_mismatch = vid
            first_detail = detail

    require(seen_keys == expected_keys, f"C response mismatch: missing={len(expected_keys - seen_keys)}, extra={len(seen_keys - expected_keys)}")
    return checked, matched, first_mismatch, first_detail, triples


def _eval_cpp_output(
    stdout: str,
    expected_keys: set[tuple[str, str]],
    rows_by_id: dict[str, dict],
) -> tuple[int, int, str | None, str | None]:
    seen_keys: set[tuple[str, str]] = set()
    checked = 0
    matched = 0
    first_mismatch: str | None = None
    first_detail: str | None = None

    for line in stdout.splitlines():
        if not line.strip():
            continue
        parts = line.split()
        op, vid = parts[0], parts[1]
        key = (op, vid)
        require(key in expected_keys, f"unexpected C++ response key {key}")
        require(key not in seen_keys, f"duplicate C++ response key {key}")
        seen_keys.add(key)

        row = rows_by_id[vid]
        exp = row["expected"]
        checked += 1
        ok = True
        detail = ""
        if op == "VERIFY":
            got_ok = parts[2] == "1"
            if got_ok != exp["valid"]:
                ok = False
                detail = f"verify_mismatch: got {got_ok} != exp {exp['valid']}"
        elif op == "RECOVER":
            rc, sm, rec_g = int(parts[2]), int(parts[3]), parts[4]
            if row["op"] in TRIPLE_OPS:
                if rc != 0 or rec_g != exp["pk"]:
                    ok = False
                    detail = f"wots_recover_mismatch: rc={rc} got {rec_g[:16]} != exp {exp['pk'][:16]}"
            elif row["op"] == "wots_c_hgrind_cross_pad" and row["input"]["verifier_pad_bytes"] != 8:
                checked -= 1
                continue
            else:
                got_ok = (rc == 0 and rec_g == row["input"]["expected_pk"])
                if got_ok != exp["valid"] or sm != exp["digest_sum"] or (rc == 0 and rec_g != exp["recovered_pk"]) or (rc != 0 and exp["recovered_pk"] is not None):
                    ok = False
                    detail = f"tamper_recover_mismatch: rc={rc} sum={sm}"
        elif op == "THASH":
            if parts[2] != exp["adrs"] or parts[3] != exp["out"]:
                ok = False
                detail = "thash_mismatch"
        elif op == "HGRIND":
            if parts[2] != exp["out_8b"]:
                ok = False
                detail = "hgrind_mismatch"
        elif op in ("FSTEP", "TSF"):
            if parts[2] != exp["out"]:
                ok = False
                detail = f"{op.lower()}_mismatch"
        else:
            raise RuntimeError(f"unknown C++ op {op}")

        if ok:
            matched += 1
        elif first_mismatch is None:
            first_mismatch = vid
            first_detail = detail

    require(seen_keys == expected_keys, f"C++ response mismatch: missing={len(expected_keys - seen_keys)}, extra={len(seen_keys - expected_keys)}")
    return checked, matched, first_mismatch, first_detail


def _eval_xpad_output(
    stdout: str,
    expected_keys: set[tuple[str, str]],
    rows_by_id: dict[str, dict],
) -> dict:
    seen_keys: set[tuple[str, str]] = set()
    total = 0
    accepted = 0
    bad_sum = 0
    pk_mismatch = 0
    grid_total = 0
    grid_accepted = 0

    for line in stdout.splitlines():
        if not line.strip():
            continue
        parts = line.split()
        op, vid = parts[0], parts[1]
        key = (op, vid)
        require(op == "XPAD_RECOVER" and key in expected_keys and key not in seen_keys, f"bad xpad key {key}")
        seen_keys.add(key)

        row = rows_by_id[vid]
        rc = int(parts[2])
        rec_g = parts[4]
        total += 1
        is_grid = row["category"] == "cross_shape_grid"
        if is_grid:
            grid_total += 1
        if rc == 0 and rec_g == row["expected"]["pk"]:
            accepted += 1
            if is_grid:
                grid_accepted += 1
        elif rc != 0:
            bad_sum += 1
        else:
            pk_mismatch += 1

    require(seen_keys == expected_keys, "xpad response count mismatch")
    return {
        "total": total,
        "accepted": accepted,
        "rejected": total - accepted,
        "rejected_bad_sum": bad_sum,
        "rejected_pk_mismatch": pk_mismatch,
        "grid_total": grid_total,
        "grid_accepted": grid_accepted,
        "grid_rejected": grid_total - grid_accepted,
    }


def _parse_upstream_output(out: str, rc: int) -> dict:
    kat_line = re.search(
        r"^\s*test_wots_kat_reference\s+\.\.\.\s+(ok|FAIL)(?:\s+\(([^)]*)\))?$",
        out,
        re.MULTILINE,
    )
    require(kat_line is not None, f"missing test_wots_kat_reference line in upstream output:\n{out}")
    kat_status = kat_line.group(1)
    kat_detail = kat_line.group(2) or ""
    kat_passed_before_fail: int | None = None
    if kat_status == "ok":
        m_ok = re.match(r"(\d+)\s+cases(?:,\s*(\d+)\s+more)?", kat_detail)
        require(m_ok is not None, f"KAT ok line missing executed case count: {kat_detail!r}")
        kat_passed: int | None = int(m_ok.group(1))
        kat_absent: int | None = int(m_ok.group(2)) if m_ok.group(2) else 0
        kat_failed = False
    else:
        m_fail = re.match(r"after\s+(\d+)\s+ok", kat_detail)
        if m_fail:
            kat_passed_before_fail = int(m_fail.group(1))
        kat_passed = None
        kat_absent = None
        kat_failed = True

    rt_ok = len(re.findall(r"^\s+test_wots_(?!kat_reference)\S+\s+\.\.\.\s+ok$", out, re.MULTILINE))
    rt_fail = len(re.findall(r"^\s+test_wots_(?!kat_reference)\S+\s+\.\.\.\s+FAIL\b", out, re.MULTILINE))
    require(rt_ok + rt_fail == 10, f"expected 10 runtime tests, observed ok={rt_ok} fail={rt_fail}")
    return {
        "exit_code": rc,
        "kat_status": kat_status,
        "kat_file_blocks": 37,
        "kat_passed": kat_passed,
        "kat_absent": kat_absent,
        "kat_passed_before_fail": kat_passed_before_fail,
        "kat_failed": kat_failed,
        "runtime_total": 10,
        "runtime_passed": rt_ok,
        "runtime_failed": rt_fail,
        "passed": rc == 0 and not kat_failed and rt_fail == 0,
    }


def _run_c_lane(
    label: str,
    repo: Path,
    pad_bytes: int,
    rows_by_id: dict[str, dict],
    c_reqs: str,
    expected_keys: set[tuple[str, str]],
    tmp_root: Path,
) -> tuple[dict, list[dict], dict[str, dict], Path]:
    flags = ["-std=c99", "-Wall", "-Wextra", "-Wpedantic", "-Werror", "-O2"]
    lane_results: list[dict] = []
    baseline_summary: dict = {}
    baseline_triples: dict[str, dict] = {}
    baseline_drv_bin: Path | None = None

    variants = [("baseline", "unmutated", None, None, None)] + [
        (mid, desc, rel, old, new) for mid, desc, rel, old, new in C_MUTANTS
    ]
    for vid, desc, rel, old, new in variants:
        bdir = tmp_root / f"{label}_{vid}"
        bdir.mkdir(parents=True, exist_ok=True)
        src_dir = bdir / "src"
        test_dir = bdir / "test"
        shutil.copytree(repo / "src", src_dir)
        # Copy test/ alongside mutated src/ so test/wots/wots.c:20's `#include "../../src/wots.c"`
        # compiles the mutated src/wots.c rather than the unmutated read-only repo copy.
        shutil.copytree(repo / "test", test_dir)
        if rel is not None:
            target = bdir / rel
            txt = target.read_text(encoding="utf-8")
            require(txt.count(old) == 1, f"{label} {vid}: expected 1 match in {rel}, got {txt.count(old)}")
            target.write_text(txt.replace(old, new, 1), encoding="utf-8")

        drv_c = bdir / "driver.c"
        drv_c.write_text(C_DRIVER_SRC, encoding="utf-8")
        drv_bin = bdir / "driver"
        up_bin = bdir / "upstream_tests"

        subprocess.run(
            ["gcc", *flags, f"-I{repo / 'include'}", f"-I{src_dir}",
             str(drv_c), str(src_dir / "sha256.c"), str(src_dir / "thash.c"), str(src_dir / "util.c"),
             "-o", str(drv_bin)],
            check=True,
        )
        subprocess.run(
            ["gcc", *flags, "-D_POSIX_C_SOURCE=200809L", f"-I{repo / 'include'}", f"-I{src_dir}", f"-I{test_dir}",
             str(test_dir / "runner.c"), str(test_dir / "common.c"),
             str(test_dir / "sha256/sha256.c"), str(test_dir / "wots/wots.c"),
             str(src_dir / "sha256.c"), str(src_dir / "thash.c"), str(src_dir / "util.c"),
             "-o", str(up_bin)],
            check=True,
        )

        up_proc = subprocess.run([str(up_bin)], cwd=str(repo), capture_output=True, text=True)
        up_info = _parse_upstream_output(up_proc.stdout + up_proc.stderr, up_proc.returncode)

        drv_proc = subprocess.run([str(drv_bin)], input=c_reqs, capture_output=True, text=True, check=True)
        checked, matched, first_kill, detail, triples = _eval_c_output(
            drv_proc.stdout, expected_keys, rows_by_id, pad_bytes, collect_triples=(vid == "baseline")
        )

        if vid == "baseline":
            require(up_info["passed"], f"{label} baseline upstream failed: {up_info}")
            require(up_info["kat_passed"] == 33 and up_info["kat_absent"] == 4, f"{label} unexpected KAT counts: {up_info}")
            require(checked == matched, f"{label} baseline TVS mismatch: {matched}/{checked} ({first_kill}: {detail})")
            baseline_summary = {
                "checked": checked,
                "matched": matched,
                "upstream": up_info,
            }
            baseline_triples = triples
            baseline_drv_bin = drv_bin
        else:
            lane_results.append({
                "mutant": vid,
                "kind": "exact",
                "description": desc,
                "file": rel,
                "upstream_survived": up_info["passed"],
                "upstream": up_info,
                "tvs_killed": matched < checked,
                "tvs_checked": checked,
                "tvs_matched": matched,
                "first_killing_vector": first_kill,
                "detail": detail,
            })

    require(baseline_drv_bin is not None, f"{label}: missing baseline binary")
    return baseline_summary, lane_results, baseline_triples, baseline_drv_bin


def _run_cpp_lane(
    repo: Path,
    rows_by_id: dict[str, dict],
    cpp_reqs: str,
    expected_keys: set[tuple[str, str]],
    tmp_root: Path,
) -> tuple[dict, list[dict], Path]:
    flags = ["-std=c++20", "-O2", "-DDISABLE_OPTIMIZED_SHA256"]
    lane_results: list[dict] = []
    baseline_summary: dict = {}
    baseline_drv_bin: Path | None = None

    variants = [("baseline", "baseline", "unmutated", None, None)] + list(CPP_MUTANTS)
    orig_cpp = (repo / "src/crypto/shrincs.cpp").read_text(encoding="utf-8")
    for vid, kind, desc, old, new in variants:
        bdir = tmp_root / f"cpp_{vid}"
        bdir.mkdir(parents=True, exist_ok=True)
        src_text = orig_cpp
        if old is not None:
            require(src_text.count(old) == 1, f"cpp {vid}: expected 1 match, got {src_text.count(old)}")
            src_text = src_text.replace(old, new, 1)
        drv_cpp = bdir / "driver_shrincs.cpp"
        drv_cpp.write_text(src_text + "\n" + CPP_DRIVER_FOOTER, encoding="utf-8")
        drv_bin = bdir / "driver_cpp"

        subprocess.run(
            ["g++", *flags, f"-I{repo / 'src'}", str(drv_cpp), str(repo / "src/crypto/sha256.cpp"), "-o", str(drv_bin)],
            check=True,
        )
        proc = subprocess.run([str(drv_bin)], input=cpp_reqs, capture_output=True, text=True, check=True)
        checked, matched, first_kill, detail = _eval_cpp_output(proc.stdout, expected_keys, rows_by_id)
        if vid == "baseline":
            require(checked == matched, f"cpp baseline mismatch: {matched}/{checked} ({first_kill}: {detail})")
            baseline_summary = {"checked": checked, "matched": matched}
            baseline_drv_bin = drv_bin
        else:
            lane_results.append({
                "mutant": vid,
                "kind": kind,
                "description": desc,
                "file": "src/crypto/shrincs.cpp",
                "tvs_killed": matched < checked,
                "tvs_checked": checked,
                "tvs_matched": matched,
                "first_killing_vector": first_kill,
                "detail": detail,
            })

    require(baseline_drv_bin is not None, "cpp: missing baseline binary")
    return baseline_summary, lane_results, baseline_drv_bin


def _load_py_module(source_text: str, name: str) -> types.ModuleType:
    mod = types.ModuleType(name)
    sys.modules[name] = mod
    exec(compile(source_text, name, "exec"), mod.__dict__)
    return mod


def _eval_python_module(
    mod: types.ModuleType,
    rows: list[dict],
    run_bridge: bool,
    collect_triples: bool = False,
) -> tuple[int, int, str | None, str | None, dict[str, dict]]:
    checked = 0
    matched = 0
    first_kill: str | None = None
    first_detail: str | None = None
    triples: dict[str, dict] = {}

    def _record(vid: str, ok: bool, detail: str) -> None:
        nonlocal checked, matched, first_kill, first_detail
        checked += 1
        if ok:
            matched += 1
        elif first_kill is None:
            first_kill = vid
            first_detail = detail

    for r in rows:
        vid = r["id"]
        op = r["op"]
        inp = r["input"]
        exp = r["expected"]
        if op in TRIPLE_OPS:
            sk = bytes.fromhex(inp["sk_seed"])
            pks = bytes.fromhex(inp["pk_seed"])
            dig = bytes.fromhex(inp["message_digest"])
            h, idx, bal, dep = inp["node_height"], inp["node_index"], inp["tree_balanced"], inp["tree_depth"]
            pk = mod.wots_c_pubkey_gen(sk, pks, h, idx, bal, dep)
            sig = mod.wots_c_sign(dig, sk, pks, h, idx, bal, dep)
            rec = mod.wots_c_pubkey_from_sig(sig, dig, pks, h, idx)
            if collect_triples:
                triples[vid] = {"pk": pk.hex(), "sig": sig.hex(), "rec": rec.hex() if rec is not None else None}
            ok = (pk.hex() == exp["pk"] and sig.hex() == exp["sig_8b"] and rec == pk)
            _record(vid, ok, f"py_triple_mismatch pk={pk.hex()[:16]} exp={exp['pk'][:16]}")
        elif op == "adrs_primitive":
            pks = bytes.fromhex(inp["pk_seed"])
            h, idx, at = inp["node_height"], inp["node_index"], inp["addr_type"]
            if at == 22:
                dig = bytes.fromhex(inp["digest"])
                out = mod.H_grind(pks, mod.WotsCGrind(h, idx), dig, inp["counter"])
                _record(vid, out.hex() == exp["out_8b"], "py_hgrind_mismatch")
            else:
                msg = bytes.fromhex(inp["msg"])
                if at == 16:
                    a = mod.WotsCHash(h, idx, inp["word2"], inp["word3"])
                elif at == 17:
                    a = mod.WotsCPk(h, idx)
                elif at == 21:
                    bal = (inp["word1"] >> 24) & 0xFF
                    dep = (inp["word1"] >> 16) & 0xFF
                    a = mod.WotsCPrf(h, idx, bal, dep, inp["word2"])
                else:
                    raise ValueError(at)
                ser = a.serialize()
                out = mod.sha256(pks + bytes(48) + ser + msg)[:16]
                _record(vid, ser.hex() == exp["adrs"] and out.hex() == exp["out"], "py_adrs_primitive_mismatch")
        elif op == "wots_c_prf":
            pks = bytes.fromhex(inp["pk_seed"])
            sk = bytes.fromhex(inp["sk_seed"])
            out = mod.PRF(pks, sk, mod.WotsCPrf(inp["node_height"], inp["node_index"], inp["tree_balanced"], inp["tree_depth"], inp["chain_index"]))
            _record(vid, out.hex() == exp["out"], "py_prf_mismatch")
        elif op == "wots_c_f":
            pks = bytes.fromhex(inp["pk_seed"])
            msg = bytes.fromhex(inp["msg"])
            out = mod.F(pks, mod.WotsCHash(inp["node_height"], inp["node_index"], inp["chain_index"], inp["hash_index"]), msg)
            _record(vid, out.hex() == exp["out"], "py_f_mismatch")
        elif op == "wots_c_t_sf":
            pks = bytes.fromhex(inp["pk_seed"])
            tips = bytes.fromhex(inp["tips"])
            out = mod.T_sf(pks, mod.WotsCPk(inp["node_height"], inp["node_index"]), tips)
            _record(vid, out.hex() == exp["out"], "py_tsf_mismatch")
        elif op == "adrs_type_collision_check":
            pks = bytes.fromhex(inp["pk_seed"])
            msg = bytes.fromhex(inp["msg"])
            a_prf = mod.WotsCPrf(inp["node_height"], inp["node_index"], 0, 0, inp["word2"])
            a_hash = mod.WotsCHash(inp["node_height"], inp["node_index"], inp["word2"], inp["word3"])
            o_prf = mod.sha256(pks + bytes(48) + a_prf.serialize() + msg)[:16]
            o_hash = mod.sha256(pks + bytes(48) + a_hash.serialize() + msg)[:16]
            _record(vid, o_prf.hex() == exp["out_prf"] and o_hash.hex() == exp["out_hash"], "py_type_byte9_mismatch")
        elif op in ("wots_c_tamper", "wots_c_hgrind_cross_pad"):
            if op == "wots_c_hgrind_cross_pad" and inp["verifier_pad_bytes"] != 8:
                continue
            sig = bytes.fromhex(inp["signature"])
            dig = bytes.fromhex(inp["message_digest"])
            pks = bytes.fromhex(inp["pk_seed"])
            ctr = int.from_bytes(sig[:2], "big")
            hashed = mod.H_grind(pks, mod.WotsCGrind(inp["node_height"], inp["node_index"]), dig, ctr)
            got_sum = sum(mod.base_2b(hashed, 4, 32))
            rec = mod.wots_c_pubkey_from_sig(sig, dig, pks, inp["node_height"], inp["node_index"])
            got_ok = rec is not None and rec.hex() == inp["expected_pk"]
            ok = (
                got_ok == exp["valid"]
                and got_sum == exp["digest_sum"]
                and (rec.hex() if rec is not None else None) == exp["recovered_pk"]
            )
            _record(vid, ok, f"py_tamper_mismatch got_ok={got_ok} sum={got_sum} exp_ok={exp['valid']} exp_sum={exp['digest_sum']}")
        elif op == "shrincs_stateful_verify" and run_bridge:
            pk = bytes.fromhex(inp["pubkey"])
            msg = bytes.fromhex(inp["message"])
            ctx = bytes.fromhex(inp["ctx"])
            sig = bytes.fromhex(inp["signature"])
            got_ok = mod.shrincs_verify(msg, sig, ctx, pk)
            _record(vid, got_ok == exp["valid"], f"py_bridge_verify_mismatch got={got_ok} exp={exp['valid']}")
    return checked, matched, first_kill, first_detail, triples


def _run_py_lane(repo: Path, rows: list[dict], sig4_by_id: dict[str, str]) -> tuple[dict, list[dict], dict[str, dict], dict]:
    orig_src = (repo / "impl/shrincs.py").read_text(encoding="utf-8")
    base_mod = _load_py_module(orig_src, "shrincs_bip_base")
    b_checked, b_matched, b_kill, b_detail, py_triples = _eval_python_module(
        base_mod, rows, run_bridge=True, collect_triples=True
    )
    require(b_checked == b_matched, f"py baseline mismatch: {b_matched}/{b_checked} ({b_kill}: {b_detail})")

    # Cross-check ALL 36 valid bridge signatures against pinned impl/shrincs.py shrincs_sign (including balanced d=12).
    sign_checked = 0
    for r in rows:
        if r["op"] == "shrincs_stateful_verify" and r["expected"]["valid"]:
            inp = r["input"]
            sig_got = base_mod.shrincs_sign(
                bytes.fromhex(inp["message"]),
                bytes.fromhex(inp["ctx"]),
                bytes.fromhex(inp["seckey"]),
                inp["state_ctr"],
                None,
            )
            require(sig_got.hex() == inp["signature"], f"py shrincs_sign mismatch on {r['id']}")
            sign_checked += 1
    require(sign_checked == 36, f"expected 36 shrincs_sign cross-checks, got {sign_checked}")

    # Full 103-triple cross-padding check: 4B sigs from compiled libshrincs_main verified by pinned impl/shrincs.py (8B)
    xpad_total = 0
    xpad_accepted = 0
    grid_total = 0
    grid_accepted = 0
    for r in rows:
        if r["op"] not in TRIPLE_OPS:
            continue
        vid = r["id"]
        inp = r["input"]
        rec = base_mod.wots_c_pubkey_from_sig(
            bytes.fromhex(sig4_by_id[vid]),
            bytes.fromhex(inp["message_digest"]),
            bytes.fromhex(inp["pk_seed"]),
            inp["node_height"],
            inp["node_index"],
        )
        xpad_total += 1
        is_grid = r["category"] == "cross_shape_grid"
        if is_grid:
            grid_total += 1
        if rec is not None and rec.hex() == r["expected"]["pk"]:
            xpad_accepted += 1
            if is_grid:
                grid_accepted += 1
    py_xpad = {
        "total": xpad_total,
        "accepted": xpad_accepted,
        "rejected": xpad_total - xpad_accepted,
        "grid_total": grid_total,
        "grid_accepted": grid_accepted,
        "grid_rejected": grid_total - grid_accepted,
    }

    base_summary = {
        "checked": b_checked,
        "matched": b_matched,
        "shrincs_sign_cross_checked": sign_checked,
        "shrincs_sign_total_valid_bridge": 36,
    }

    # Mutants M1..M9 executed against the 169-row WOTS+C/ADRS subset (stateful bridge excluded for speed;
    # all 9 mutants are killed cleanly within the 169-row subset).
    results: list[dict] = []
    for mid, desc, old, new in PY_MUTANTS:
        require(orig_src.count(old) == 1, f"py {mid}: expected 1 match, got {orig_src.count(old)}")
        mut_mod = _load_py_module(orig_src.replace(old, new, 1), f"shrincs_bip_{mid}")
        c, m, fk, fd, _ = _eval_python_module(mut_mod, rows, run_bridge=False)
        results.append({
            "mutant": mid,
            "kind": "exact",
            "description": desc,
            "file": "impl/shrincs.py",
            "mutation_subset": "wots_c_and_adrs_only_excludes_64_bridge_rows",
            "tvs_killed": m < c,
            "tvs_checked": c,
            "tvs_matched": m,
            "first_killing_vector": fk,
            "detail": fd,
        })
    return base_summary, results, py_triples, py_xpad


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--vectors", required=True)
    ap.add_argument("--libshrincs-main", required=True)
    ap.add_argument("--libshrincs-hgrind", required=True)
    ap.add_argument("--bip-impl", required=True)
    ap.add_argument("--net-node", required=True)
    ap.add_argument("--out", help="Output path for generated kill_matrix.json")
    ap.add_argument("--compare", help="Compare generated report non-destructively against existing JSON path")
    args = ap.parse_args()
    require(bool(args.out or args.compare), "specify --out and/or --compare")
    if args.out and args.compare:
        require(
            Path(args.out).resolve() != Path(args.compare).resolve(),
            "--out and --compare must not point to the same path",
        )

    repos = {
        "libshrincs_main": Path(args.libshrincs_main),
        "libshrincs_hgrind": Path(args.libshrincs_hgrind),
        "bip_impl": Path(args.bip_impl),
        "net_node": Path(args.net_node),
    }
    observed_pins = {}
    for k, rp in repos.items():
        head = _git_head(rp)
        require(head == EXPECTED_PINS[k], f"{k} HEAD {head} != expected {EXPECTED_PINS[k]}")
        observed_pins[k] = head

    observed_blobs = {}
    for repo_key, rel_path, exp_blob in EXPECTED_BLOBS:
        got_blob = _git_blob_sha1(repos[repo_key] / rel_path)
        require(got_blob == exp_blob, f"{repo_key}:{rel_path} blob {got_blob} != expected {exp_blob}")
        observed_blobs[f"{repo_key}:{rel_path}"] = got_blob

    vec_path = Path(args.vectors)
    if vec_path.is_dir():
        shard_files: list[Path] = []
        primary = vec_path / "vectors.jsonl"
        if primary.is_file():
            shard_files.append(primary)
        shard_files.extend(
            sorted(
                p for p in vec_path.iterdir()
                if p.is_file() and p.name.startswith("vectors-") and p.name.endswith(".jsonl")
            )
        )
        require(len(shard_files) > 0, f"no vectors.jsonl or vectors-*.jsonl files in {vec_path}")
    else:
        require(vec_path.is_file(), f"vectors path not found: {vec_path}")
        shard_files = [vec_path]

    rows: list[dict] = []
    shard_meta: list[dict] = []
    combined_hasher = hashlib.sha256()
    for sf in shard_files:
        raw = sf.read_bytes()
        combined_hasher.update(raw)
        sf_rows = [json.loads(ln) for ln in raw.decode("utf-8").splitlines() if ln.strip()]
        rows.extend(sf_rows)
        shard_meta.append({
            "file": sf.name,
            "rows": len(sf_rows),
            "bytes": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(),
        })
    rows_by_id, cat_counts = _validate_vectors(rows)
    vec_sha = combined_hasher.hexdigest()

    c_reqs, c_keys = _build_c_requests(rows)
    cpp_reqs, cpp_keys = _build_cpp_requests(rows)

    gcc_ver = subprocess.check_output(["gcc", "--version"], text=True).splitlines()[0]
    gpp_ver = subprocess.check_output(["g++", "--version"], text=True).splitlines()[0]
    py_ver = f"Python {sys.version.split()[0]}"

    with tempfile.TemporaryDirectory(prefix="tvs74_") as td:
        tmp_root = Path(td)
        c_main_base, c_main_muts, c_main_triples, c_main_bin = _run_c_lane(
            "c_main", repos["libshrincs_main"], 4, rows_by_id, c_reqs, c_keys, tmp_root
        )
        c_hg_base, c_hg_muts, c_hg_triples, c_hg_bin = _run_c_lane(
            "c_hgrind", repos["libshrincs_hgrind"], 8, rows_by_id, c_reqs, c_keys, tmp_root
        )
        cpp_base, cpp_muts, cpp_bin = _run_cpp_lane(
            repos["net_node"], rows_by_id, cpp_reqs, cpp_keys, tmp_root
        )

        # Bidirectional 103/103 cross-padding checks using REAL outputs from compiled C lanes
        triple_ids = [r["id"] for r in rows if r["op"] in TRIPLE_OPS]
        require(len(triple_ids) == 103, f"expected 103 triple rows, got {len(triple_ids)}")
        sig4_by_id = {vid: c_main_triples[vid]["sig"] for vid in triple_ids}
        sig8_by_id = {vid: c_hg_triples[vid]["sig"] for vid in triple_ids}

        xpad_4_reqs, xpad_4_keys = _build_xpad_requests(rows, sig4_by_id)
        xpad_8_reqs, xpad_8_keys = _build_xpad_requests(rows, sig8_by_id)

        hg_xpad_proc = subprocess.run([str(c_hg_bin)], input=xpad_4_reqs, capture_output=True, text=True, check=True)
        hg_xpad = _eval_xpad_output(hg_xpad_proc.stdout, xpad_4_keys, rows_by_id)

        cpp_xpad_proc = subprocess.run([str(cpp_bin)], input=xpad_4_reqs, capture_output=True, text=True, check=True)
        cpp_xpad = _eval_xpad_output(cpp_xpad_proc.stdout, xpad_4_keys, rows_by_id)

        main_xpad_proc = subprocess.run([str(c_main_bin)], input=xpad_8_reqs, capture_output=True, text=True, check=True)
        main_xpad = _eval_xpad_output(main_xpad_proc.stdout, xpad_8_keys, rows_by_id)

    py_base, py_muts, py_triples, py_xpad = _run_py_lane(repos["bip_impl"], rows, sig4_by_id)

    # Cross-lane triple comparisons directly on collected outputs
    sig4_eq_sig8 = sum(1 for vid in triple_ids if sig4_by_id[vid] == sig8_by_id[vid])
    grid_ids = [r["id"] for r in rows if r["category"] == "cross_shape_grid"]
    grid_sig4_eq_sig8 = sum(1 for vid in grid_ids if sig4_by_id[vid] == sig8_by_id[vid])
    hg_eq_py_sig8 = sum(1 for vid in triple_ids if sig8_by_id[vid] == py_triples[vid]["sig"])
    pk_4lane_agree = sum(
        1 for vid in triple_ids
        if c_main_triples[vid]["pk"] == c_hg_triples[vid]["pk"] == py_triples[vid]["pk"] == rows_by_id[vid]["expected"]["pk"]
    )
    require(pk_4lane_agree == 103, f"expected 103/103 PK agreement, got {pk_4lane_agree}")
    require(hg_eq_py_sig8 == 103, f"expected 103/103 8B sig agreement, got {hg_eq_py_sig8}")

    cross_padding = {
        "triples_total": len(triple_ids),
        "grid_total": len(grid_ids),
        "sig_4b_equals_sig_8b": sig4_eq_sig8,
        "grid_sig_4b_equals_sig_8b": grid_sig4_eq_sig8,
        "c_hgrind_equals_bip_impl_sig_8b": hg_eq_py_sig8,
        "pk_all_3_generators_plus_cpp_recovery": pk_4lane_agree,
        "sig_4b_under_libshrincs_hgrind_8b": hg_xpad,
        "sig_4b_under_bip_impl_8b": py_xpad,
        "sig_4b_under_net_node_8b": cpp_xpad,
        "sig_8b_under_libshrincs_main_4b": main_xpad,
    }

    c_main_killed = sum(1 for m in c_main_muts if m["tvs_killed"])
    c_hg_killed = sum(1 for m in c_hg_muts if m["tvs_killed"])
    py_killed = sum(1 for m in py_muts if m["tvs_killed"])
    cpp_exact = [m for m in cpp_muts if m["kind"] == "exact"]
    cpp_equiv = [m for m in cpp_muts if m["kind"] == "verify_only_substitute"]
    cpp_exact_killed = sum(1 for m in cpp_exact if m["tvs_killed"])
    cpp_equiv_killed = sum(1 for m in cpp_equiv if m["tvs_killed"])
    c_main_surv = [m["mutant"] for m in c_main_muts if m["upstream_survived"]]
    c_hg_surv = [m["mutant"] for m in c_hg_muts if m["upstream_survived"]]

    # Fail-closed acceptance gates
    require(c_main_killed == 9 and len(c_main_muts) == 9, f"c_main killed {c_main_killed}/9")
    require(c_hg_killed == 9 and len(c_hg_muts) == 9, f"c_hgrind killed {c_hg_killed}/9")
    require(py_killed == 9 and len(py_muts) == 9, f"bip_impl killed {py_killed}/9")
    require(cpp_exact_killed == 4 and len(cpp_exact) == 4, f"net_node exact killed {cpp_exact_killed}/4")
    require(cpp_equiv_killed == 1 and len(cpp_equiv) == 1, f"net_node verify-only equiv killed {cpp_equiv_killed}/1")
    require(c_main_surv == ["M2", "M4"], f"unexpected c_main upstream survivors: {c_main_surv}")
    require(c_hg_surv == ["M2", "M4"], f"unexpected c_hgrind upstream survivors: {c_hg_surv}")
    require(sig4_eq_sig8 == 0, f"unexpected 4B==8B signature match: {sig4_eq_sig8}")
    require(hg_xpad["accepted"] == 0 and py_xpad["accepted"] == 0 and cpp_xpad["accepted"] == 0 and main_xpad["accepted"] == 0,
            f"unexpected cross-pad acceptance: {cross_padding}")

    report = {
        "schema": "shrincs-tvs-kill-matrix/2",
        "tvs_id": "TVS-000074",
        "task_id": "TASK-116134",
        "vectors_count": len(rows),
        "category_counts": cat_counts,
        "vector_shards": shard_meta,
        "vectors_sha256": vec_sha,
        "pins": observed_pins,
        "verified_blobs_sha1": observed_blobs,
        "toolchain": {
            "gcc": gcc_ver,
            "g++": gpp_ver,
            "python": py_ver,
            "c_flags": "-std=c99 -Wall -Wextra -Wpedantic -Werror -O2",
            "c_upstream_test_extra_flag": "-D_POSIX_C_SOURCE=200809L",
            "cpp_flags": "-std=c++20 -O2 -DDISABLE_OPTIMIZED_SHA256",
        },
        "baseline_agreement": {
            "libshrincs_main": c_main_base,
            "libshrincs_hgrind": c_hg_base,
            "bip_impl": py_base,
            "net_node": cpp_base,
        },
        "cross_padding_103": cross_padding,
        "summary": {
            "c_main_killed": c_main_killed,
            "c_main_total": len(c_main_muts),
            "c_main_upstream_survivors": c_main_surv,
            "c_hgrind_killed": c_hg_killed,
            "c_hgrind_total": len(c_hg_muts),
            "c_hgrind_upstream_survivors": c_hg_surv,
            "bip_impl_killed": py_killed,
            "bip_impl_total": len(py_muts),
            "net_node_exact_killed": cpp_exact_killed,
            "net_node_exact_total": len(cpp_exact),
            "net_node_supplemental_verify_only_killed": cpp_equiv_killed,
            "net_node_supplemental_verify_only_total": len(cpp_equiv),
            "upstream_kat_file_blocks": 37,
            "upstream_kat_c_executed": 33,
            "upstream_kat_c_absent_non_wots_c": 4,
        },
        "mutants": {
            "libshrincs_main": c_main_muts,
            "libshrincs_hgrind": c_hg_muts,
            "bip_impl": py_muts,
            "net_node": cpp_muts,
        },
    }

    rendered = json.dumps(report, indent=2) + "\n"
    if args.out:
        Path(args.out).write_text(rendered, encoding="utf-8")
    if args.compare:
        existing = Path(args.compare).read_text(encoding="utf-8")
        if existing != rendered:
            print("COMPARE MISMATCH against", args.compare, file=sys.stderr)
            return 2
        print("COMPARE MATCH:", args.compare)
    print(json.dumps(report["summary"], indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
