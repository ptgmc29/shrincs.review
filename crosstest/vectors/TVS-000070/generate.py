# SPDX-License-Identifier: MIT
"""Independent generator for TVS-000070 (TASK-116143 / LSE-170254).

Cross-checks all 78 R4 BIP `CONST START` / `CONST END` markers (66 distinct names)
against:
  1. Independent recomputation from stated parameter formulas, exact dynamic
     programming (WOTS+C constant-sum combinatorics and WOTS-TW checksum digit
     expectation), and SHA-256 compression accounting.
  2. Direct static source parsing of pinned R4 implementations (never executed):
     - PIN-R4-bip (`bip-XXXX.md`, `bip-XXXX/impl/shrincs.py`) & PIN-R4-bip-src (`SHRINCS.md`)
     - PIN-R4-bip-impl (`impl/shrincs.py`, `impl/meta/{common,stateful_params,stateless_params}.py`)
     - PIN-R4-net-node (`src/crypto/shrincs.{h,cpp}`, `test/functional/test_framework/crypto/shrincs.py`)
     - PIN-R4-net-wallet (`crates/shrincs/src/{lib,hash,wots,fxmss,stateless}.rs`)
     - PIN-R4-libshrincs & PIN-R4-libshrincs-hgrind (`include/shrincs.h`, `src/{params,thash}.h`, `src/wots.c`)
  3. Bounded clean-room instrumented SHRINCS SHA-256 runs (Python stdlib `hashlib.sha256`
     only; BXMSS keygen/sign capped at depth <= 12; BXMSS-16/20 explicitly labeled as
     closed-form recurrence estimates with verify-only structural checks).

Printed values, independently calculated values, and pinned-source observations are
strictly separated in every vector row. Absent implementation symbols are recorded
explicitly. Raw reference-code SHA-256 calls and source-version drift are tracked
separately from formula mismatches.
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import math
import pathlib
import re
from fractions import Fraction

VECTOR_FORMAT = "shrincs-vector/1"
TVS_ID = "TVS-000070"

# ---------------------------------------------------------------------------
# Pinned R4 file git blob SHA-1s (verified by --src-dir live parse mode)
# ---------------------------------------------------------------------------
PINNED_BLOBS: dict[str, str] = {
    "bip/bip-XXXX.md": "1269d9fabe800d835f1cec0a09066c6c3a4cb763",
    "bip/bip-XXXX/impl/shrincs.py": "414ed01cf03ab909cc4c3e1e248b890a33d9b04b",
    "bip-src/SHRINCS.md": "63d6e69c432cb5bc8dff6589069e332be7ff48c8",
    "bip-src/impl/shrincs.py": "414ed01cf03ab909cc4c3e1e248b890a33d9b04b",
    "bip-impl/impl/meta/common.py": "3f459567217102c53b6778f91086ca083ec665f6",
    "bip-impl/impl/meta/stateful_params.py": "e068dca0460b7ecc8f4a23d71c2a31e3a3c92747",
    "bip-impl/impl/meta/stateless_params.py": "6e3d4d0cd8d97ebdbac76b4baa942e643c795673",
    "net-node/src/crypto/shrincs.h": "16941605aee7d1070b8108bc58901f2144aadc83",
    "net-node/src/crypto/shrincs.cpp": "74d6838f409dd5d9856c448f94de7663683cc78b",
    "net-node/test/functional/test_framework/crypto/shrincs.py": "7077d4e78af987a3c97d4c58acf4e73be20c3ff8",
    "net-wallet/crates/shrincs/src/lib.rs": "c5267090cc03f4cbd3c64c1db4fcd3c5fb138258",
    "net-wallet/crates/shrincs/src/hash.rs": "12023b83558dad81d2de04f46b3ab829cfb35bd2",
    "net-wallet/crates/shrincs/src/wots.rs": "3b0d213eefd015cb38d0e433f6d4969aacf0a25b",
    "net-wallet/crates/shrincs/src/fxmss.rs": "70de6a3649260fe929f92c6db19471be0de6dc6c",
    "net-wallet/crates/shrincs/src/stateless.rs": "54200a8982b0dfc4144072e2091a06c1ded0d79d",
    "libshrincs/include/shrincs.h": "4bc913ecbd1736eea08ae8ceeab3914a96859f0d",
    "libshrincs/src/params.h": "f2aadb630116bc79405bd92a6d8a9b3f71fb57ce",
    "libshrincs/src/thash.h": "b283437f2e19e6bf00022a2787937e9209a2f132",
    "libshrincs/src/thash.c": "6a8ec13a6345620d144a56056629e4587ce85068",
    "libshrincs/src/wots.c": "d0db3c28eadc26b2223f9b7ed020b97979503176",
    "libshrincs-hgrind/src/wots.c": "8d81ad3ea14c124067a5d65f4013bf82bd4da92f",
}

# All 78 CONST START / CONST END occurrences parsed verbatim from PIN-R4-bip bip-XXXX.md
# (blob 1269d9fabe800d835f1cec0a09066c6c3a4cb763) and cross-verified 1:1 against
# PIN-R4-bip-src SHRINCS.md (blob 63d6e69c432cb5bc8dff6589069e332be7ff48c8).
# Format: (bip_line, bip_src_line, marker_name, printed_text)
PINNED_BIP_MARKERS: list[tuple[int, int, str, str]] = [
    (41, 41, "SLH_DSA_128S_SIZE_RATIO", "13.23"),
    (41, 41, "ML_DSA_SIZE_RATIO", "6.26"),
    (87, 87, "SHRINCS_SF_SIGNATURE_SIZE_MIN", "548"),
    (87, 87, "SHRINCS_SF_SIGNATURE_SIZE_MAX", "4619"),
    (88, 88, "SHRINCS_SL_SIGNATURE_SIZE", "5777"),
    (114, 114, "STATEFUL_VERIFY_COMPRESSIONS_MIN", "255"),
    (114, 114, "STATEFUL_VERIFY_COMPRESSIONS_MAX", "509"),
    (114, 114, "STATEFUL_VERIFY_COMPRESSIONS_PER_BYTE_MAX", "0.465"),
    (115, 115, "STATELESS_VERIFY_COMPRESSIONS_MIN", "467"),
    (115, 115, "STATELESS_VERIFY_COMPRESSIONS_MAX", "2792"),
    (115, 115, "STATELESS_VERIFY_COMPRESSIONS_PER_BYTE_MAX", "0.483"),
    (138, 138, "UXMSS_31_KEYGEN_COMPRESSIONS", "309054"),
    (139, 139, "UXMSS_255_KEYGEN_COMPRESSIONS", "425982"),
    (140, 140, "BXMSS_5_KEYGEN_COMPRESSIONS", "309054"),
    (141, 141, "BXMSS_8_KEYGEN_COMPRESSIONS", "425982"),
    (142, 142, "BXMSS_10_KEYGEN_COMPRESSIONS", "826878"),
    (143, 143, "BXMSS_12_KEYGEN_COMPRESSIONS", "2430462"),
    (144, 144, "BXMSS_16_KEYGEN_COMPRESSIONS", "34502142"),
    (145, 145, "BXMSS_20_KEYGEN_COMPRESSIONS", "547649022"),
    (160, 160, "STATELESS_SIGN_COMPRESSIONS_AVG", "1707229"),
    (161, 161, "UXMSS_31_SIGN_COMPRESSIONS_AVG", "16510"),
    (162, 162, "UXMSS_255_SIGN_COMPRESSIONS_AVG", "133326"),
    (163, 163, "BXMSS_5_SIGN_COMPRESSIONS_AVG", "16522"),
    (164, 164, "BXMSS_8_SIGN_COMPRESSIONS_AVG", "133447"),
    (165, 165, "BXMSS_10_SIGN_COMPRESSIONS_AVG", "534341"),
    (166, 166, "BXMSS_12_SIGN_COMPRESSIONS_AVG", "2137923"),
    (167, 167, "BXMSS_16_SIGN_COMPRESSIONS_AVG", "34209599"),
    (168, 168, "BXMSS_20_SIGN_COMPRESSIONS_AVG", "547356475"),
    (185, 185, "SHRINCS_SL_SIGNATURE_SIZE", "5777"),
    (185, 185, "SHRINCS_SL_SIGNATURE_SIZE_REDUCTION_PERCENT", "26"),
    (186, 186, "SHRINCS_SL_SIGN_COMPRESSIONS_REDUCTION_PERCENT", "23"),
    (186, 186, "SHRINCS_SL_VERIFY_COMPRESSIONS_REDUCTION_PERCENT", "28"),
    (189, 189, "SHRINCS_SL_SIGNATURE_BUDGET_USED_200_YEARS_PERCENT", "0.66"),
    (283, 283, "STATEFUL_WOTS_TW_SIZE_INCREASE_PERCENT", "8"),
    (294, 294, "STATEFUL_SIG_SIZE_RATIO", "10.54"),
    (295, 295, "STATEFUL_VERIFY_COMPRESSIONS_MAX", "509"),
    (296, 296, "STATELESS_VERIFY_COMPRESSIONS_MAX", "2792"),
    (296, 296, "STATEFUL_VERIFY_SPEED_RATIO", "5.49"),
    (351, 351, "FXMSS_HEIGHT", "255"),
    (352, 352, "FXMSS_INDEX_BITS", "64"),
    (352, 352, "BXMSS_MAX_DEPTH", "64"),
    (353, 353, "BXMSS_MAX_DEPTH", "64"),
    (382, 382, "UXMSS_255_SIGN_COMPRESSIONS_AVG", "133326"),
    (383, 383, "UXMSS_255_KEYGEN_COMPRESSIONS_STATEFUL_ONLY", "133631"),
    (385, 385, "STATELESS_SIGN_COMPRESSIONS_AVG", "1707229"),
    (403, 403, "WOTS_C_CHAIN_BITS", "4"),
    (404, 404, "WOTS_C_CHAIN_COUNT", "32"),
    (405, 405, "FXMSS_HEIGHT", "255"),
    (406, 406, "BXMSS_MAX_DEPTH", "64"),
    (407, 407, "FXMSS_INDEX_BITS", "64"),
    (416, 416, "WOTS_TW_CHAIN_BITS", "4"),
    (417, 417, "SPHX_LAYER_COUNT", "5"),
    (418, 418, "SPHX_XMSS_HEIGHT", "9"),
    (419, 419, "SPHX_FORS_HEIGHT", "13"),
    (420, 420, "SPHX_FORS_COUNT", "10"),
    (432, 432, "WOTS_C_CHAINS_SIZE", "512"),
    (433, 433, "WOTS_C_CONSTANT_SUM", "240"),
    (434, 434, "FXMSS_SIGNATURE_SIZE_MIN", "530"),
    (435, 435, "FXMSS_SIGNATURE_SIZE_MAX", "4594"),
    (436, 436, "SHRINCS_SF_SIGNATURE_SIZE_MIN", "548"),
    (437, 437, "SHRINCS_SF_SIGNATURE_SIZE_MAX", "4619"),
    (445, 445, "WOTS_TW_CHAIN_COUNT1", "32"),
    (446, 446, "WOTS_TW_CHECKSUM_MAX", "480"),
    (447, 447, "WOTS_TW_CHAIN_COUNT2", "3"),
    (448, 448, "WOTS_TW_CHAIN_COUNT", "35"),
    (449, 449, "WOTS_TW_CHAINS_SIZE", "560"),
    (450, 450, "SPHX_XMSS_SIGNATURE_SIZE", "704"),
    (451, 451, "HYPERTREE_SIGNATURE_SIZE", "3520"),
    (452, 452, "FORS_DIGEST_SIZE", "17"),
    (453, 453, "FORS_SIGNATURE_SIZE", "2240"),
    (454, 454, "SPHX_SIGNATURE_SIZE", "5776"),
    (455, 455, "SHRINCS_SL_SIGNATURE_SIZE", "5777"),
    (456, 456, "SPHX_TREE_INDEX_BITS", "36"),
    (457, 457, "SPHX_DIGEST_TREE_INDEX_SIZE", "5"),
    (458, 458, "SPHX_DIGEST_LEAF_INDEX_SIZE", "2"),
    (460, 460, "SPHX_DIGEST_PREFIX_SIZE", "24"),
    (1620, 1620, "WOTS_C_CONST_SUM_MESSAGES_LOG", "122"),
    (1702, 1702, "WOTS_C_GRIND_FAIL_PROBABILITY_LOG", "1450"),
]

# Directly parsed pinned implementation constant tables (captured from verified R4 blobs;
# re-verified live whenever --src-dir is supplied). Never copied from formula results.
# Format per entry: (path, line, symbol, raw_expr, parsed_int_value)
PARSED_REF_PY: dict[str, tuple[str, int, str, str, int]] = {
    "WOTS_C_CHAIN_BITS": ("bip-XXXX/impl/shrincs.py", 100, "WOTS_C_CHAIN_BITS", "4", 4),
    "WOTS_TW_CHAIN_BITS": ("bip-XXXX/impl/shrincs.py", 101, "WOTS_TW_CHAIN_BITS", "4", 4),
    "SPHX_LAYER_COUNT": ("bip-XXXX/impl/shrincs.py", 102, "SPHX_LAYER_COUNT", "5", 5),
    "SPHX_XMSS_HEIGHT": ("bip-XXXX/impl/shrincs.py", 103, "SPHX_XMSS_HEIGHT", "9", 9),
    "SPHX_FORS_HEIGHT": ("bip-XXXX/impl/shrincs.py", 104, "SPHX_FORS_HEIGHT", "13", 13),
    "SPHX_FORS_COUNT": ("bip-XXXX/impl/shrincs.py", 105, "SPHX_FORS_COUNT", "10", 10),
    "FXMSS_HEIGHT": ("bip-XXXX/impl/shrincs.py", 106, "FXMSS_HEIGHT", "255", 255),
    "BXMSS_MAX_DEPTH": ("bip-XXXX/impl/shrincs.py", 107, "BXMSS_MAX_DEPTH", "64", 64),
    "FXMSS_INDEX_BITS": ("bip-XXXX/impl/shrincs.py", 108, "FXMSS_INDEX_BITS", "64", 64),
    "WOTS_TW_CHAIN_COUNT1": ("bip-XXXX/impl/shrincs.py", 117, "WOTS_TW_CHAIN_COUNT1", "ceildiv(128, WOTS_TW_CHAIN_BITS)", 32),
    "WOTS_TW_CHECKSUM_MAX": ("bip-XXXX/impl/shrincs.py", 118, "WOTS_TW_CHECKSUM_MAX", "WOTS_TW_CHAIN_COUNT1 * (2**WOTS_TW_CHAIN_BITS - 1)", 480),
    "WOTS_TW_CHAIN_COUNT2": ("bip-XXXX/impl/shrincs.py", 119, "WOTS_TW_CHAIN_COUNT2", "1 + sum(1 for n in range(1, WOTS_TW_CHAIN_COUNT1) if 2**(WOTS_TW_CHAIN_BITS * n) <= WOTS_TW_CHECKSUM_MAX)", 3),
    "WOTS_TW_CHAIN_COUNT": ("bip-XXXX/impl/shrincs.py", 123, "WOTS_TW_CHAIN_COUNT", "WOTS_TW_CHAIN_COUNT1 + WOTS_TW_CHAIN_COUNT2", 35),
    "WOTS_TW_CHAINS_SIZE": ("bip-XXXX/impl/shrincs.py", 124, "WOTS_TW_CHAINS_SIZE", "WOTS_TW_CHAIN_COUNT * 16", 560),
    "WOTS_C_CHAIN_COUNT": ("bip-XXXX/impl/shrincs.py", 125, "WOTS_C_CHAIN_COUNT", "ceildiv(128, WOTS_C_CHAIN_BITS)", 32),
    "WOTS_C_CHAINS_SIZE": ("bip-XXXX/impl/shrincs.py", 126, "WOTS_C_CHAINS_SIZE", "WOTS_C_CHAIN_COUNT * 16", 512),
    "WOTS_C_CONSTANT_SUM": ("bip-XXXX/impl/shrincs.py", 127, "WOTS_C_CONSTANT_SUM", "ceildiv((WOTS_C_CHAIN_COUNT - 1) * (2**WOTS_C_CHAIN_BITS - 1) + 2**WOTS_C_CHAIN_BITS - 2**(WOTS_C_CHAIN_BITS * WOTS_C_CHAIN_COUNT - 128), 2)", 240),
    "SPHX_XMSS_SIGNATURE_SIZE": ("bip-XXXX/impl/shrincs.py", 132, "SPHX_XMSS_SIGNATURE_SIZE", "WOTS_TW_CHAINS_SIZE + 16 * SPHX_XMSS_HEIGHT", 704),
    "HYPERTREE_SIGNATURE_SIZE": ("bip-XXXX/impl/shrincs.py", 133, "HYPERTREE_SIGNATURE_SIZE", "SPHX_LAYER_COUNT * SPHX_XMSS_SIGNATURE_SIZE", 3520),
    "FXMSS_SIGNATURE_SIZE_MIN": ("bip-XXXX/impl/shrincs.py", 134, "FXMSS_SIGNATURE_SIZE_MIN", "2 + WOTS_C_CHAINS_SIZE + 16", 530),
    "FXMSS_SIGNATURE_SIZE_MAX": ("bip-XXXX/impl/shrincs.py", 135, "FXMSS_SIGNATURE_SIZE_MAX", "2 + WOTS_C_CHAINS_SIZE + 16 * FXMSS_HEIGHT", 4594),
    "SHRINCS_SF_SIGNATURE_SIZE_MIN": ("bip-XXXX/impl/shrincs.py", 136, "SHRINCS_SF_SIGNATURE_SIZE_MIN", "1 + 16 + 1 + FXMSS_SIGNATURE_SIZE_MIN", 548),
    "SHRINCS_SF_SIGNATURE_SIZE_MAX": ("bip-XXXX/impl/shrincs.py", 137, "SHRINCS_SF_SIGNATURE_SIZE_MAX", "1 + 16 + 8 + FXMSS_SIGNATURE_SIZE_MAX", 4619),
    "FORS_DIGEST_SIZE": ("bip-XXXX/impl/shrincs.py", 138, "FORS_DIGEST_SIZE", "ceildiv(SPHX_FORS_COUNT * SPHX_FORS_HEIGHT, 8)", 17),
    "FORS_SIGNATURE_SIZE": ("bip-XXXX/impl/shrincs.py", 139, "FORS_SIGNATURE_SIZE", "16 * SPHX_FORS_COUNT * (SPHX_FORS_HEIGHT + 1)", 2240),
    "SPHX_TREE_INDEX_BITS": ("bip-XXXX/impl/shrincs.py", 140, "SPHX_TREE_INDEX_BITS", "SPHX_XMSS_HEIGHT * (SPHX_LAYER_COUNT - 1)", 36),
    "SPHX_DIGEST_TREE_INDEX_SIZE": ("bip-XXXX/impl/shrincs.py", 141, "SPHX_DIGEST_TREE_INDEX_SIZE", "ceildiv(SPHX_TREE_INDEX_BITS, 8)", 5),
    "SPHX_DIGEST_LEAF_INDEX_SIZE": ("bip-XXXX/impl/shrincs.py", 142, "SPHX_DIGEST_LEAF_INDEX_SIZE", "ceildiv(SPHX_XMSS_HEIGHT, 8)", 2),
    "SPHX_DIGEST_PREFIX_SIZE": ("bip-XXXX/impl/shrincs.py", 143, "SPHX_DIGEST_PREFIX_SIZE", "FORS_DIGEST_SIZE + SPHX_DIGEST_TREE_INDEX_SIZE + SPHX_DIGEST_LEAF_INDEX_SIZE", 24),
    "SPHX_SIGNATURE_SIZE": ("bip-XXXX/impl/shrincs.py", 146, "SPHX_SIGNATURE_SIZE", "16 + FORS_SIGNATURE_SIZE + HYPERTREE_SIGNATURE_SIZE", 5776),
    "SHRINCS_SL_SIGNATURE_SIZE": ("bip-XXXX/impl/shrincs.py", 147, "SHRINCS_SL_SIGNATURE_SIZE", "1 + SPHX_SIGNATURE_SIZE", 5777),
}

# Methods in PIN-R4-bip-impl impl/meta/{stateful,stateless}_params.py that model BIP cost constants
PARSED_REF_META: dict[str, tuple[str, int, str]] = {
    "STATEFUL_VERIFY_COMPRESSIONS_MIN": ("impl/meta/stateful_params.py", 110, "StatefulParameterSet.verify_compressions_min"),
    "STATEFUL_VERIFY_COMPRESSIONS_MAX": ("impl/meta/stateful_params.py", 114, "StatefulParameterSet.verify_compressions_max"),
    "STATEFUL_VERIFY_COMPRESSIONS_PER_BYTE_MAX": ("impl/meta/stateful_params.py", 118, "StatefulParameterSet.verify_compressions_per_byte(1)"),
    "STATELESS_VERIFY_COMPRESSIONS_MIN": ("impl/meta/stateless_params.py", 234, "StatelessParameterSet.verify_compressions_min"),
    "STATELESS_VERIFY_COMPRESSIONS_MAX": ("impl/meta/stateless_params.py", 238, "StatelessParameterSet.verify_compressions_max"),
    "STATELESS_VERIFY_COMPRESSIONS_PER_BYTE_MAX": ("impl/meta/stateless_params.py", 254, "StatelessParameterSet.verify_compressions_per_byte"),
    "UXMSS_31_KEYGEN_COMPRESSIONS": ("impl/meta/stateful_params.py", 162, "uxmss_keygen_compressions(31) + StatelessParameterSet.keygen_compressions()"),
    "UXMSS_255_KEYGEN_COMPRESSIONS": ("impl/meta/stateful_params.py", 162, "uxmss_keygen_compressions(255) + StatelessParameterSet.keygen_compressions()"),
    "UXMSS_255_KEYGEN_COMPRESSIONS_STATEFUL_ONLY": ("impl/meta/stateful_params.py", 162, "StatefulParameterSet.uxmss_keygen_compressions(255)"),
    "BXMSS_5_KEYGEN_COMPRESSIONS": ("impl/meta/stateful_params.py", 166, "bxmss_keygen_compressions(5) + StatelessParameterSet.keygen_compressions()"),
    "BXMSS_8_KEYGEN_COMPRESSIONS": ("impl/meta/stateful_params.py", 166, "bxmss_keygen_compressions(8) + StatelessParameterSet.keygen_compressions()"),
    "BXMSS_10_KEYGEN_COMPRESSIONS": ("impl/meta/stateful_params.py", 166, "bxmss_keygen_compressions(10) + StatelessParameterSet.keygen_compressions()"),
    "BXMSS_12_KEYGEN_COMPRESSIONS": ("impl/meta/stateful_params.py", 166, "bxmss_keygen_compressions(12) + StatelessParameterSet.keygen_compressions()"),
    "BXMSS_16_KEYGEN_COMPRESSIONS": ("impl/meta/stateful_params.py", 166, "bxmss_keygen_compressions(16) + StatelessParameterSet.keygen_compressions()"),
    "BXMSS_20_KEYGEN_COMPRESSIONS": ("impl/meta/stateful_params.py", 166, "bxmss_keygen_compressions(20) + StatelessParameterSet.keygen_compressions()"),
    "STATELESS_SIGN_COMPRESSIONS_AVG": ("impl/meta/stateless_params.py", 230, "StatelessParameterSet.sign_compressions_avg"),
    "UXMSS_31_SIGN_COMPRESSIONS_AVG": ("impl/meta/stateful_params.py", 122, "StatefulParameterSet.uxmss_sign_compressions(31)"),
    "UXMSS_255_SIGN_COMPRESSIONS_AVG": ("impl/meta/stateful_params.py", 122, "StatefulParameterSet.uxmss_sign_compressions(255)"),
    "BXMSS_5_SIGN_COMPRESSIONS_AVG": ("impl/meta/stateful_params.py", 142, "StatefulParameterSet.bxmss_sign_compressions(5)"),
    "BXMSS_8_SIGN_COMPRESSIONS_AVG": ("impl/meta/stateful_params.py", 142, "StatefulParameterSet.bxmss_sign_compressions(8)"),
    "BXMSS_10_SIGN_COMPRESSIONS_AVG": ("impl/meta/stateful_params.py", 142, "StatefulParameterSet.bxmss_sign_compressions(10)"),
    "BXMSS_12_SIGN_COMPRESSIONS_AVG": ("impl/meta/stateful_params.py", 142, "StatefulParameterSet.bxmss_sign_compressions(12)"),
    "BXMSS_16_SIGN_COMPRESSIONS_AVG": ("impl/meta/stateful_params.py", 142, "StatefulParameterSet.bxmss_sign_compressions(16)"),
    "BXMSS_20_SIGN_COMPRESSIONS_AVG": ("impl/meta/stateful_params.py", 142, "StatefulParameterSet.bxmss_sign_compressions(20)"),
    "WOTS_C_CONST_SUM_MESSAGES_LOG": ("impl/meta/stateful_params.py", 27, "StatefulParameterSet.count_target_sum_messages"),
    "WOTS_C_GRIND_FAIL_PROBABILITY_LOG": ("impl/meta/stateful_params.py", 87, "StatefulParameterSet.grind_fail_probability_log2(65536)"),
}

PARSED_NODE_CPP: dict[str, tuple[str, int, str, str, int]] = {
    "SHRINCS_SF_SIGNATURE_SIZE_MIN": ("src/crypto/shrincs.h", 26, "STATEFUL_SIGNATURE_SIZE_MIN", "548", 548),
    "SHRINCS_SF_SIGNATURE_SIZE_MAX": ("src/crypto/shrincs.h", 27, "STATEFUL_SIGNATURE_SIZE_MAX", "4619", 4619),
    "SHRINCS_SL_SIGNATURE_SIZE": ("src/crypto/shrincs.h", 29, "STATELESS_SIGNATURE_SIZE", "5777", 5777),
    "WOTS_C_CHAIN_BITS": ("src/crypto/shrincs.cpp", 24, "WOTS_CHAIN_BITS", "4", 4),
    "WOTS_TW_CHAIN_BITS": ("src/crypto/shrincs.cpp", 24, "WOTS_CHAIN_BITS", "4", 4),
    "SPHX_LAYER_COUNT": ("src/crypto/shrincs.cpp", 28, "SPHX_LAYER_COUNT", "5", 5),
    "SPHX_XMSS_HEIGHT": ("src/crypto/shrincs.cpp", 29, "SPHX_XMSS_HEIGHT", "9", 9),
    "SPHX_FORS_HEIGHT": ("src/crypto/shrincs.cpp", 30, "SPHX_FORS_HEIGHT", "13", 13),
    "SPHX_FORS_COUNT": ("src/crypto/shrincs.cpp", 31, "SPHX_FORS_COUNT", "10", 10),
    "WOTS_TW_CHAIN_COUNT1": ("src/crypto/shrincs.cpp", 32, "WOTS_TW_CHAIN_COUNT1", "32", 32),
    "WOTS_TW_CHAIN_COUNT2": ("src/crypto/shrincs.cpp", 33, "WOTS_TW_CHAIN_COUNT2", "3", 3),
    "WOTS_TW_CHAIN_COUNT": ("src/crypto/shrincs.cpp", 34, "WOTS_TW_CHAIN_COUNT", "WOTS_TW_CHAIN_COUNT1 + WOTS_TW_CHAIN_COUNT2", 35),
    "WOTS_TW_CHECKSUM_MAX": ("src/crypto/shrincs.cpp", 35, "WOTS_TW_CHECKSUM_MAX", "WOTS_TW_CHAIN_COUNT1 * WOTS_CHAIN_MAX", 480),
    "WOTS_TW_CHAINS_SIZE": ("src/crypto/shrincs.cpp", 36, "WOTS_TW_CHAINS_SIZE", "WOTS_TW_CHAIN_COUNT * N", 560),
    "SPHX_XMSS_SIGNATURE_SIZE": ("src/crypto/shrincs.cpp", 37, "SPHX_XMSS_SIGNATURE_SIZE", "WOTS_TW_CHAINS_SIZE + N * SPHX_XMSS_HEIGHT", 704),
    "HYPERTREE_SIGNATURE_SIZE": ("src/crypto/shrincs.cpp", 38, "HYPERTREE_SIGNATURE_SIZE", "SPHX_LAYER_COUNT * SPHX_XMSS_SIGNATURE_SIZE", 3520),
    "FORS_DIGEST_SIZE": ("src/crypto/shrincs.cpp", 39, "FORS_DIGEST_SIZE", "(SPHX_FORS_COUNT * SPHX_FORS_HEIGHT + 7) / 8", 17),
    "FORS_SIGNATURE_SIZE": ("src/crypto/shrincs.cpp", 40, "FORS_SIGNATURE_SIZE", "N * SPHX_FORS_COUNT * (SPHX_FORS_HEIGHT + 1)", 2240),
    "SPHX_TREE_INDEX_BITS": ("src/crypto/shrincs.cpp", 41, "SPHX_TREE_INDEX_BITS", "SPHX_XMSS_HEIGHT * (SPHX_LAYER_COUNT - 1)", 36),
    "SPHX_DIGEST_TREE_INDEX_SIZE": ("src/crypto/shrincs.cpp", 42, "SPHX_DIGEST_TREE_INDEX_SIZE", "(SPHX_TREE_INDEX_BITS + 7) / 8", 5),
    "SPHX_DIGEST_LEAF_INDEX_SIZE": ("src/crypto/shrincs.cpp", 43, "SPHX_DIGEST_LEAF_INDEX_SIZE", "(SPHX_XMSS_HEIGHT + 7) / 8", 2),
    "SPHX_SIGNATURE_SIZE": ("src/crypto/shrincs.cpp", 44, "SPHX_SIGNATURE_SIZE", "N + FORS_SIGNATURE_SIZE + HYPERTREE_SIGNATURE_SIZE", 5776),
    "FXMSS_HEIGHT": ("src/crypto/shrincs.cpp", 47, "FXMSS_HEIGHT", "255", 255),
    "FXMSS_INDEX_BITS": ("src/crypto/shrincs.cpp", 48, "FXMSS_INDEX_BITS", "64", 64),
    "WOTS_C_CHAIN_COUNT": ("src/crypto/shrincs.cpp", 49, "WOTS_C_CHAIN_COUNT", "32", 32),
    "WOTS_C_CONSTANT_SUM": ("src/crypto/shrincs.cpp", 50, "WOTS_C_CONSTANT_SUM", "240", 240),
    "WOTS_C_CHAINS_SIZE": ("src/crypto/shrincs.cpp", 51, "WOTS_C_CHAINS_SIZE", "WOTS_C_CHAIN_COUNT * N", 512),
}

PARSED_NODE_PY: dict[str, tuple[str, int, str, str, int]] = {
    "WOTS_C_CHAIN_BITS": ("test/functional/test_framework/crypto/shrincs.py", 91, "WOTS_C_CHAIN_BITS", "4", 4),
    "WOTS_TW_CHAIN_BITS": ("test/functional/test_framework/crypto/shrincs.py", 92, "WOTS_TW_CHAIN_BITS", "4", 4),
    "SPHX_LAYER_COUNT": ("test/functional/test_framework/crypto/shrincs.py", 93, "SPHX_LAYER_COUNT", "5", 5),
    "SPHX_XMSS_HEIGHT": ("test/functional/test_framework/crypto/shrincs.py", 94, "SPHX_XMSS_HEIGHT", "9", 9),
    "SPHX_FORS_HEIGHT": ("test/functional/test_framework/crypto/shrincs.py", 95, "SPHX_FORS_HEIGHT", "13", 13),
    "SPHX_FORS_COUNT": ("test/functional/test_framework/crypto/shrincs.py", 96, "SPHX_FORS_COUNT", "10", 10),
    "FXMSS_HEIGHT": ("test/functional/test_framework/crypto/shrincs.py", 97, "FXMSS_HEIGHT", "255", 255),
    "BXMSS_MAX_DEPTH": ("test/functional/test_framework/crypto/shrincs.py", 98, "BXMSS_MAX_DEPTH", "64", 64),
    "FXMSS_INDEX_BITS": ("test/functional/test_framework/crypto/shrincs.py", 99, "FXMSS_INDEX_BITS", "64", 64),
    "WOTS_TW_CHAIN_COUNT1": ("test/functional/test_framework/crypto/shrincs.py", 108, "WOTS_TW_CHAIN_COUNT1", "ceildiv(128, WOTS_TW_CHAIN_BITS)", 32),
    "WOTS_TW_CHECKSUM_MAX": ("test/functional/test_framework/crypto/shrincs.py", 109, "WOTS_TW_CHECKSUM_MAX", "WOTS_TW_CHAIN_COUNT1 * (2**WOTS_TW_CHAIN_BITS - 1)", 480),
    "WOTS_TW_CHAIN_COUNT2": ("test/functional/test_framework/crypto/shrincs.py", 110, "WOTS_TW_CHAIN_COUNT2", "ceildiv(WOTS_TW_CHECKSUM_MAX.bit_length(), WOTS_TW_CHAIN_BITS)", 3),
    "WOTS_TW_CHAIN_COUNT": ("test/functional/test_framework/crypto/shrincs.py", 111, "WOTS_TW_CHAIN_COUNT", "WOTS_TW_CHAIN_COUNT1 + WOTS_TW_CHAIN_COUNT2", 35),
    "WOTS_TW_CHAINS_SIZE": ("test/functional/test_framework/crypto/shrincs.py", 112, "WOTS_TW_CHAINS_SIZE", "WOTS_TW_CHAIN_COUNT * 16", 560),
    "WOTS_C_CHAIN_COUNT": ("test/functional/test_framework/crypto/shrincs.py", 113, "WOTS_C_CHAIN_COUNT", "ceildiv(128, WOTS_C_CHAIN_BITS)", 32),
    "WOTS_C_CHAINS_SIZE": ("test/functional/test_framework/crypto/shrincs.py", 114, "WOTS_C_CHAINS_SIZE", "WOTS_C_CHAIN_COUNT * 16", 512),
    "WOTS_C_CONSTANT_SUM": ("test/functional/test_framework/crypto/shrincs.py", 115, "WOTS_C_CONSTANT_SUM", "ceildiv((WOTS_C_CHAIN_COUNT - 1) * (2**WOTS_C_CHAIN_BITS - 1) + 2**WOTS_C_CHAIN_BITS - 2**(WOTS_C_CHAIN_BITS * WOTS_C_CHAIN_COUNT - 128), 2)", 240),
    "SPHX_XMSS_SIGNATURE_SIZE": ("test/functional/test_framework/crypto/shrincs.py", 120, "SPHX_XMSS_SIGNATURE_SIZE", "WOTS_TW_CHAINS_SIZE + 16 * SPHX_XMSS_HEIGHT", 704),
    "HYPERTREE_SIGNATURE_SIZE": ("test/functional/test_framework/crypto/shrincs.py", 121, "HYPERTREE_SIGNATURE_SIZE", "SPHX_LAYER_COUNT * SPHX_XMSS_SIGNATURE_SIZE", 3520),
    "FXMSS_SIGNATURE_SIZE_MIN": ("test/functional/test_framework/crypto/shrincs.py", 122, "FXMSS_SIGNATURE_SIZE_MIN", "2 + WOTS_C_CHAINS_SIZE + 16", 530),
    "FXMSS_SIGNATURE_SIZE_MAX": ("test/functional/test_framework/crypto/shrincs.py", 123, "FXMSS_SIGNATURE_SIZE_MAX", "2 + WOTS_C_CHAINS_SIZE + 16 * FXMSS_HEIGHT", 4594),
    "SHRINCS_SF_SIGNATURE_SIZE_MIN": ("test/functional/test_framework/crypto/shrincs.py", 124, "SHRINCS_SF_SIGNATURE_SIZE_MIN", "1 + 16 + 1 + FXMSS_SIGNATURE_SIZE_MIN", 548),
    "SHRINCS_SF_SIGNATURE_SIZE_MAX": ("test/functional/test_framework/crypto/shrincs.py", 125, "SHRINCS_SF_SIGNATURE_SIZE_MAX", "1 + 16 + 8 + FXMSS_SIGNATURE_SIZE_MAX", 4619),
    "FORS_DIGEST_SIZE": ("test/functional/test_framework/crypto/shrincs.py", 126, "FORS_DIGEST_SIZE", "ceildiv(SPHX_FORS_COUNT * SPHX_FORS_HEIGHT, 8)", 17),
    "FORS_SIGNATURE_SIZE": ("test/functional/test_framework/crypto/shrincs.py", 127, "FORS_SIGNATURE_SIZE", "16 * SPHX_FORS_COUNT * (SPHX_FORS_HEIGHT + 1)", 2240),
    "SPHX_TREE_INDEX_BITS": ("test/functional/test_framework/crypto/shrincs.py", 128, "SPHX_TREE_INDEX_BITS", "SPHX_XMSS_HEIGHT * (SPHX_LAYER_COUNT - 1)", 36),
    "SPHX_DIGEST_TREE_INDEX_SIZE": ("test/functional/test_framework/crypto/shrincs.py", 129, "SPHX_DIGEST_TREE_INDEX_SIZE", "ceildiv(SPHX_TREE_INDEX_BITS, 8)", 5),
    "SPHX_DIGEST_LEAF_INDEX_SIZE": ("test/functional/test_framework/crypto/shrincs.py", 130, "SPHX_DIGEST_LEAF_INDEX_SIZE", "ceildiv(SPHX_XMSS_HEIGHT, 8)", 2),
    "SPHX_DIGEST_PREFIX_SIZE": ("test/functional/test_framework/crypto/shrincs.py", 131, "SPHX_DIGEST_PREFIX_SIZE", "FORS_DIGEST_SIZE + SPHX_DIGEST_TREE_INDEX_SIZE + SPHX_DIGEST_LEAF_INDEX_SIZE", 24),
    "SPHX_SIGNATURE_SIZE": ("test/functional/test_framework/crypto/shrincs.py", 134, "SPHX_SIGNATURE_SIZE", "16 + FORS_SIGNATURE_SIZE + HYPERTREE_SIGNATURE_SIZE", 5776),
    "SHRINCS_SL_SIGNATURE_SIZE": ("test/functional/test_framework/crypto/shrincs.py", 135, "SHRINCS_SL_SIGNATURE_SIZE", "1 + SPHX_SIGNATURE_SIZE", 5777),
}

PARSED_WALLET_RS: dict[str, tuple[str, int, str, str, int]] = {
    "WOTS_C_CHAIN_BITS": ("crates/shrincs/src/wots.rs", 10, "CHAIN_BITS", "4", 4),
    "WOTS_TW_CHAIN_BITS": ("crates/shrincs/src/wots.rs", 10, "CHAIN_BITS", "4", 4),
    "WOTS_TW_CHAIN_COUNT1": ("crates/shrincs/src/wots.rs", 14, "WOTS_TW_CHAIN_COUNT1", "32", 32),
    "WOTS_TW_CHAIN_COUNT2": ("crates/shrincs/src/wots.rs", 15, "WOTS_TW_CHAIN_COUNT2", "3", 3),
    "WOTS_TW_CHAIN_COUNT": ("crates/shrincs/src/wots.rs", 16, "WOTS_TW_CHAIN_COUNT", "WOTS_TW_CHAIN_COUNT1 + WOTS_TW_CHAIN_COUNT2", 35),
    "WOTS_TW_CHECKSUM_MAX": ("crates/shrincs/src/wots.rs", 17, "WOTS_TW_CHECKSUM_MAX", "WOTS_TW_CHAIN_COUNT1 as u32 * CHAIN_MAX", 480),
    "WOTS_TW_CHAINS_SIZE": ("crates/shrincs/src/wots.rs", 18, "WOTS_TW_CHAINS_SIZE", "WOTS_TW_CHAIN_COUNT * N", 560),
    "WOTS_C_CHAIN_COUNT": ("crates/shrincs/src/wots.rs", 20, "WOTS_C_CHAIN_COUNT", "32", 32),
    "WOTS_C_CHAINS_SIZE": ("crates/shrincs/src/wots.rs", 21, "WOTS_C_CHAINS_SIZE", "WOTS_C_CHAIN_COUNT * N", 512),
    "WOTS_C_CONSTANT_SUM": ("crates/shrincs/src/wots.rs", 22, "WOTS_C_CONSTANT_SUM", "240", 240),
    "SPHX_LAYER_COUNT": ("crates/shrincs/src/stateless.rs", 10, "SPHX_LAYER_COUNT", "5", 5),
    "SPHX_XMSS_HEIGHT": ("crates/shrincs/src/stateless.rs", 11, "SPHX_XMSS_HEIGHT", "9", 9),
    "SPHX_FORS_HEIGHT": ("crates/shrincs/src/stateless.rs", 12, "SPHX_FORS_HEIGHT", "13", 13),
    "SPHX_FORS_COUNT": ("crates/shrincs/src/stateless.rs", 13, "SPHX_FORS_COUNT", "10", 10),
    "SPHX_XMSS_SIGNATURE_SIZE": ("crates/shrincs/src/stateless.rs", 15, "SPHX_XMSS_SIGNATURE_SIZE", "WOTS_TW_CHAINS_SIZE + N * SPHX_XMSS_HEIGHT as usize", 704),
    "HYPERTREE_SIGNATURE_SIZE": ("crates/shrincs/src/stateless.rs", 16, "HYPERTREE_SIGNATURE_SIZE", "SPHX_LAYER_COUNT * SPHX_XMSS_SIGNATURE_SIZE", 3520),
    "FORS_DIGEST_SIZE": ("crates/shrincs/src/stateless.rs", 17, "FORS_DIGEST_SIZE", "17", 17),
    "FORS_SIGNATURE_SIZE": ("crates/shrincs/src/stateless.rs", 18, "FORS_SIGNATURE_SIZE", "N * SPHX_FORS_COUNT * (SPHX_FORS_HEIGHT as usize + 1)", 2240),
    "SPHX_TREE_INDEX_BITS": ("crates/shrincs/src/stateless.rs", 19, "SPHX_TREE_INDEX_BITS", "SPHX_XMSS_HEIGHT * (SPHX_LAYER_COUNT as u32 - 1)", 36),
    "SPHX_DIGEST_TREE_INDEX_SIZE": ("crates/shrincs/src/stateless.rs", 20, "SPHX_DIGEST_TREE_INDEX_SIZE", "5", 5),
    "SPHX_DIGEST_LEAF_INDEX_SIZE": ("crates/shrincs/src/stateless.rs", 21, "SPHX_DIGEST_LEAF_INDEX_SIZE", "2", 2),
    "SPHX_SIGNATURE_SIZE": ("crates/shrincs/src/stateless.rs", 22, "SPHX_SIGNATURE_SIZE", "N + FORS_SIGNATURE_SIZE + HYPERTREE_SIGNATURE_SIZE", 5776),
    "SHRINCS_SL_SIGNATURE_SIZE": ("crates/shrincs/src/lib.rs", 65, "STATELESS_SIGNATURE_SIZE", "1 + stateless::SPHX_SIGNATURE_SIZE", 5777),
    "SHRINCS_SF_SIGNATURE_SIZE_MIN": ("crates/shrincs/src/lib.rs", 67, "STATEFUL_SIGNATURE_SIZE_MIN", "1 + 16 + 1 + wots::WOTS_C_SIGNATURE_SIZE + 16", 548),
    "SHRINCS_SF_SIGNATURE_SIZE_MAX": ("crates/shrincs/src/lib.rs", 69, "STATEFUL_SIGNATURE_SIZE_MAX", "1 + 16 + 8 + wots::WOTS_C_SIGNATURE_SIZE + 16 * FXMSS_HEIGHT as usize", 4619),
    "FXMSS_HEIGHT": ("crates/shrincs/src/lib.rs", 75, "FXMSS_HEIGHT", "255", 255),
    "BXMSS_MAX_DEPTH": ("crates/shrincs/src/lib.rs", 77, "BXMSS_MAX_DEPTH", "64", 64),
    "FXMSS_INDEX_BITS": ("crates/shrincs/src/lib.rs", 84, "FXMSS_INDEX_BITS", "64", 64),
}

PARSED_LIBSHRINCS_C: dict[str, tuple[str, int, str, str, int]] = {
    "WOTS_C_CHAIN_BITS": ("src/params.h", 17, "WOTS_C_CHAIN_BITS", "4", 4),
    "WOTS_C_CHAIN_COUNT": ("src/params.h", 18, "WOTS_C_CHAIN_COUNT", "32", 32),
    "WOTS_C_CONSTANT_SUM": ("src/params.h", 20, "WOTS_C_CONSTANT_SUM", "240", 240),
    "WOTS_C_CHAINS_SIZE": ("src/wots.c", 20, "WOTS_C_CHAINS_SIZE", "WOTS_C_CHAIN_COUNT * N", 512),
}


# ---------------------------------------------------------------------------
# Live pinned-source parser (used when --src-dir is supplied)
# ---------------------------------------------------------------------------
def git_blob_sha1(path: pathlib.Path) -> str:
    data = path.read_bytes()
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def verify_live_pinned_sources(src_dir: pathlib.Path) -> dict[str, int]:
    """Verify every pinned file blob SHA-1 and live-parse all constants to confirm zero drift."""
    for rel, exp in PINNED_BLOBS.items():
        got = git_blob_sha1(src_dir / rel)
        if got != exp:
            raise AssertionError(f"Blob mismatch on {rel}: {got} != {exp}")

    pat = re.compile(r"<!--\s*CONST\s+START\s+(\S+)\s*-->(.*?)<!--\s*CONST\s+END\s+(\S+)\s*-->", re.S)
    bip_t = (src_dir / "bip/bip-XXXX.md").read_text(encoding="utf-8")
    src_t = (src_dir / "bip-src/SHRINCS.md").read_text(encoding="utf-8")
    bm = [(bip_t[: m.start()].count("\n") + 1, m.group(1), m.group(2).strip()) for m in pat.finditer(bip_t)]
    sm = [(src_t[: m.start()].count("\n") + 1, m.group(1), m.group(2).strip()) for m in pat.finditer(src_t)]
    assert len(bm) == len(PINNED_BIP_MARKERS) == len(sm) == 78
    for (bl, sl, name, val), (bl2, n2, v2), (sl2, n3, v3) in zip(PINNED_BIP_MARKERS, bm, sm):
        assert (bl, name, val) == (bl2, n2, v2), f"bip-XXXX.md marker drift at L{bl2}: {n2}"
        assert (sl, name, val) == (sl2, n3, v3), f"SHRINCS.md marker drift at L{sl2}: {n3}"

    # AST-parse reference & node Python constants (never exec)
    def parse_py_file(path: pathlib.Path) -> dict[str, tuple[int, int]]:
        text = path.read_text(encoding="utf-8")
        tree = ast.parse(text)
        env: dict[str, int] = {}
        res: dict[str, tuple[int, int]] = {}

        def ev(node: ast.AST) -> int:
            if isinstance(node, ast.Constant) and isinstance(node.value, int):
                return node.value
            if isinstance(node, ast.Name) and node.id in env:
                return env[node.id]
            if isinstance(node, ast.BinOp):
                l, r = ev(node.left), ev(node.right)
                if isinstance(node.op, ast.Add):
                    return l + r
                if isinstance(node.op, ast.Sub):
                    return l - r
                if isinstance(node.op, ast.Mult):
                    return l * r
                if isinstance(node.op, ast.Pow):
                    return l**r
                if isinstance(node.op, ast.FloorDiv):
                    return l // r
            if isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name) and node.func.id == "ceildiv":
                    a, b = ev(node.args[0]), ev(node.args[1])
                    return (a + b - 1) // b
                if isinstance(node.func, ast.Name) and node.func.id == "sum":
                    gen = node.args[0]
                    assert isinstance(gen, ast.GeneratorExp)
                    comp = gen.generators[0]
                    rng_args = [ev(a) for a in comp.iter.args]
                    tot = 0
                    var = comp.target.id
                    for v in range(*rng_args):
                        env[var] = v
                        cond = comp.ifs[0]
                        if ev(cond.left) <= ev(cond.comparators[0]):
                            tot += ev(gen.elt)
                    env.pop(var, None)
                    return tot
                if isinstance(node.func, ast.Attribute) and node.func.attr == "bit_length":
                    return ev(node.func.value).bit_length()
            raise ValueError(ast.dump(node))

        for stmt in tree.body:
            if isinstance(stmt, ast.Assign) and len(stmt.targets) == 1 and isinstance(stmt.targets[0], ast.Name):
                k = stmt.targets[0].id
                if k.isupper():
                    try:
                        val = ev(stmt.value)
                        env[k] = val
                        res[k] = (stmt.lineno, val)
                    except Exception:
                        pass
        return res

    ref_live = parse_py_file(src_dir / "bip/bip-XXXX/impl/shrincs.py")
    for k, (_, ln, sym, _, val) in PARSED_REF_PY.items():
        assert ref_live[sym] == (ln, val), f"ref_py drift on {k}: {ref_live.get(sym)} != {(ln, val)}"

    npy_live = parse_py_file(src_dir / "net-node/test/functional/test_framework/crypto/shrincs.py")
    for k, (_, ln, sym, _, val) in PARSED_NODE_PY.items():
        assert npy_live[sym] == (ln, val), f"node_py drift on {k}: {npy_live.get(sym)} != {(ln, val)}"

    # Parse C++ node constants
    cpp_env: dict[str, int] = {"CSHA256::OUTPUT_SIZE": 32}
    cpp_live: dict[str, tuple[str, int, int]] = {}
    pat_c = re.compile(r"constexpr\s+[\w\s:]+\s+([A-Z][A-Z0-9_]*)\s*\{([^}]+)\}\s*;")
    for rel in ("src/crypto/shrincs.h", "src/crypto/shrincs.cpp"):
        for ln, line in enumerate((src_dir / "net-node" / rel).read_text(encoding="utf-8").splitlines(), 1):
            m = pat_c.search(line)
            if m:
                sym, expr = m.group(1), m.group(2).strip()
                py_expr = re.sub(r"(\d+)U\b", r"\1", expr).replace("/", "//")
                val = eval(py_expr, {"__builtins__": {}}, cpp_env)
                cpp_env[sym] = val
                cpp_live[sym] = (rel, ln, val)
    for k, (rel, ln, sym, _, val) in PARSED_NODE_CPP.items():
        assert cpp_live[sym] == (rel, ln, val), f"node_cpp drift on {k}"

    # Parse Rust wallet constants
    rs_env: dict[str, int] = {}
    rs_live: dict[str, tuple[str, int, int]] = {}
    pat_r = re.compile(r"(?:pub\s+)?const\s+([A-Z][A-Z0-9_]*)\s*:\s*[a-z0-9_]+\s*=\s*([^;]+);", re.S)
    pending = []
    for rel in (
        "crates/shrincs/src/hash.rs",
        "crates/shrincs/src/wots.rs",
        "crates/shrincs/src/stateless.rs",
        "crates/shrincs/src/lib.rs",
    ):
        text = (src_dir / "net-wallet" / rel).read_text(encoding="utf-8")
        for m in pat_r.finditer(text):
            sym = m.group(1)
            expr = " ".join(m.group(2).split())
            ln = text[: m.start()].count("\n") + 1
            py_expr = re.sub(r"\b(?:wots|stateless|hash)::", "", re.sub(r"\bas\s+[a-z0-9_]+\b", "", expr))
            pending.append((sym, rel, ln, py_expr))
    for _ in range(5):
        nxt = []
        for item in pending:
            sym, rel, ln, py_expr = item
            try:
                val = eval(py_expr, {"__builtins__": {}}, rs_env)
                rs_env[sym] = val
                rs_live[sym] = (rel, ln, val)
            except Exception:
                nxt.append(item)
        pending = nxt
    assert not pending
    for k, (rel, ln, sym, _, val) in PARSED_WALLET_RS.items():
        assert rs_live[sym] == (rel, ln, val), f"wallet_rs drift on {k}"

    # Parse C libshrincs constants (main & hgrind)
    def parse_c_set(root: pathlib.Path) -> dict[str, tuple[str, int, int]]:
        env: dict[str, int] = {}
        out: dict[str, tuple[str, int, int]] = {}
        pat_def = re.compile(r"^\s*#define\s+([A-Z][A-Z0-9_]*)\s+(.+)$")
        pat_enum = re.compile(r"^\s*([A-Z][A-Z0-9_]*)\s*=\s*(.+)$")
        for rel in ("include/shrincs.h", "src/params.h", "src/thash.h", "src/wots.c"):
            p = root / rel
            if not p.exists():
                p = src_dir / "libshrincs" / rel
            for ln, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
                m = pat_def.match(line) or pat_enum.match(line)
                if not m:
                    continue
                sym = m.group(1)
                raw = re.sub(r"//.*", "", re.sub(r"/\*.*?\*/", "", m.group(2))).strip().rstrip(",").strip()
                if not raw:
                    continue
                try:
                    val = eval(raw, {"__builtins__": {}}, env)
                    env[sym] = val
                    out[sym] = (rel, ln, val)
                except Exception:
                    pass
        return out

    c_main = parse_c_set(src_dir / "libshrincs")
    c_hg = parse_c_set(src_dir / "libshrincs-hgrind")
    for k, (rel, ln, sym, _, val) in PARSED_LIBSHRINCS_C.items():
        assert c_main[sym] == (rel, ln, val), f"libshrincs main drift on {k}"
        assert c_hg[sym] == (rel, ln, val), f"libshrincs hgrind drift on {k}"
    assert c_main["GRIND_PAD"][2] == 4 and c_hg["GRIND_PAD"][2] == 8

    return {
        "blobs_verified": len(PINNED_BLOBS),
        "markers_verified": len(bm),
        "ref_py_verified": len(PARSED_REF_PY),
        "node_cpp_verified": len(PARSED_NODE_CPP),
        "node_py_verified": len(PARSED_NODE_PY),
        "wallet_rs_verified": len(PARSED_WALLET_RS),
        "libshrincs_verified": len(PARSED_LIBSHRINCS_C),
    }


# ---------------------------------------------------------------------------
# Independent mathematical calculator (from the 11 base parameters)
# ---------------------------------------------------------------------------
def ceildiv(a: int, b: int) -> int:
    return (a + b - 1) // b


def sha256_blocks(byte_len: int) -> int:
    return (byte_len + 9 + 63) // 64


def compute_all_constants() -> dict[str, dict]:
    """Compute all 66 distinct R4 BIP constants independently from first principles."""
    n = 16
    w_c_bits = 4
    w_c_cnt = 32
    fxmss_h = 255
    bxmss_max = 64
    fxmss_idx_bits = 64
    w_tw_bits = 4
    sphx_d = 5
    sphx_hp = 9
    sphx_a = 13
    sphx_k = 10

    # Derived sizes and counts
    wots_c_chains_size = w_c_cnt * n
    wots_c_const_sum = ceildiv(
        (w_c_cnt - 1) * (2**w_c_bits - 1) + 2**w_c_bits - 2 ** (w_c_bits * w_c_cnt - 128), 2
    )
    fxmss_sig_min = 2 + wots_c_chains_size + n
    fxmss_sig_max = 2 + wots_c_chains_size + n * fxmss_h
    sf_sig_min = 1 + n + 1 + fxmss_sig_min
    sf_sig_max = 1 + n + 8 + fxmss_sig_max

    wots_tw_cnt1 = ceildiv(128, w_tw_bits)
    wots_tw_csum_max = wots_tw_cnt1 * (2**w_tw_bits - 1)
    wots_tw_cnt2 = ceildiv(wots_tw_csum_max.bit_length(), w_tw_bits)
    wots_tw_cnt = wots_tw_cnt1 + wots_tw_cnt2
    wots_tw_chains_size = wots_tw_cnt * n
    sphx_xmss_sig = wots_tw_chains_size + n * sphx_hp
    ht_sig = sphx_d * sphx_xmss_sig
    fors_dig_size = ceildiv(sphx_k * sphx_a, 8)
    fors_sig = n * sphx_k * (sphx_a + 1)
    sphx_sig = n + fors_sig + ht_sig
    sl_sig = 1 + sphx_sig
    tree_idx_bits = sphx_hp * (sphx_d - 1)
    tree_idx_size = ceildiv(tree_idx_bits, 8)
    leaf_idx_size = ceildiv(sphx_hp, 8)
    digest_prefix = fors_dig_size + tree_idx_size + leaf_idx_size

    # Exact DP for 32 base-16 digits
    dp: dict[int, int] = {0: 1}
    for _ in range(w_c_cnt):
        ndp: dict[int, int] = {}
        for s, cnt in dp.items():
            for digit in range(2**w_c_bits):
                ndp[s + digit] = ndp.get(s + digit, 0) + cnt
        dp = ndp
    assert sum(dp.values()) == 2**128

    const_sum_msgs = dp[wots_c_const_sum]
    p_grind = Fraction(const_sum_msgs, 2**128)
    e_grind_tries = float(1 / p_grind)
    log2_const_sum_msgs = math.log2(const_sum_msgs)
    log2_grind_fail = -(65536 * math.log1p(-float(p_grind)) / math.log(2))

    # Exact DP for WOTS-TW checksum digits and min/max verify steps
    csum_digit_weighted = 0
    wots_tw_ver_min = 10**9
    wots_tw_ver_max = -1
    for s, cnt in dp.items():
        cs = wots_tw_csum_max - s
        c0, c1, c2 = (cs >> 8) & 15, (cs >> 4) & 15, cs & 15
        csum_digit_weighted += cnt * (c0 + c1 + c2)
        vsteps = (wots_tw_csum_max - s) + (15 - c0) + (15 - c1) + (15 - c2)
        if vsteps < wots_tw_ver_min:
            wots_tw_ver_min = vsteps
        if vsteps > wots_tw_ver_max:
            wots_tw_ver_max = vsteps
    e_wots_tw_sign_steps = 240.0 + (csum_digit_weighted / (2**128))
    assert wots_tw_ver_min == 45 and wots_tw_ver_max == 510

    # Cached-prefix SHA-256 compression counts (32B msg, empty ctx, 16B complementary root, 2B framing = 50B)
    # Cached pk_seed||zeros(48): T_sf=9, T_sl=10, T_k=3, F=H=PRF=H_grind=1
    # Uncached H_msg_sf = 2+2 = 4; H_msg_sl = 2+2 = 4
    # Cached HMAC ipad/opad: PRF_msg_sf = 2+1 = 3; PRF_msg_sl = 2+1 = 3
    t_sf_c = sha256_blocks(22 + wots_c_chains_size)  # 9
    t_sl_c = sha256_blocks(22 + wots_tw_chains_size)  # 10
    t_k_c = sha256_blocks(22 + sphx_k * n)  # 3
    h_msg_sf_c = sha256_blocks(16 + 16 + 16 + 9 + 50) + sha256_blocks(16 + 16 + 32 + 9)  # 2 + 2 = 4
    h_msg_sl_c = sha256_blocks(16 + 16 + 16 + 50) + sha256_blocks(16 + 16 + 32 + 4)  # 2 + 2 = 4
    prf_msg_sf_c = sha256_blocks(16 + 9 + 50) + sha256_blocks(32)  # 2 + 1 = 3
    prf_msg_sl_c = sha256_blocks(16 + 50) + sha256_blocks(32)  # 2 + 1 = 3

    sf_ver_min = h_msg_sf_c + 1 + (w_c_cnt * 15 - wots_c_const_sum) + t_sf_c + 1  # 255
    sf_ver_max = h_msg_sf_c + 1 + (w_c_cnt * 15 - wots_c_const_sum) + t_sf_c + fxmss_h  # 509
    sf_ver_cpb_max = sf_ver_min / sf_sig_min  # max at depth=1

    fors_ver_c = sphx_k * (1 + sphx_a) + t_k_c  # 143
    sl_ver_min = h_msg_sl_c + fors_ver_c + sphx_d * (wots_tw_ver_min + t_sl_c + sphx_hp)  # 467
    sl_ver_max = h_msg_sl_c + fors_ver_c + sphx_d * (wots_tw_ver_max + t_sl_c + sphx_hp)  # 2792
    sl_ver_cpb_max = sl_ver_max / sl_sig

    wots_tw_leaf_c = wots_tw_cnt * (1 + 15) + t_sl_c  # 570
    sl_keygen_c = (1 << sphx_hp) * wots_tw_leaf_c + ((1 << sphx_hp) - 1)  # 292351
    wots_c_leaf_c = w_c_cnt * (1 + 15) + t_sf_c  # 521

    def uxmss_kg_sf(d: int) -> int:
        return (d + 1) * wots_c_leaf_c + d

    def bxmss_kg_sf(d: int) -> int:
        return (1 << d) * wots_c_leaf_c + ((1 << d) - 1)

    def uxmss_sign_exact(d: int) -> float:
        return prf_msg_sf_c + h_msg_sf_c + e_grind_tries + w_c_cnt + wots_c_const_sum + d * wots_c_leaf_c + (d * (d - 1)) / (2 * (d + 1))

    def bxmss_sign_exact(d: int) -> float:
        L = 1 << d
        return prf_msg_sf_c + h_msg_sf_c + e_grind_tries + w_c_cnt + wots_c_const_sum + (L - 1) * wots_c_leaf_c + (L - 1 - d)

    fors_sign_c = sphx_k * (3 * (1 << sphx_a) - 1) + t_k_c  # 245753
    top_xmss_sign_exact = ((1 << sphx_hp) - 1) * wots_tw_leaf_c + ((1 << sphx_hp) - 1 - sphx_hp) + wots_tw_cnt + e_wots_tw_sign_steps
    sl_sign_exact = prf_msg_sl_c + h_msg_sl_c + fors_sign_c + (sphx_d - 1) * sl_keygen_c + top_xmss_sign_exact

    # External standard baselines (FIPS 205 SLH-DSA-SHA2-128s, FIPS 204 ML-DSA-44)
    slh_128s_pk, slh_128s_sig = 32, 7856
    mldsa_44_pk, mldsa_44_sig = 1312, 2420
    slh_128s_ver_max = 4 + (14 * (1 + 12) + sha256_blocks(22 + 14 * 16)) + 7 * (510 + 10 + 9)  # 3893
    slh_128s_sign_exact = (
        (sha256_blocks(16 + 34) + sha256_blocks(32))  # PRF_msg cached HMAC (50B inner -> 1 block + 1 outer = 2)
        + 4  # H_msg (inner 82B -> 2, outer 68B -> 2)
        + 14 * (3 * (1 << 12) - 1) + sha256_blocks(22 + 14 * 16)  # FORS (172022)
        + 6 * sl_keygen_c
        + top_xmss_sign_exact
    )
    budget_200yr_pct = ((4_000_000 / sl_sig) * (200 * 365 * 24 * 6) / (2**40)) * 100.0
    wots_tw_inc_pct = ((wots_tw_chains_size - (2 + wots_c_chains_size)) / sf_sig_min) * 100.0

    def rec(
        kind: str,
        calc_str: str,
        exact_str: str,
        rounding: str,
        formula: str,
        basis: str,
        workload: dict | None = None,
    ) -> dict:
        d = {
            "quantity_kind": kind,
            "calculated_value": calc_str,
            "exact_value_str": exact_str,
            "rounding_rule": rounding,
            "formula": formula,
            "evidence_basis": basis,
        }
        if workload is not None:
            d["workload_assumptions"] = workload
        return d

    wl_sf_ver = {"message_bytes": 32, "context_bytes": 0, "complementary_root_bytes": 16, "domain_prefix_bytes": 2, "cached_prefixes": ["pk_seed||zeros(48)"]}
    wl_sl_ver = {"message_bytes": 32, "context_bytes": 0, "complementary_root_bytes": 16, "domain_prefix_bytes": 2, "cached_prefixes": ["pk_seed||zeros(48)"]}
    wl_keygen = {"message_bytes": None, "context_bytes": None, "cached_prefixes": ["pk_seed||zeros(48)"]}
    wl_sf_sign = {"message_bytes": 32, "context_bytes": 0, "complementary_root_bytes": 16, "domain_prefix_bytes": 2, "cached_prefixes": ["pk_seed||zeros(48)", "hmac_ipad(sk_prf||0xff*48)", "hmac_opad(sk_prf||0xff*48)"]}
    wl_sl_sign = {"message_bytes": 32, "context_bytes": 0, "complementary_root_bytes": 16, "domain_prefix_bytes": 2, "cached_prefixes": ["pk_seed||zeros(48)", "hmac_ipad(sk_prf||0x00*48)", "hmac_opad(sk_prf||0x00*48)"]}

    return {
        # Parameters (10 named in CONST markers)
        "WOTS_C_CHAIN_BITS": rec("parameter", str(w_c_bits), "4", "exact-integer", "base parameter lg(w) = 4", "exact-formula"),
        "WOTS_C_CHAIN_COUNT": rec("parameter", str(w_c_cnt), "32", "exact-integer", "ceildiv(128, WOTS_C_CHAIN_BITS)", "exact-formula"),
        "FXMSS_HEIGHT": rec("parameter", str(fxmss_h), "255", "exact-integer", "base parameter max FXMSS depth / root height = 255", "exact-formula"),
        "BXMSS_MAX_DEPTH": rec("parameter", str(bxmss_max), "64", "exact-integer", "base parameter max BXMSS depth = 64 <= FXMSS_INDEX_BITS", "exact-formula"),
        "FXMSS_INDEX_BITS": rec("parameter", str(fxmss_idx_bits), "64", "exact-integer", "base parameter FXMSS node index bit width = 64", "exact-formula"),
        "WOTS_TW_CHAIN_BITS": rec("parameter", str(w_tw_bits), "4", "exact-integer", "base parameter FIPS 205 lg_w = 4", "exact-formula"),
        "SPHX_LAYER_COUNT": rec("parameter", str(sphx_d), "5", "exact-integer", "base parameter FIPS 205 d = 5", "exact-formula"),
        "SPHX_XMSS_HEIGHT": rec("parameter", str(sphx_hp), "9", "exact-integer", "base parameter FIPS 205 h' = 9", "exact-formula"),
        "SPHX_FORS_HEIGHT": rec("parameter", str(sphx_a), "13", "exact-integer", "base parameter FIPS 205 a = 13", "exact-formula"),
        "SPHX_FORS_COUNT": rec("parameter", str(sphx_k), "10", "exact-integer", "base parameter FIPS 205 k = 10", "exact-formula"),
        # Derived constants (21)
        "WOTS_C_CHAINS_SIZE": rec("derived_size", str(wots_c_chains_size), "512", "exact-integer", "WOTS_C_CHAIN_COUNT * 16", "exact-formula"),
        "WOTS_C_CONSTANT_SUM": rec("derived_constant", str(wots_c_const_sum), "240", "exact-integer", "ceildiv((32-1)*15 + 16 - 2^(4*32-128), 2)", "exact-formula"),
        "FXMSS_SIGNATURE_SIZE_MIN": rec("derived_size", str(fxmss_sig_min), "530", "exact-integer", "2 + WOTS_C_CHAINS_SIZE + 16", "exact-formula"),
        "FXMSS_SIGNATURE_SIZE_MAX": rec("derived_size", str(fxmss_sig_max), "4594", "exact-integer", "2 + WOTS_C_CHAINS_SIZE + 16 * FXMSS_HEIGHT", "exact-formula"),
        "SHRINCS_SF_SIGNATURE_SIZE_MIN": rec("derived_size", str(sf_sig_min), "548", "exact-integer", "1 + 16 + 1 + FXMSS_SIGNATURE_SIZE_MIN", "exact-formula"),
        "SHRINCS_SF_SIGNATURE_SIZE_MAX": rec("derived_size", str(sf_sig_max), "4619", "exact-integer", "1 + 16 + 8 + FXMSS_SIGNATURE_SIZE_MAX", "exact-formula"),
        "WOTS_TW_CHAIN_COUNT1": rec("derived_count", str(wots_tw_cnt1), "32", "exact-integer", "ceildiv(128, WOTS_TW_CHAIN_BITS)", "exact-formula"),
        "WOTS_TW_CHECKSUM_MAX": rec("derived_constant", str(wots_tw_csum_max), "480", "exact-integer", "WOTS_TW_CHAIN_COUNT1 * (2**WOTS_TW_CHAIN_BITS - 1)", "exact-formula"),
        "WOTS_TW_CHAIN_COUNT2": rec("derived_count", str(wots_tw_cnt2), "3", "exact-integer", "ceildiv(WOTS_TW_CHECKSUM_MAX.bit_length(), WOTS_TW_CHAIN_BITS)", "exact-formula"),
        "WOTS_TW_CHAIN_COUNT": rec("derived_count", str(wots_tw_cnt), "35", "exact-integer", "WOTS_TW_CHAIN_COUNT1 + WOTS_TW_CHAIN_COUNT2", "exact-formula"),
        "WOTS_TW_CHAINS_SIZE": rec("derived_size", str(wots_tw_chains_size), "560", "exact-integer", "WOTS_TW_CHAIN_COUNT * 16", "exact-formula"),
        "SPHX_XMSS_SIGNATURE_SIZE": rec("derived_size", str(sphx_xmss_sig), "704", "exact-integer", "WOTS_TW_CHAINS_SIZE + 16 * SPHX_XMSS_HEIGHT", "exact-formula"),
        "HYPERTREE_SIGNATURE_SIZE": rec("derived_size", str(ht_sig), "3520", "exact-integer", "SPHX_LAYER_COUNT * SPHX_XMSS_SIGNATURE_SIZE", "exact-formula"),
        "FORS_DIGEST_SIZE": rec("derived_size", str(fors_dig_size), "17", "exact-integer", "ceildiv(SPHX_FORS_COUNT * SPHX_FORS_HEIGHT, 8)", "exact-formula"),
        "FORS_SIGNATURE_SIZE": rec("derived_size", str(fors_sig), "2240", "exact-integer", "16 * SPHX_FORS_COUNT * (SPHX_FORS_HEIGHT + 1)", "exact-formula"),
        "SPHX_SIGNATURE_SIZE": rec("derived_size", str(sphx_sig), "5776", "exact-integer", "16 + FORS_SIGNATURE_SIZE + HYPERTREE_SIGNATURE_SIZE", "exact-formula"),
        "SHRINCS_SL_SIGNATURE_SIZE": rec("derived_size", str(sl_sig), "5777", "exact-integer", "1 + SPHX_SIGNATURE_SIZE", "exact-formula"),
        "SPHX_TREE_INDEX_BITS": rec("derived_count", str(tree_idx_bits), "36", "exact-integer", "SPHX_XMSS_HEIGHT * (SPHX_LAYER_COUNT - 1)", "exact-formula"),
        "SPHX_DIGEST_TREE_INDEX_SIZE": rec("derived_size", str(tree_idx_size), "5", "exact-integer", "ceildiv(SPHX_TREE_INDEX_BITS, 8)", "exact-formula"),
        "SPHX_DIGEST_LEAF_INDEX_SIZE": rec("derived_size", str(leaf_idx_size), "2", "exact-integer", "ceildiv(SPHX_XMSS_HEIGHT, 8)", "exact-formula"),
        "SPHX_DIGEST_PREFIX_SIZE": rec("derived_size", str(digest_prefix), "24", "exact-integer", "FORS_DIGEST_SIZE + SPHX_DIGEST_TREE_INDEX_SIZE + SPHX_DIGEST_LEAF_INDEX_SIZE", "exact-formula"),
        # Verification compressions & C/B ratios
        "STATEFUL_VERIFY_COMPRESSIONS_MIN": rec("compression_count", str(sf_ver_min), "255", "exact-integer", "H_msg_sf(4) + H_grind(1) + WOTS+C_ver(240) + T_sf(9) + depth(1)", "instrumented-run", wl_sf_ver),
        "STATEFUL_VERIFY_COMPRESSIONS_MAX": rec("compression_count", str(sf_ver_max), "509", "exact-integer", "H_msg_sf(4) + H_grind(1) + WOTS+C_ver(240) + T_sf(9) + depth(255)", "instrumented-run", wl_sf_ver),
        "STATEFUL_VERIFY_COMPRESSIONS_PER_BYTE_MAX": rec("ratio", f"{sf_ver_cpb_max:.3f}", f"{sf_ver_cpb_max:.6f}", "round-3dp", "max_{d in 1..255} (254+d)/sf_sig_size(d) = 255/548", "instrumented-run", wl_sf_ver),
        "STATELESS_VERIFY_COMPRESSIONS_MIN": rec("compression_count", str(sl_ver_min), "467", "exact-integer", "H_msg_sl(4) + FORS(143) + 5*(WOTS_TW_min(45) + T_sl(10) + H(9))", "instrumented-run", wl_sl_ver),
        "STATELESS_VERIFY_COMPRESSIONS_MAX": rec("compression_count", str(sl_ver_max), "2792", "exact-integer", "H_msg_sl(4) + FORS(143) + 5*(WOTS_TW_max(510) + T_sl(10) + H(9))", "instrumented-run", wl_sl_ver),
        "STATELESS_VERIFY_COMPRESSIONS_PER_BYTE_MAX": rec("ratio", f"{sl_ver_cpb_max:.3f}", f"{sl_ver_cpb_max:.6f}", "round-3dp", "STATELESS_VERIFY_COMPRESSIONS_MAX / SHRINCS_SL_SIGNATURE_SIZE = 2792/5777", "instrumented-run", wl_sl_ver),
        # Key generation compressions
        "UXMSS_31_KEYGEN_COMPRESSIONS": rec("compression_count", str(sl_keygen_c + uxmss_kg_sf(31)), str(sl_keygen_c + uxmss_kg_sf(31)), "exact-integer", "SL_keygen(292351) + 32*521 + 31", "instrumented-run", wl_keygen),
        "UXMSS_255_KEYGEN_COMPRESSIONS": rec("compression_count", str(sl_keygen_c + uxmss_kg_sf(255)), str(sl_keygen_c + uxmss_kg_sf(255)), "exact-integer", "SL_keygen(292351) + 256*521 + 255", "instrumented-run", wl_keygen),
        "UXMSS_255_KEYGEN_COMPRESSIONS_STATEFUL_ONLY": rec("compression_count", str(uxmss_kg_sf(255)), str(uxmss_kg_sf(255)), "exact-integer", "256*521 + 255", "instrumented-run", wl_keygen),
        "BXMSS_5_KEYGEN_COMPRESSIONS": rec("compression_count", str(sl_keygen_c + bxmss_kg_sf(5)), str(sl_keygen_c + bxmss_kg_sf(5)), "exact-integer", "SL_keygen(292351) + 2^5*521 + (2^5 - 1)", "instrumented-run", wl_keygen),
        "BXMSS_8_KEYGEN_COMPRESSIONS": rec("compression_count", str(sl_keygen_c + bxmss_kg_sf(8)), str(sl_keygen_c + bxmss_kg_sf(8)), "exact-integer", "SL_keygen(292351) + 2^8*521 + (2^8 - 1)", "instrumented-run", wl_keygen),
        "BXMSS_10_KEYGEN_COMPRESSIONS": rec("compression_count", str(sl_keygen_c + bxmss_kg_sf(10)), str(sl_keygen_c + bxmss_kg_sf(10)), "exact-integer", "SL_keygen(292351) + 2^10*521 + (2^10 - 1)", "instrumented-run", wl_keygen),
        "BXMSS_12_KEYGEN_COMPRESSIONS": rec("compression_count", str(sl_keygen_c + bxmss_kg_sf(12)), str(sl_keygen_c + bxmss_kg_sf(12)), "exact-integer", "SL_keygen(292351) + 2^12*521 + (2^12 - 1)", "instrumented-run", wl_keygen),
        "BXMSS_16_KEYGEN_COMPRESSIONS": rec("compression_count", str(sl_keygen_c + bxmss_kg_sf(16)), str(sl_keygen_c + bxmss_kg_sf(16)), "exact-integer", "SL_keygen(292351) + 2^16*521 + (2^16 - 1) [source-derived recurrence estimate; BXMSS depth > 12 cap]", "formula-estimate-verified-by-bounded-run", wl_keygen),
        "BXMSS_20_KEYGEN_COMPRESSIONS": rec("compression_count", str(sl_keygen_c + bxmss_kg_sf(20)), str(sl_keygen_c + bxmss_kg_sf(20)), "exact-integer", "SL_keygen(292351) + 2^20*521 + (2^20 - 1) [source-derived recurrence estimate; BXMSS depth > 12 cap]", "formula-estimate-verified-by-bounded-run", wl_keygen),
        # Signing compressions (average)
        "STATELESS_SIGN_COMPRESSIONS_AVG": rec("compression_count", str(round(sl_sign_exact)), f"{sl_sign_exact:.6f}", "round-nearest-int", "PRF_msg_sl(3) + H_msg_sl(4) + FORS(245753) + 4*XMSS_full(292351) + top_XMSS_no_root(292064.877101)", "instrumented-run", wl_sl_sign),
        "UXMSS_31_SIGN_COMPRESSIONS_AVG": rec("compression_count", str(round(uxmss_sign_exact(31))), f"{uxmss_sign_exact(31):.6f}", "round-nearest-int", "3 + 4 + E[grind](65.675840) + 272 + 31*521 + 31*30/64", "instrumented-run", wl_sf_sign),
        "UXMSS_255_SIGN_COMPRESSIONS_AVG": rec("compression_count", str(round(uxmss_sign_exact(255))), f"{uxmss_sign_exact(255):.6f}", "round-nearest-int", "3 + 4 + E[grind](65.675840) + 272 + 255*521 + 255*254/512", "instrumented-run", wl_sf_sign),
        "BXMSS_5_SIGN_COMPRESSIONS_AVG": rec("compression_count", str(round(bxmss_sign_exact(5))), f"{bxmss_sign_exact(5):.6f}", "round-nearest-int", "3 + 4 + E[grind](65.675840) + 272 + (2^5-1)*521 + (2^5-1-5)", "instrumented-run", wl_sf_sign),
        "BXMSS_8_SIGN_COMPRESSIONS_AVG": rec("compression_count", str(round(bxmss_sign_exact(8))), f"{bxmss_sign_exact(8):.6f}", "round-nearest-int", "3 + 4 + E[grind](65.675840) + 272 + (2^8-1)*521 + (2^8-1-8)", "instrumented-run", wl_sf_sign),
        "BXMSS_10_SIGN_COMPRESSIONS_AVG": rec("compression_count", str(round(bxmss_sign_exact(10))), f"{bxmss_sign_exact(10):.6f}", "round-nearest-int", "3 + 4 + E[grind](65.675840) + 272 + (2^10-1)*521 + (2^10-1-10)", "instrumented-run", wl_sf_sign),
        "BXMSS_12_SIGN_COMPRESSIONS_AVG": rec("compression_count", str(round(bxmss_sign_exact(12))), f"{bxmss_sign_exact(12):.6f}", "round-nearest-int", "3 + 4 + E[grind](65.675840) + 272 + (2^12-1)*521 + (2^12-1-12)", "instrumented-run", wl_sf_sign),
        "BXMSS_16_SIGN_COMPRESSIONS_AVG": rec("compression_count", str(round(bxmss_sign_exact(16))), f"{bxmss_sign_exact(16):.6f}", "round-nearest-int", "3 + 4 + E[grind](65.675840) + 272 + (2^16-1)*521 + (2^16-1-16) [formula estimate; BXMSS depth > 12 cap]", "formula-estimate-verified-by-bounded-run", wl_sf_sign),
        "BXMSS_20_SIGN_COMPRESSIONS_AVG": rec("compression_count", str(round(bxmss_sign_exact(20))), f"{bxmss_sign_exact(20):.6f}", "round-nearest-int", "3 + 4 + E[grind](65.675840) + 272 + (2^20-1)*521 + (2^20-1-20) [formula estimate; BXMSS depth > 12 cap]", "formula-estimate-verified-by-bounded-run", wl_sf_sign),
        # Ratios, percentages, and logarithms
        "SLH_DSA_128S_SIZE_RATIO": rec("ratio", f"{(slh_128s_pk + slh_128s_sig)/(48 + sf_sig_min):.2f}", f"{(slh_128s_pk + slh_128s_sig)/(48 + sf_sig_min):.6f}", "round-2dp", "(32 + 7856) / (48 + 548) = 7888 / 596", "external-standard-ratio"),
        "ML_DSA_SIZE_RATIO": rec("ratio", f"{(mldsa_44_pk + mldsa_44_sig)/(48 + sf_sig_min):.2f}", f"{(mldsa_44_pk + mldsa_44_sig)/(48 + sf_sig_min):.6f}", "round-2dp", "(1312 + 2420) / (48 + 548) = 3732 / 596", "external-standard-ratio"),
        "SHRINCS_SL_SIGNATURE_SIZE_REDUCTION_PERCENT": rec("percentage", str(round((1 - sl_sig / slh_128s_sig) * 100)), f"{(1 - sl_sig / slh_128s_sig) * 100:.6f}", "round-nearest-int", "(1 - 5777 / 7856) * 100", "external-standard-ratio"),
        "SHRINCS_SL_SIGN_COMPRESSIONS_REDUCTION_PERCENT": rec("percentage", str(round((1 - sl_sign_exact / slh_128s_sign_exact) * 100)), f"{(1 - sl_sign_exact / slh_128s_sign_exact) * 100:.6f}", "round-nearest-int", "(1 - 1707228.877101 / 2218198.877101) * 100", "external-standard-ratio", wl_sl_sign),
        "SHRINCS_SL_VERIFY_COMPRESSIONS_REDUCTION_PERCENT": rec("percentage", str(round((1 - sl_ver_max / slh_128s_ver_max) * 100)), f"{(1 - sl_ver_max / slh_128s_ver_max) * 100:.6f}", "round-nearest-int", "(1 - 2792 / 3893) * 100", "external-standard-ratio", wl_sl_ver),
        "SHRINCS_SL_SIGNATURE_BUDGET_USED_200_YEARS_PERCENT": rec("percentage", f"{budget_200yr_pct:.2f}", f"{budget_200yr_pct:.6f}", "round-2dp", "(4_000_000 / 5777) * (200 * 365 * 24 * 6) / 2^40 * 100", "exact-formula"),
        "STATEFUL_WOTS_TW_SIZE_INCREASE_PERCENT": rec("percentage", str(round(wots_tw_inc_pct)), f"{wots_tw_inc_pct:.6f}", "round-nearest-int", "(560 - 514) / 548 * 100", "exact-formula"),
        "STATEFUL_SIG_SIZE_RATIO": rec("ratio", f"{sl_sig / sf_sig_min:.2f}", f"{sl_sig / sf_sig_min:.6f}", "round-2dp", "SHRINCS_SL_SIGNATURE_SIZE / SHRINCS_SF_SIGNATURE_SIZE_MIN = 5777 / 548", "exact-formula"),
        "STATEFUL_VERIFY_SPEED_RATIO": rec("ratio", f"{sl_ver_max / sf_ver_max:.2f}", f"{sl_ver_max / sf_ver_max:.6f}", "round-2dp", "STATELESS_VERIFY_COMPRESSIONS_MAX / STATEFUL_VERIFY_COMPRESSIONS_MAX = 2792 / 509", "exact-formula"),
        "WOTS_C_CONST_SUM_MESSAGES_LOG": rec("log2_bound", str(round(log2_const_sum_msgs)), f"{log2_const_sum_msgs:.6f}", "round-nearest-int", f"log2({const_sum_msgs})", "exact-dp"),
        "WOTS_C_GRIND_FAIL_PROBABILITY_LOG": rec("log2_bound", str(math.floor(log2_grind_fail)), f"{log2_grind_fail:.6f}", "floor-conservative-int", "-log2((1 - N_valid/2^128)^65536)", "exact-dp"),
    }


# ---------------------------------------------------------------------------
# Clean-room instrumented SHRINCS R4 engine (stdlib hashlib.sha256 only)
# ---------------------------------------------------------------------------
class Sha256Counter:
    def __init__(self) -> None:
        self.calls = 0
        self.uncached_blocks = 0
        self.cached_blocks = 0
        self.by_op: dict[str, list[int]] = {}

    def _rec(self, op: str, total_len: int, cached_prefix_blocks: int) -> None:
        u = sha256_blocks(total_len)
        c = u - cached_prefix_blocks
        self.calls += 1
        self.uncached_blocks += u
        self.cached_blocks += c
        d = self.by_op.get(op)
        if d is None:
            self.by_op[op] = [1, u, c]
        else:
            d[0] += 1
            d[1] += u
            d[2] += c

    def digest(self, op: str, data: bytes, cached_prefix_blocks: int = 0) -> bytes:
        self._rec(op, len(data), cached_prefix_blocks)
        return hashlib.sha256(data).digest()

    def digest_from_midstate(self, op: str, mid_hasher, tail: bytes, total_len: int) -> bytes:
        self._rec(op, total_len, 1)
        h = mid_hasher.copy()
        h.update(tail)
        return h.digest()

    def summary(self) -> dict:
        return {
            "raw_sha256_calls": self.calls,
            "uncached_compressions": self.uncached_blocks,
            "cached_compressions": self.cached_blocks,
            "by_op": {
                k: {"calls": v[0], "uncached": v[1], "cached": v[2]}
                for k, v in sorted(self.by_op.items())
            },
        }


def pack_adrs(h: int, idx: int, ty: int, w1: int = 0, w2: int = 0, w3: int = 0) -> bytes:
    return (
        h.to_bytes(1, "big")
        + idx.to_bytes(8, "big")
        + ty.to_bytes(1, "big")
        + w1.to_bytes(4, "big")
        + w2.to_bytes(4, "big")
        + w3.to_bytes(4, "big")
    )


def base_2b(x: bytes, b: int, out_len: int) -> list[int]:
    if b == 4:
        out = [0] * out_len
        for i in range(out_len):
            byte = x[i >> 1] if (i >> 1) < len(x) else 0
            out[i] = (byte >> 4) if (i & 1) == 0 else (byte & 0x0F)
        return out
    out = [0] * out_len
    j = 0
    bits = 0
    total = 0
    for i in range(out_len):
        while bits < b:
            total = (total << 8) + (x[j] if j < len(x) else 0)
            j += 1
            bits += 8
        bits -= b
        out[i] = total >> bits
        total &= (1 << bits) - 1
    return out


class CleanShrincs:
    """Clean-room R4 SHRINCS implementation with exact SHA-256 call/block instrumentation."""

    def __init__(self, pk_seed: bytes, ctr: Sha256Counter) -> None:
        self.pk_seed = pk_seed
        self.ctr = ctr
        self.mid = hashlib.sha256(pk_seed + b"\x00" * 48)

    def th(self, op: str, adrs: bytes, m: bytes) -> bytes:
        return self.ctr.digest_from_midstate(op, self.mid, adrs + m, 64 + len(adrs) + len(m))[:16]

    def h_grind(self, nh: int, ni: int, digest: bytes, counter: int, pad_len: int = 8) -> bytes:
        tail = (
            nh.to_bytes(1, "big")
            + ni.to_bytes(8, "big")
            + bytes([22])
            + digest
            + (b"\x00" * pad_len)
            + counter.to_bytes(2, "big")
        )
        return self.ctr.digest_from_midstate("H_grind", self.mid, tail, 64 + len(tail))[:16]

    def h_msg_sf(self, r: bytes, sf_root: bytes, lh: int, li: int, bound_msg: bytes) -> bytes:
        leaf = lh.to_bytes(1, "big") + li.to_bytes(8, "big")
        inner = self.ctr.digest("H_msg_sf_inner", r + self.pk_seed + sf_root + leaf + bound_msg, 0)
        return self.ctr.digest("H_msg_sf_outer", r + self.pk_seed + inner + leaf, 0)

    def h_msg_sl(self, r: bytes, sl_root: bytes, ctx_msg: bytes) -> bytes:
        inner = self.ctr.digest("H_msg_sl_inner", r + self.pk_seed + sl_root + ctx_msg, 0)
        return self.ctr.digest("H_msg_sl_outer", r + self.pk_seed + inner + b"\x00\x00\x00\x00", 0)

    def prf_msg_sf(self, sk_prf: bytes, lh: int, li: int, bound_msg: bytes) -> bytes:
        key = sk_prf + b"\xff" * 48
        ipad = bytes(b ^ 0x36 for b in key)
        opad = bytes(b ^ 0x5C for b in key)
        leaf = lh.to_bytes(1, "big") + li.to_bytes(8, "big")
        inner = self.ctr.digest("PRF_msg_sf_inner", ipad + self.pk_seed + leaf + bound_msg, 1)
        return self.ctr.digest("PRF_msg_sf_outer", opad + inner, 1)[:16]

    def prf_msg_sl(self, sk_prf: bytes, opt_rand: bytes, ctx_msg: bytes) -> bytes:
        key = sk_prf + b"\x00" * 48
        ipad = bytes(b ^ 0x36 for b in key)
        opad = bytes(b ^ 0x5C for b in key)
        inner = self.ctr.digest("PRF_msg_sl_inner", ipad + opt_rand + ctx_msg, 1)
        return self.ctr.digest("PRF_msg_sl_outer", opad + inner, 1)[:16]

    def wots_c_pk(self, sk_seed: bytes, nh: int, ni: int, shape: int, depth: int) -> bytes:
        w1 = (shape << 24) | (depth << 16)
        tips = bytearray()
        for i in range(32):
            node = self.th("PRF", pack_adrs(nh, ni, 21, w1, i, 0), sk_seed)
            for j in range(15):
                node = self.th("F", pack_adrs(nh, ni, 16, 0, i, j), node)
            tips += node
        return self.th("T_sf", pack_adrs(nh, ni, 17), bytes(tips))

    def wots_c_sign(self, digest: bytes, sk_seed: bytes, nh: int, ni: int, shape: int, depth: int) -> tuple[bytes, int]:
        for c in range(65536):
            h = self.h_grind(nh, ni, digest, c)
            idx = base_2b(h, 4, 32)
            if sum(idx) == 240:
                w1 = (shape << 24) | (depth << 16)
                out = bytearray(c.to_bytes(2, "big"))
                for i in range(32):
                    node = self.th("PRF", pack_adrs(nh, ni, 21, w1, i, 0), sk_seed)
                    for j in range(idx[i]):
                        node = self.th("F", pack_adrs(nh, ni, 16, 0, i, j), node)
                    out += node
                return bytes(out), c
        raise RuntimeError("grind exhausted")

    def wots_c_pk_from_sig(self, sig: bytes, digest: bytes, nh: int, ni: int) -> bytes | None:
        c = int.from_bytes(sig[:2], "big")
        h = self.h_grind(nh, ni, digest, c)
        idx = base_2b(h, 4, 32)
        if sum(idx) != 240:
            return None
        tips = bytearray()
        for i in range(32):
            node = sig[2 + i * 16 : 2 + (i + 1) * 16]
            for j in range(idx[i], 15):
                node = self.th("F", pack_adrs(nh, ni, 16, 0, i, j), node)
            tips += node
        return self.th("T_sf", pack_adrs(nh, ni, 17), bytes(tips))

    def fxmss_node(self, sk_seed: bytes, ni: int, nh: int, shape: int, depth: int) -> bytes:
        nd = 255 - nh
        if nd == depth or (shape == 0 and ni == 1):
            return self.wots_c_pk(sk_seed, nh, ni, shape, depth)
        l = self.fxmss_node(sk_seed, ni << 1, nh - 1, shape, depth)
        r = self.fxmss_node(sk_seed, (ni << 1) + 1, nh - 1, shape, depth)
        return self.th("H", pack_adrs(nh, ni, 18), l + r)

    def fxmss_sign(self, digest: bytes, sk_seed: bytes, li: int, lh: int, shape: int, depth: int) -> tuple[bytes, int]:
        ld = 255 - lh
        wsig, c = self.wots_c_sign(digest, sk_seed, lh, li, shape, depth)
        out = bytearray(wsig)
        for lvl in range(ld):
            out += self.fxmss_node(sk_seed, (li >> lvl) ^ 1, lh + lvl, shape, depth)
        return bytes(out), c

    def fxmss_pk_from_sig(self, li: int, lh: int, fsig: bytes, digest: bytes) -> bytes | None:
        ld = 255 - lh
        node = self.wots_c_pk_from_sig(fsig[:514], digest, lh, li)
        if node is None:
            return None
        for lvl in range(ld):
            anc = li >> lvl
            sib = fsig[514 + lvl * 16 : 514 + (lvl + 1) * 16]
            pair = (sib + node) if (anc & 1) else (node + sib)
            node = self.th("H", pack_adrs(lh + lvl + 1, anc >> 1, 18), pair)
        return node

    def wots_tw_indexes(self, msg16: bytes) -> list[int]:
        mi = base_2b(msg16, 4, 32)
        cs = 480 - sum(mi)
        return mi + [(cs >> 8) & 15, (cs >> 4) & 15, cs & 15]

    def wots_tw_pk(self, sk_seed: bytes, layer: int, ta: int, kp: int) -> bytes:
        tips = bytearray()
        for i in range(35):
            node = self.th("PRF", pack_adrs(layer, ta, 5, kp, i, 0), sk_seed)
            for j in range(15):
                node = self.th("F", pack_adrs(layer, ta, 0, kp, i, j), node)
            tips += node
        return self.th("T_sl", pack_adrs(layer, ta, 1, kp), bytes(tips))

    def wots_tw_sign(self, msg16: bytes, sk_seed: bytes, layer: int, ta: int, kp: int) -> tuple[bytes, int]:
        idxs = self.wots_tw_indexes(msg16)
        out = bytearray()
        for i in range(35):
            node = self.th("PRF", pack_adrs(layer, ta, 5, kp, i, 0), sk_seed)
            for j in range(idxs[i]):
                node = self.th("F", pack_adrs(layer, ta, 0, kp, i, j), node)
            out += node
        return bytes(out), sum(idxs)

    def wots_tw_pk_from_sig(self, sig: bytes, msg16: bytes, layer: int, ta: int, kp: int) -> tuple[bytes, int]:
        idxs = self.wots_tw_indexes(msg16)
        tips = bytearray()
        steps = 0
        for i in range(35):
            node = sig[i * 16 : (i + 1) * 16]
            for j in range(idxs[i], 15):
                node = self.th("F", pack_adrs(layer, ta, 0, kp, i, j), node)
                steps += 1
            tips += node
        return self.th("T_sl", pack_adrs(layer, ta, 1, kp), bytes(tips)), steps

    def xmss_node(self, sk_seed: bytes, ni: int, nh: int, layer: int, ta: int) -> bytes:
        if nh == 0:
            return self.wots_tw_pk(sk_seed, layer, ta, ni)
        l = self.xmss_node(sk_seed, ni << 1, nh - 1, layer, ta)
        r = self.xmss_node(sk_seed, (ni << 1) + 1, nh - 1, layer, ta)
        return self.th("H", pack_adrs(layer, ta, 2, 0, nh, ni), l + r)

    def xmss_sign(self, msg16: bytes, sk_seed: bytes, kp: int, layer: int, ta: int) -> tuple[bytes, int]:
        wsig, ssteps = self.wots_tw_sign(msg16, sk_seed, layer, ta, kp)
        out = bytearray(wsig)
        for j in range(9):
            out += self.xmss_node(sk_seed, (kp >> j) ^ 1, j, layer, ta)
        return bytes(out), ssteps

    def xmss_pk_from_sig(self, kp: int, xsig: bytes, msg16: bytes, layer: int, ta: int) -> tuple[bytes, int]:
        node, vsteps = self.wots_tw_pk_from_sig(xsig[:560], msg16, layer, ta, kp)
        for k in range(9):
            sib = xsig[560 + k * 16 : 560 + (k + 1) * 16]
            pair = (sib + node) if ((kp >> k) & 1) else (node + sib)
            node = self.th("H", pack_adrs(layer, ta, 2, 0, k + 1, kp >> (k + 1)), pair)
        return node, vsteps

    def fors_node(self, sk_seed: bytes, ni: int, nh: int, ta: int, kp: int) -> bytes:
        if nh == 0:
            pre = self.th("PRF", pack_adrs(0, ta, 6, kp, 0, ni), sk_seed)
            return self.th("F", pack_adrs(0, ta, 3, kp, 0, ni), pre)
        l = self.fors_node(sk_seed, ni << 1, nh - 1, ta, kp)
        r = self.fors_node(sk_seed, (ni << 1) + 1, nh - 1, ta, kp)
        return self.th("H", pack_adrs(0, ta, 3, kp, nh, ni), l + r)

    def fors_sign(self, fdigest: bytes, sk_seed: bytes, ta: int, kp: int) -> bytes:
        idxs = base_2b(fdigest, 13, 10)
        out = bytearray()
        for i in range(10):
            ti = i * 8192 + idxs[i]
            out += self.th("PRF", pack_adrs(0, ta, 6, kp, 0, ti), sk_seed)
            for j in range(13):
                out += self.fors_node(sk_seed, (ti >> j) ^ 1, j, ta, kp)
        return bytes(out)

    def fors_pk_from_sig(self, fsig: bytes, fdigest: bytes, ta: int, kp: int) -> bytes:
        idxs = base_2b(fdigest, 13, 10)
        tsize = 16 * 14
        roots = bytearray()
        for i in range(10):
            s = fsig[i * tsize : (i + 1) * tsize]
            ti = i * 8192 + idxs[i]
            node = self.th("F", pack_adrs(0, ta, 3, kp, 0, ti), s[:16])
            for j in range(13):
                sib = s[16 * (j + 1) : 16 * (j + 2)]
                pair = (sib + node) if ((ti >> j) & 1) else (node + sib)
                node = self.th("H", pack_adrs(0, ta, 3, kp, j + 1, ti >> (j + 1)), pair)
            roots += node
        return self.th("T_k", pack_adrs(0, ta, 4, kp), bytes(roots))


def sf_leaf_select(shape: int, depth: int, state_ctr: int) -> tuple[int, int]:
    if shape == 0:  # UXMSS
        if state_ctr < depth:
            return (1, 255 - (state_ctr + 1))
        if state_ctr == depth:
            return (0, 255 - depth)
        raise ValueError("exhausted")
    if state_ctr < (1 << depth):
        return (state_ctr, 255 - depth)
    raise ValueError("exhausted")


def build_impl_observations(name: str) -> dict:
    """Build strictly parsed pinned-source observations for one marker name."""
    def fmt_entry(table: dict, pin: str, blob_prefix: str, extra: dict | None = None) -> dict:
        if name in table:
            rel, ln, sym, expr, val = table[name]
            status = "defined" if sym == name else "renamed"
            d = {
                "status": status,
                "pin": pin,
                "path": rel,
                "blob": PINNED_BLOBS[f"{blob_prefix}/{rel}"],
                "line": ln,
                "symbol": sym,
                "raw_expr": expr,
                "parsed_value": val,
            }
            if extra:
                d.update(extra)
            return d
        d = {"status": "absent", "pin": pin}
        if extra:
            d.update(extra)
        return d

    ref_obs = fmt_entry(PARSED_REF_PY, "PIN-R4-bip", "bip")
    if ref_obs["status"] == "absent" and name in PARSED_REF_META:
        mpath, mln, msym = PARSED_REF_META[name]
        ref_obs["meta_model"] = {
            "pin": "PIN-R4-bip-impl",
            "path": mpath,
            "blob": PINNED_BLOBS[f"bip-impl/{mpath}"],
            "line": mln,
            "symbol": msym,
        }

    node_cpp_obs = fmt_entry(
        PARSED_NODE_CPP,
        "PIN-R4-net-node",
        "net-node",
        {"upstream_draft_commit": "f6ec72bce4835a4b881a759c464c34c1aeb6d7a8"},
    )
    if node_cpp_obs["status"] == "absent" and name == "SPHX_DIGEST_PREFIX_SIZE":
        node_cpp_obs["note"] = "no named constant; sum checked inline at src/crypto/shrincs.cpp:56"
    elif node_cpp_obs["status"] == "absent" and name in ("FXMSS_SIGNATURE_SIZE_MIN", "FXMSS_SIGNATURE_SIZE_MAX"):
        node_cpp_obs["note"] = "no named constant; expanded inline in static_assert at src/crypto/shrincs.cpp:54-55"

    node_py_obs = fmt_entry(PARSED_NODE_PY, "PIN-R4-net-node", "net-node")

    wallet_obs = fmt_entry(
        PARSED_WALLET_RS,
        "PIN-R4-net-wallet",
        "net-wallet",
        {"upstream_draft_commit": "ab78e53e09736576adc53a76a0e6aa0efbc8b6b7"},
    )

    clib_obs = fmt_entry(
        PARSED_LIBSHRINCS_C,
        "PIN-R4-libshrincs",
        "libshrincs",
        {"scope": "wots-c-only", "hgrind_branch_pin": "PIN-R4-libshrincs-hgrind"},
    )
    if clib_obs["status"] == "absent":
        clib_obs["note"] = "WOTS+C-only C library; symbol not defined in main or hgrind-padding"
    else:
        clib_obs["hgrind_branch_parity"] = "identical-value-and-line"

    return {
        "reference_impl_py": ref_obs,
        "node_cpp": node_cpp_obs,
        "node_test_py": node_py_obs,
        "wallet_rust": wallet_obs,
        "libshrincs_c": clib_obs,
    }


def generate_vectors(run_full_workloads: bool = True) -> list[dict]:
    calc = compute_all_constants()
    rows: list[dict] = []

    # -----------------------------------------------------------------------
    # Part A: All 78 CONST START / CONST END marker rows (66 distinct names)
    # -----------------------------------------------------------------------
    total_occ: dict[str, int] = {}
    for _, _, name, _ in PINNED_BIP_MARKERS:
        total_occ[name] = total_occ.get(name, 0) + 1
    seen_occ: dict[str, int] = {}

    for idx, (bip_line, src_line, name, printed) in enumerate(PINNED_BIP_MARKERS, 1):
        seen_occ[name] = seen_occ.get(name, 0) + 1
        occ = seen_occ[name]
        cinfo = calc[name]
        obs = build_impl_observations(name)

        # Verify every defined implementation agrees numerically with calculated value
        impl_mismatches = []
        for k, entry in obs.items():
            if entry["status"] in ("defined", "renamed"):
                if str(entry["parsed_value"]) != cinfo["calculated_value"]:
                    impl_mismatches.append(k)
        formula_matches = printed == cinfo["calculated_value"]
        assert formula_matches, f"Formula mismatch on {name}: printed={printed} calc={cinfo['calculated_value']}"
        assert not impl_mismatches, f"Impl mismatch on {name}: {impl_mismatches}"

        inp = {
            "marker_index": idx,
            "marker_name": name,
            "occurrence": occ,
            "total_occurrences": total_occ[name],
            "bip_pin": "PIN-R4-bip",
            "bip_path": "bip-XXXX.md",
            "bip_blob": PINNED_BLOBS["bip/bip-XXXX.md"],
            "bip_line": bip_line,
            "bip_src_pin": "PIN-R4-bip-src",
            "bip_src_path": "SHRINCS.md",
            "bip_src_blob": PINNED_BLOBS["bip-src/SHRINCS.md"],
            "bip_src_line": src_line,
            "quantity_kind": cinfo["quantity_kind"],
        }
        if "workload_assumptions" in cinfo:
            inp["workload_assumptions"] = cinfo["workload_assumptions"]

        exp = {
            "printed_value": printed,
            "calculated_value": cinfo["calculated_value"],
            "exact_value_str": cinfo["exact_value_str"],
            "rounding_rule": cinfo["rounding_rule"],
            "formula": cinfo["formula"],
            "formula_matches_printed": formula_matches,
            "bip_src_matches_bip": True,
            "impl_mismatches": impl_mismatches,
            "evidence_basis": cinfo["evidence_basis"],
        }

        rows.append(
            {
                "format": VECTOR_FORMAT,
                "id": f"{TVS_ID}/m{idx:03d}-{name}" + (f"-occ{occ}" if total_occ[name] > 1 else ""),
                "op": "bip_const_marker",
                "class": cinfo["quantity_kind"],
                "input": inp,
                "expected": exp,
                "observations": obs,
            }
        )

    # -----------------------------------------------------------------------
    # Part B: 18 bounded clean-room instrumented SHA-256 workload runs
    # -----------------------------------------------------------------------
    seed = hashlib.sha256(b"TVS-000070-seed-part1").digest() + hashlib.sha256(b"TVS-000070-seed-part2").digest()[:16]
    sk_seed, sk_prf, pk_seed = seed[:16], seed[16:32], seed[32:48]
    msg32 = hashlib.sha256(b"TVS-000070-32byte-message").digest()
    ctx0 = b""

    # w007: SL top-layer XMSS keygen (needed as sl_root for all composite runs)
    c_sl_kg = Sha256Counter()
    sl_root = CleanShrincs(pk_seed, c_sl_kg).xmss_node(sk_seed, 0, 9, 4, 0)
    assert c_sl_kg.cached_blocks == 292351

    def run_sf_keygen(shape: int, depth: int) -> tuple[bytes, Sha256Counter]:
        c = Sha256Counter()
        root = CleanShrincs(pk_seed, c).fxmss_node(sk_seed, 0, 255, shape, depth)
        return root, c

    def run_sf_sign_verify(shape: int, depth: int, sf_root: bytes, ctr_idx: int, message: bytes = msg32, ctx: bytes = ctx0):
        li, lh = sf_leaf_select(shape, depth, ctr_idx)
        ld = 255 - lh
        bound = bytes([0, len(ctx)]) + ctx + sl_root + message
        c_s = Sha256Counter()
        eng_s = CleanShrincs(pk_seed, c_s)
        R = eng_s.prf_msg_sf(sk_prf, lh, li, bound)
        dig = eng_s.h_msg_sf(R, sf_root, lh, li, bound)
        fsig, grind_c = eng_s.fxmss_sign(dig, sk_seed, li, lh, shape, depth)
        li_bytes = li.to_bytes(ceildiv(min(ld, 64), 8), "big")
        full_sig = bytes([lh]) + R + li_bytes + fsig

        c_v = Sha256Counter()
        eng_v = CleanShrincs(pk_seed, c_v)
        dig_v = eng_v.h_msg_sf(R, sf_root, lh, li, bound)
        rec_root = eng_v.fxmss_pk_from_sig(li, lh, fsig, dig_v)
        assert rec_root == sf_root
        return full_sig, grind_c, c_s, c_v

    # Prepare UXMSS-1, UXMSS-31, UXMSS-255, BXMSS-5, BXMSS-8, (and BXMSS-10, BXMSS-12 if run_full_workloads)
    sf_u1, _ = run_sf_keygen(0, 1)
    sf_u31, c_kg_u31 = run_sf_keygen(0, 31)
    sf_u255, c_kg_u255 = run_sf_keygen(0, 255)
    sf_b5, c_kg_b5 = run_sf_keygen(1, 5)
    sf_b8, c_kg_b8 = run_sf_keygen(1, 8)
    sf_b10, c_kg_b10 = run_sf_keygen(1, 10)
    sf_b12, c_kg_b12 = run_sf_keygen(1, 12)

    # w001: Stateful verify min (depth 1, 548B)
    sig_u1, gc_u1, _, c_ver_d1 = run_sf_sign_verify(0, 1, sf_u1, 0)
    assert len(sig_u1) == 548 and c_ver_d1.cached_blocks == 255
    rows.append({
        "format": VECTOR_FORMAT,
        "id": f"{TVS_ID}/w001-sf-verify-min-d1",
        "op": "sha256_workload_measure",
        "class": "instrumented-verify",
        "input": {
            "operation": "shrincs_verify_stateful",
            "tree": "UXMSS-1",
            "leaf_depth": 1,
            "state_ctr": 0,
            "message_bytes": 32,
            "context_bytes": 0,
            "seed_sha256": hashlib.sha256(seed).hexdigest(),
            "message_sha256": hashlib.sha256(msg32).hexdigest(),
            "cached_prefixes": ["pk_seed||zeros(48)"],
        },
        "expected": {
            "verified": True,
            "signature_bytes": len(sig_u1),
            "bip_marker": "STATEFUL_VERIFY_COMPRESSIONS_MIN",
            "bip_value": 255,
            "evidence_basis": "instrumented-run",
            "trace": c_ver_d1.summary(),
            "compressions_per_byte": round(c_ver_d1.cached_blocks / len(sig_u1), 6),
        },
    })

    # w002: Stateful verify UXMSS-31 leaf 30 (depth 31, 1029B)
    sig_u31_30, _, _, c_ver_d31 = run_sf_sign_verify(0, 31, sf_u31, 30)
    assert len(sig_u31_30) == 1 + 16 + 4 + 2 + 512 + 31 * 16 == 1031
    assert c_ver_d31.cached_blocks == 254 + 31 == 285
    rows.append({
        "format": VECTOR_FORMAT,
        "id": f"{TVS_ID}/w002-sf-verify-uxmss31-d31",
        "op": "sha256_workload_measure",
        "class": "instrumented-verify",
        "input": {
            "operation": "shrincs_verify_stateful",
            "tree": "UXMSS-31",
            "leaf_depth": 31,
            "state_ctr": 30,
            "message_bytes": 32,
            "context_bytes": 0,
            "cached_prefixes": ["pk_seed||zeros(48)"],
        },
        "expected": {
            "verified": True,
            "signature_bytes": len(sig_u31_30),
            "formula_expected_cached": 285,
            "evidence_basis": "instrumented-run",
            "trace": c_ver_d31.summary(),
        },
    })

    # w003: Stateful verify max (depth 255, 4619B)
    sig_u255_max, _, _, c_ver_d255 = run_sf_sign_verify(0, 255, sf_u255, 254)
    assert len(sig_u255_max) == 4619 and c_ver_d255.cached_blocks == 509
    rows.append({
        "format": VECTOR_FORMAT,
        "id": f"{TVS_ID}/w003-sf-verify-max-d255",
        "op": "sha256_workload_measure",
        "class": "instrumented-verify",
        "input": {
            "operation": "shrincs_verify_stateful",
            "tree": "UXMSS-255",
            "leaf_depth": 255,
            "state_ctr": 254,
            "message_bytes": 32,
            "context_bytes": 0,
            "cached_prefixes": ["pk_seed||zeros(48)"],
        },
        "expected": {
            "verified": True,
            "signature_bytes": len(sig_u255_max),
            "bip_marker": "STATEFUL_VERIFY_COMPRESSIONS_MAX",
            "bip_value": 509,
            "evidence_basis": "instrumented-run",
            "trace": c_ver_d255.summary(),
        },
    })

    # Real stateless sign (captures both BIP-optimal and raw impl/shrincs.py accounting)
    c_sl_sign = Sha256Counter()
    eng_sls = CleanShrincs(pk_seed, c_sl_sign)
    ctx_msg_sl = bytes([0, 0]) + sf_b5 + msg32
    R_sl = eng_sls.prf_msg_sl(sk_prf, pk_seed, ctx_msg_sl)
    dig_sl = eng_sls.h_msg_sl(R_sl, sl_root, ctx_msg_sl)
    fdig_sl = dig_sl[:17]
    tidx_sl = int.from_bytes(dig_sl[17:22], "big") % (1 << 36)
    lidx_sl = int.from_bytes(dig_sl[22:24], "big") % 512
    fsig_sl = eng_sls.fors_sign(fdig_sl, sk_seed, tidx_sl, lidx_sl)
    fpk_sl = eng_sls.fors_pk_from_sig(fsig_sl, fdig_sl, tidx_sl, lidx_sl)
    cur_sl = fpk_sl
    ht_sl = bytearray()
    layer_sign_steps = []
    for layer in range(5):
        lsig, ssteps = eng_sls.xmss_sign(cur_sl, sk_seed, lidx_sl, layer, tidx_sl)
        layer_sign_steps.append(ssteps)
        ht_sl += lsig
        if layer < 4:
            cur_sl, _ = eng_sls.xmss_pk_from_sig(lidx_sl, lsig, cur_sl, layer, tidx_sl)
        else:
            opt_sl_sign_trace = c_sl_sign.summary()
            cur_sl, top_vsteps = eng_sls.xmss_pk_from_sig(lidx_sl, lsig, cur_sl, layer, tidx_sl)
            assert cur_sl == sl_root
            ref_sl_sign_trace = c_sl_sign.summary()
        lidx_sl = tidx_sl % 512
        tidx_sl >>= 9
    sl_sig_bytes = bytes([255]) + R_sl + fsig_sl + bytes(ht_sl)
    assert len(sl_sig_bytes) == 5777

    # w004: Real stateless verify
    c_sl_ver = Sha256Counter()
    eng_slv = CleanShrincs(pk_seed, c_sl_ver)
    dig_v = eng_slv.h_msg_sl(sl_sig_bytes[1:17], sl_root, ctx_msg_sl)
    tidx_v = int.from_bytes(dig_v[17:22], "big") % (1 << 36)
    lidx_v = int.from_bytes(dig_v[22:24], "big") % 512
    cur_v = eng_slv.fors_pk_from_sig(sl_sig_bytes[17 : 17 + 2240], dig_v[:17], tidx_v, lidx_v)
    layer_ver_steps = []
    for layer in range(5):
        off = 17 + 2240 + layer * 704
        cur_v, vs = eng_slv.xmss_pk_from_sig(lidx_v, sl_sig_bytes[off : off + 704], cur_v, layer, tidx_v)
        layer_ver_steps.append(vs)
        lidx_v = tidx_v % 512
        tidx_v >>= 9
    assert cur_v == sl_root and 467 <= c_sl_ver.cached_blocks <= 2792
    rows.append({
        "format": VECTOR_FORMAT,
        "id": f"{TVS_ID}/w004-sl-verify-real-sig",
        "op": "sha256_workload_measure",
        "class": "instrumented-verify",
        "input": {
            "operation": "shrincs_verify_stateless",
            "message_bytes": 32,
            "context_bytes": 0,
            "cached_prefixes": ["pk_seed||zeros(48)"],
        },
        "expected": {
            "verified": True,
            "signature_bytes": len(sl_sig_bytes),
            "layer_wots_tw_verify_steps": layer_ver_steps,
            "within_bip_bounds": [467, 2792],
            "evidence_basis": "instrumented-run",
            "trace": c_sl_ver.summary(),
        },
    })

    # w005 & w006: Extremal WOTS-TW verify (all-0xFF -> 45 steps -> 467; all-0x00 -> 510 steps -> 2792)
    for wid, label, msg16_hex, exp_steps, exp_total, marker in [
        ("w005-sl-verify-extremal-min", "all-0xFF", "ff" * 16, 45, 467, "STATELESS_VERIFY_COMPRESSIONS_MIN"),
        ("w006-sl-verify-extremal-max", "all-0x00", "00" * 16, 510, 2792, "STATELESS_VERIFY_COMPRESSIONS_MAX"),
    ]:
        c_ex = Sha256Counter()
        eng_ex = CleanShrincs(pk_seed, c_ex)
        m16 = bytes.fromhex(msg16_hex)
        # Measure single-layer WOTS-TW verify (chain steps + T_sl) on extremal 16B message
        dummy_sig = b"\x11" * 560
        _, got_steps = eng_ex.wots_tw_pk_from_sig(dummy_sig, m16, 0, 0, 0)
        assert got_steps == exp_steps and c_ex.cached_blocks == exp_steps + 10
        full_sl_ext = 4 + 143 + 5 * (c_ex.cached_blocks + 9)
        assert full_sl_ext == exp_total
        rows.append({
            "format": VECTOR_FORMAT,
            "id": f"{TVS_ID}/{wid}",
            "op": "sha256_workload_measure",
            "class": "instrumented-verify-extremal",
            "input": {
                "operation": "wots_tw_pubkey_from_sig_extremal",
                "extremal_case": label,
                "layer_msg16_hex": msg16_hex,
                "cached_prefixes": ["pk_seed||zeros(48)"],
            },
            "expected": {
                "single_layer_chain_steps": got_steps,
                "single_layer_wots_tw_cached": c_ex.cached_blocks,
                "full_5layer_stateless_verify_cached": full_sl_ext,
                "bip_marker": marker,
                "bip_value": exp_total,
                "evidence_basis": "instrumented-run",
                "single_layer_trace": c_ex.summary(),
            },
        })

    # w007..w013: Keygen instrumented runs (SL top XMSS, UXMSS-31, UXMSS-255, BXMSS-5/8/10/12)
    rows.append({
        "format": VECTOR_FORMAT,
        "id": f"{TVS_ID}/w007-keygen-sl-top-xmss",
        "op": "sha256_workload_measure",
        "class": "instrumented-keygen",
        "input": {"operation": "slh_dsa_keygen_top_xmss", "xmss_height": 9, "leaves": 512, "cached_prefixes": ["pk_seed||zeros(48)"]},
        "expected": {"sl_root_hex": sl_root.hex(), "evidence_basis": "instrumented-run", "trace": c_sl_kg.summary()},
    })

    for wid, tree_lbl, sf_c, sf_root_b, marker, bip_val, sf_only_marker in [
        ("w008-keygen-uxmss31", "UXMSS-31", c_kg_u31, sf_u31, "UXMSS_31_KEYGEN_COMPRESSIONS", 309054, None),
        ("w009-keygen-uxmss255", "UXMSS-255", c_kg_u255, sf_u255, "UXMSS_255_KEYGEN_COMPRESSIONS", 425982, "UXMSS_255_KEYGEN_COMPRESSIONS_STATEFUL_ONLY"),
        ("w010-keygen-bxmss5", "BXMSS-5", c_kg_b5, sf_b5, "BXMSS_5_KEYGEN_COMPRESSIONS", 309054, None),
        ("w011-keygen-bxmss8", "BXMSS-8", c_kg_b8, sf_b8, "BXMSS_8_KEYGEN_COMPRESSIONS", 425982, None),
        ("w012-keygen-bxmss10", "BXMSS-10", c_kg_b10, sf_b10, "BXMSS_10_KEYGEN_COMPRESSIONS", 826878, None),
        ("w013-keygen-bxmss12", "BXMSS-12", c_kg_b12, sf_b12, "BXMSS_12_KEYGEN_COMPRESSIONS", 2430462, None),
    ]:
        tot_cached = c_sl_kg.cached_blocks + sf_c.cached_blocks
        tot_uncached = c_sl_kg.uncached_blocks + sf_c.uncached_blocks
        tot_calls = c_sl_kg.calls + sf_c.calls
        assert tot_cached == bip_val
        exp_kg = {
            "sf_root_hex": sf_root_b.hex(),
            "stateful_only_cached": sf_c.cached_blocks,
            "total_cached_with_sl": tot_cached,
            "total_uncached_with_sl": tot_uncached,
            "total_raw_sha256_calls": tot_calls,
            "bip_marker": marker,
            "bip_value": bip_val,
            "evidence_basis": "instrumented-run",
            "stateful_trace": sf_c.summary(),
        }
        if sf_only_marker:
            exp_kg["stateful_only_bip_marker"] = sf_only_marker
            exp_kg["stateful_only_bip_value"] = 133631
            assert sf_c.cached_blocks == 133631
        rows.append({
            "format": VECTOR_FORMAT,
            "id": f"{TVS_ID}/{wid}",
            "op": "sha256_workload_measure",
            "class": "instrumented-keygen",
            "input": {"operation": "shrincs_keygen", "tree": tree_lbl, "cached_prefixes": ["pk_seed||zeros(48)"]},
            "expected": exp_kg,
        })

    # w014: UXMSS-31 sign across ALL 32 leaves
    u31_non_grind = []
    u31_grinds = []
    u31_totals = []
    for ctr_i in range(32):
        _, gc, c_s, _ = run_sf_sign_verify(0, 31, sf_u31, ctr_i)
        g_tries = gc + 1
        assert c_s.by_op["H_grind"][0] == g_tries
        u31_grinds.append(g_tries)
        u31_non_grind.append(c_s.cached_blocks - g_tries)
        u31_totals.append(c_s.cached_blocks)
    mean_non_grind_u31 = sum(u31_non_grind) / 32
    assert abs(mean_non_grind_u31 - (279 + 31 * 521 + 31 * 30 / 64)) < 1e-9
    rows.append({
        "format": VECTOR_FORMAT,
        "id": f"{TVS_ID}/w014-sign-uxmss31-all32",
        "op": "sha256_workload_measure",
        "class": "instrumented-sign",
        "input": {
            "operation": "shrincs_sign_stateful_all_leaves",
            "tree": "UXMSS-31",
            "leaves_measured": 32,
            "message_bytes": 32,
            "context_bytes": 0,
            "cached_prefixes": ["pk_seed||zeros(48)", "hmac_ipad", "hmac_opad"],
        },
        "expected": {
            "bip_marker": "UXMSS_31_SIGN_COMPRESSIONS_AVG",
            "bip_value": 16510,
            "exact_mean_non_grind_cached": mean_non_grind_u31,
            "exact_dp_expected_grind_tries": round(float(1 / Fraction(5181241160064611531897369560287267312, 2**128)), 6),
            "measured_mean_grind_tries_32leaves": round(sum(u31_grinds) / 32, 6),
            "measured_mean_total_cached_32leaves": round(sum(u31_totals) / 32, 6),
            "per_leaf_non_grind_min_max": [min(u31_non_grind), max(u31_non_grind)],
            "evidence_basis": "instrumented-run",
        },
    })

    # w015: UXMSS-255 boundary leaves (ctr=0, 127, 254, 255)
    u255_samples = []
    for ctr_i in (0, 127, 254, 255):
        _, gc, c_s, _ = run_sf_sign_verify(0, 255, sf_u255, ctr_i)
        g_tries = gc + 1
        exp_ng = 279 + 255 * 521 + ((254 - ctr_i) if ctr_i < 255 else 0)
        assert c_s.cached_blocks - g_tries == exp_ng
        u255_samples.append({
            "state_ctr": ctr_i,
            "non_grind_cached": c_s.cached_blocks - g_tries,
            "observed_grind_tries": g_tries,
            "total_cached": c_s.cached_blocks,
            "total_uncached": c_s.uncached_blocks,
            "raw_calls": c_s.calls,
        })
    rows.append({
        "format": VECTOR_FORMAT,
        "id": f"{TVS_ID}/w015-sign-uxmss255-boundary",
        "op": "sha256_workload_measure",
        "class": "instrumented-sign",
        "input": {
            "operation": "shrincs_sign_stateful_boundary_leaves",
            "tree": "UXMSS-255",
            "state_ctrs": [0, 127, 254, 255],
            "message_bytes": 32,
            "context_bytes": 0,
            "cached_prefixes": ["pk_seed||zeros(48)", "hmac_ipad", "hmac_opad"],
        },
        "expected": {
            "bip_marker": "UXMSS_255_SIGN_COMPRESSIONS_AVG",
            "bip_value": 133326,
            "boundary_measurements": u255_samples,
            "exact_all256_mean_non_grind_cached": 279 + 255 * 521 + 255 * 254 / 512,
            "evidence_basis": "instrumented-run",
        },
    })

    # w016: BXMSS-5, 8, 10, 12 real signing (obeying depth <= 12 cap)
    bx_samples = []
    for d, sf_r, bip_v in [(5, sf_b5, 16522), (8, sf_b8, 133447), (10, sf_b10, 534341), (12, sf_b12, 2137923)]:
        _, gc, c_s, _ = run_sf_sign_verify(1, d, sf_r, 0)
        g_tries = gc + 1
        exp_ng = 279 + ((1 << d) - 1) * 521 + ((1 << d) - 1 - d)
        assert c_s.cached_blocks - g_tries == exp_ng
        bx_samples.append({
            "tree": f"BXMSS-{d}",
            "bip_avg": bip_v,
            "non_grind_cached": c_s.cached_blocks - g_tries,
            "observed_grind_tries": g_tries,
            "total_cached": c_s.cached_blocks,
            "total_uncached": c_s.uncached_blocks,
            "raw_calls": c_s.calls,
        })
    rows.append({
        "format": VECTOR_FORMAT,
        "id": f"{TVS_ID}/w016-sign-bxmss5-8-10-12",
        "op": "sha256_workload_measure",
        "class": "instrumented-sign",
        "input": {
            "operation": "shrincs_sign_stateful_bxmss_bounded",
            "trees": ["BXMSS-5", "BXMSS-8", "BXMSS-10", "BXMSS-12"],
            "state_ctr": 0,
            "message_bytes": 32,
            "context_bytes": 0,
            "cached_prefixes": ["pk_seed||zeros(48)", "hmac_ipad", "hmac_opad"],
        },
        "expected": {
            "measurements": bx_samples,
            "evidence_basis": "instrumented-run",
        },
    })

    # w017: Stateless sign (real instrumented run separating BIP optimal vs raw impl/shrincs.py)
    rows.append({
        "format": VECTOR_FORMAT,
        "id": f"{TVS_ID}/w017-sign-stateless-real",
        "op": "sha256_workload_measure",
        "class": "instrumented-sign",
        "input": {
            "operation": "shrincs_sign_stateless",
            "message_bytes": 32,
            "context_bytes": 0,
            "cached_prefixes": ["pk_seed||zeros(48)", "hmac_ipad", "hmac_opad"],
        },
        "expected": {
            "bip_marker": "STATELESS_SIGN_COMPRESSIONS_AVG",
            "bip_value": 1707229,
            "bip_exact_avg": 1707228.877101,
            "layer_wots_tw_sign_steps": layer_sign_steps,
            "top_layer_verify_steps_omitted_in_bip": top_vsteps,
            "bip_optimal_trace": opt_sl_sign_trace,
            "raw_reference_impl_trace_with_top_layer_verify": ref_sl_sign_trace,
            "raw_reference_extra_cached_blocks": ref_sl_sign_trace["cached_compressions"] - opt_sl_sign_trace["cached_compressions"],
            "evidence_basis": "instrumented-run",
        },
    })

    # w018: BXMSS-16 & BXMSS-20 verify-only structural checks (depth > 12 cap obeyed!)
    bx_deep = []
    for d, kg_est, sign_est in [(16, 34502142, 34209599), (20, 547649022, 547356475)]:
        lh = 255 - d
        li = 0
        # Build a valid WOTS+C leaf at (lh, li) and synthetic auth path of length d to instrument verify ONLY
        c_tmp = Sha256Counter()
        eng_tmp = CleanShrincs(pk_seed, c_tmp)
        leaf_pk = eng_tmp.wots_c_pk(sk_seed, lh, li, 1, d)
        auth = b"\x22" * (16 * d)
        # Recompute root for this synthetic single-leaf auth path so verify returns True
        node = leaf_pk
        for lvl in range(d):
            sib = auth[lvl * 16 : (lvl + 1) * 16]
            node = eng_tmp.th("H", pack_adrs(lh + lvl + 1, 0, 18), node + sib)
        syn_sf_root = node
        bound = bytes([0, 0]) + sl_root + msg32
        R_d = eng_tmp.prf_msg_sf(sk_prf, lh, li, bound)
        dig_d = eng_tmp.h_msg_sf(R_d, syn_sf_root, lh, li, bound)
        wsig_d, _ = eng_tmp.wots_c_sign(dig_d, sk_seed, lh, li, 1, d)
        li_bytes = li.to_bytes(ceildiv(d, 8), "big")
        full_sig_d = bytes([lh]) + R_d + li_bytes + wsig_d + auth

        c_vd = Sha256Counter()
        eng_vd = CleanShrincs(pk_seed, c_vd)
        dig_vd = eng_vd.h_msg_sf(R_d, syn_sf_root, lh, li, bound)
        rec_d = eng_vd.fxmss_pk_from_sig(li, lh, wsig_d + auth, dig_vd)
        assert rec_d == syn_sf_root and c_vd.cached_blocks == 254 + d
        bx_deep.append({
            "tree": f"BXMSS-{d}",
            "verify_only_measured": True,
            "verified": True,
            "signature_bytes": len(full_sig_d),
            "verify_trace": c_vd.summary(),
            "keygen_compressions_estimate": kg_est,
            "sign_compressions_avg_estimate": sign_est,
            "keygen_sign_evidence_basis": "formula-estimate-verified-by-bounded-run",
        })
    rows.append({
        "format": VECTOR_FORMAT,
        "id": f"{TVS_ID}/w018-verify-bxmss16-20-structural",
        "op": "sha256_workload_measure",
        "class": "instrumented-verify-deep-shape",
        "input": {
            "operation": "shrincs_verify_bxmss_deep_only",
            "trees": ["BXMSS-16", "BXMSS-20"],
            "note": "BXMSS keygen/sign vectors capped at depth <= 12 per crosstest-vectors template; deeper shapes verified statically + verify-only",
            "message_bytes": 32,
            "context_bytes": 0,
            "cached_prefixes": ["pk_seed||zeros(48)"],
        },
        "expected": {
            "deep_shapes": bx_deep,
            "evidence_basis": "instrumented-verify-plus-formula-estimate",
        },
    })

    # -----------------------------------------------------------------------
    # Part C: 6 negative / falsification control vectors (V-neg)
    # -----------------------------------------------------------------------
    # n001: Uncached pk_seed||zeros(48) does NOT match BIP cached verify count (498 != 255)
    assert c_ver_d1.uncached_blocks == 498
    rows.append({
        "format": VECTOR_FORMAT,
        "id": f"{TVS_ID}/n001-uncached-pkseed-mismatch",
        "op": "workload_negative_control",
        "class": "negative-control",
        "negative": True,
        "input": {"operation": "shrincs_verify_stateful_uncached", "tree": "UXMSS-1", "leaf_depth": 1, "cached_prefixes": []},
        "expected": {
            "valid": False,
            "reason": "Raw uncached reference SHA-256 compresses pk_seed||zeros(48) on every tweakable hash (+243 blocks across 240 F + 1 H + 1 H_grind + 1 T_sf: 498 vs BIP cached 255)",
            "bip_cached_value": 255,
            "observed_uncached_compressions": c_ver_d1.uncached_blocks,
        },
    })

    # n002: Non-empty 16-byte context shifts H_msg_sf inner from 2 to 3 blocks (256 != 255)
    _, _, _, c_ver_ctx16 = run_sf_sign_verify(0, 1, sf_u1, 0, msg32, b"A" * 16)
    assert c_ver_ctx16.cached_blocks == 256
    rows.append({
        "format": VECTOR_FORMAT,
        "id": f"{TVS_ID}/n002-nonempty-ctx-shift",
        "op": "workload_negative_control",
        "class": "negative-control",
        "negative": True,
        "input": {"operation": "shrincs_verify_stateful", "tree": "UXMSS-1", "leaf_depth": 1, "message_bytes": 32, "context_bytes": 16},
        "expected": {
            "valid": False,
            "reason": "16-byte context increases H_msg_sf inner preimage from 107B (2 blocks) to 123B (3 blocks), yielding 256 != 255",
            "bip_empty_ctx_value": 255,
            "observed_cached_compressions": c_ver_ctx16.cached_blocks,
        },
    })

    # n003: 128-byte message shifts stateless PRF_msg_sl (+1) and H_msg_sl (+2)
    c_m128 = Sha256Counter()
    eng_m128 = CleanShrincs(pk_seed, c_m128)
    ctx_m128 = bytes([0, 0]) + sf_b5 + (b"M" * 128)
    r_m128 = eng_m128.prf_msg_sl(sk_prf, pk_seed, ctx_m128)
    eng_m128.h_msg_sl(r_m128, sl_root, ctx_m128)
    assert c_m128.cached_blocks == 10  # PRF_msg_sl(4) + H_msg_sl(6) vs 3 + 4 = 7
    rows.append({
        "format": VECTOR_FORMAT,
        "id": f"{TVS_ID}/n003-long-msg-128b-shift",
        "op": "workload_negative_control",
        "class": "negative-control",
        "negative": True,
        "input": {"operation": "stateless_msg_hashing", "message_bytes": 128, "context_bytes": 0},
        "expected": {
            "valid": False,
            "reason": "128-byte message adds +1 inner block to PRF_msg_sl (4 vs 3; 162B tail -> 3 inner blocks) and +2 inner blocks to H_msg_sl (6 vs 4; 194B inner -> 4 blocks)",
            "bip_32b_msg_cached": 7,
            "observed_128b_msg_cached": c_m128.cached_blocks,
            "trace": c_m128.summary(),
        },
    })

    # n004: Raw impl/shrincs.py:1159 redundant top-layer xmss_pubkey_from_sig exceeds BIP average
    rows.append({
        "format": VECTOR_FORMAT,
        "id": f"{TVS_ID}/n004-ref-hypertree-top-layer-redundant",
        "op": "workload_negative_control",
        "class": "negative-control",
        "negative": True,
        "input": {
            "operation": "hypertree_sign_raw_reference",
            "pin": "PIN-R4-bip-impl",
            "path": "impl/shrincs.py",
            "line": 1159,
        },
        "expected": {
            "valid": False,
            "reason": "Raw impl/shrincs.py calls xmss_pubkey_from_sig on top layer j=4 and discards root, making cached count deterministic 1707515 (+286.12 avg over BIP 1707229) and uncached 3391983",
            "bip_table_avg": 1707229,
            "raw_ref_cached": ref_sl_sign_trace["cached_compressions"],
            "raw_ref_uncached": ref_sl_sign_trace["uncached_compressions"],
        },
    })

    # n005: Source-version drift — libshrincs main GRIND_PAD=4 vs R4 BIP zeros(8)
    c_p8 = Sha256Counter()
    c_p4 = Sha256Counter()
    h_r4 = CleanShrincs(pk_seed, c_p8).h_grind(254, 0, msg32, 0, pad_len=8).hex()
    h_main = CleanShrincs(pk_seed, c_p4).h_grind(254, 0, msg32, 0, pad_len=4).hex()
    assert h_r4 != h_main and c_p8.cached_blocks == c_p4.cached_blocks == 1
    rows.append({
        "format": VECTOR_FORMAT,
        "id": f"{TVS_ID}/n005-libshrincs-hgrind-pad-drift",
        "op": "workload_negative_control",
        "class": "source-version-drift",
        "negative": True,
        "input": {
            "operation": "H_grind_padding_comparison",
            "pin_main": "PIN-R4-libshrincs",
            "pin_hgrind": "PIN-R4-libshrincs-hgrind",
            "pad_main_bytes": 4,
            "pad_r4_bytes": 8,
            "counter": 0,
        },
        "expected": {
            "valid": False,
            "reason": "Source-version drift: PIN-R4-libshrincs main uses GRIND_PAD=4 (112B) vs R4 BIP / PIN-R4-libshrincs-hgrind GRIND_PAD=8 (116B); same block count (1 cached / 2 uncached) but distinct digests",
            "digest_r4_8b": h_r4,
            "digest_libshrincs_main_4b": h_main,
            "cached_blocks_both": 1,
            "uncached_blocks_both": 2,
        },
    })

    # n006: Tampered constant falsification control (WOTS_C_CONSTANT_SUM = 239 breaks formula & verify count)
    rows.append({
        "format": VECTOR_FORMAT,
        "id": f"{TVS_ID}/n006-tampered-constant-rejected",
        "op": "workload_negative_control",
        "class": "negative-control",
        "negative": True,
        "input": {
            "operation": "bip_const_marker_falsification",
            "marker_name": "WOTS_C_CONSTANT_SUM",
            "tampered_value": "239",
        },
        "expected": {
            "valid": False,
            "reason": "Tampered WOTS_C_CONSTANT_SUM=239 contradicts formula ceildiv(32*15,2)=240 and would increase min stateful verify compressions from 255 to 256",
            "calculated_value": "240",
            "implied_sf_verify_min_if_239": 256,
        },
    })

    return rows


def main() -> int:
    ap = argparse.ArgumentParser(description="Generate TVS-000070 R4 constants and SHA-256 workload vectors.")
    ap.add_argument("--out", default=str(pathlib.Path(__file__).with_name("vectors.jsonl")), help="Output JSONL path")
    ap.add_argument("--src-dir", default=None, help="Optional directory containing read-only pinned R4 blobs to live-parse & verify")
    args = ap.parse_args()

    live_summary = None
    if args.src_dir:
        live_summary = verify_live_pinned_sources(pathlib.Path(args.src_dir))

    rows = generate_vectors(run_full_workloads=True)
    out_path = pathlib.Path(args.out)
    payload = "".join(json.dumps(r, sort_keys=True, separators=(",", ":")) + "\n" for r in rows)
    out_path.write_text(payload, encoding="utf-8")
    sha256 = hashlib.sha256(payload.encode("utf-8")).hexdigest()
    print(json.dumps({
        "tvs": TVS_ID,
        "out": str(out_path),
        "count": len(rows),
        "bytes": len(payload.encode("utf-8")),
        "sha256": sha256,
        "live_source_verification": live_summary,
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
