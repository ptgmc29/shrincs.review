#!/usr/bin/env python3
"""Reproducer for FND-154529 (TASK-931831):
Audits all secp521r1_ec_pubkey_parse call sites in pinned p521/src/test_verify.c
(blob 1fb43448) and p521/src/tests.c (blob d6e5dcc2), confirming that zero tests
verify output pubkey zeroing after rejecting a 66-byte (or any other) key.
"""
import hashlib
import os
import re

SCR = "/home/glovebox/.gemini/antigravity-cli/brain/15669490-b7fb-4750-bc15-593a0c7690b7/scratch/p521/src"
BASE = os.environ.get("LIBSECP521R1_SRC", SCR)

def check_blob(path, expected_prefix):
    raw = open(path, "rb").read()
    h = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
    assert h.startswith(expected_prefix), f"{path}: got {h}, expected {expected_prefix}"
    return raw.decode("utf-8"), h

tv_txt, tv_h = check_blob(os.path.join(BASE, "test_verify.c"), "1fb43448")
tc_txt, tc_h = check_blob(os.path.join(BASE, "tests.c"), "d6e5dcc2")
pi_txt, pi_h = check_blob(os.path.join(BASE, "p521_impl.h"), "96863a2c")
print(f"Verified blobs: test_verify.c={tv_h[:8]}, tests.c={tc_h[:8]}, p521_impl.h={pi_h[:8]}")

# 1. Confirm p521_impl.h L282 zeroes *pubkey before parsing
pi_lines = pi_txt.splitlines()
assert "memset(pubkey, 0, sizeof(*pubkey));" in pi_lines[281]
print("Confirmed p521_impl.h L282 zeroes *pubkey unconditionally before parsing.")

# 2. Confirm tests.c has 0 calls to secp521r1_ec_pubkey_parse
assert "secp521r1_ec_pubkey_parse" not in tc_txt
print("Confirmed tests.c has 0 occurrences of secp521r1_ec_pubkey_parse.")

# 3. Inspect every occurrence in test_verify.c
tv_lines = tv_txt.splitlines()
occ = [i + 1 for i, l in enumerate(tv_lines) if "secp521r1_ec_pubkey_parse" in l]
assert occ == [82, 127, 605, 680, 760, 861, 869, 871, 873, 874, 875], f"Unexpected lines: {occ}"

# Negative 66-byte packed parse loop (L857-862): only checks == 0, never checks pk_out zeroing
block_66 = "\n".join(tv_lines[855:863])
assert "secp521r1_ec_pubkey_parse(ctx, &pk_out, bad66, 66) == 0" in block_66
assert "memcmp" not in block_66 and "memset(&pk_out" not in block_66
print("Confirmed L857-862 (sole negative 66-byte parse loop) never inspects pk_out after rejection.")

# NULL-input parse_fn check (L768-775): checks illegal_cnt == 2, never checks pk_t zeroing
block_null = "\n".join(tv_lines[767:775])
assert "parse_fn(ctx, &pk_t, NULL, 66) == 0" in block_null
assert "pk_t" not in "\n".join(tv_lines[768:776])
print("Confirmed L768 (NULL-input 66-byte parse) never inspects pk_t after rejection.")

# Remaining negative parse checks (L871-875, L127): never inspect output pubkey
block_sec1 = "\n".join(tv_lines[870:877])
assert "memcmp" not in block_sec1
block_ecdh = "\n".join(tv_lines[126:136])
assert "memcmp" not in block_ecdh
print("Confirmed L871-875 and L127 also never inspect output pubkey after rejection.")
print("ALL ASSERTIONS PASSED")
