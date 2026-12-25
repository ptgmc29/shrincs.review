#!/usr/bin/env python3
"""Reproducer for FND-154701 (TASK-932277):
Verifies that the raw unframed p521/gen_blind/1 SHAKE256 blinding transcript in
p521/src/ecmult_gen_impl.h (blob 4aff7f1c) is completely unpinned by test_verify.c,
tests.c, reference.py, and shake256.txt, and computes an independent hashlib oracle.
"""
import hashlib
import os

SCR = "/home/glovebox/.gemini/antigravity-cli/brain/15669490-b7fb-4750-bc15-593a0c7690b7/scratch/p521"
BASE = os.environ.get("LIBSECP521R1_DIR", SCR)

def load_checked(rel, prefix):
    raw = open(os.path.join(BASE, rel), "rb").read()
    h = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
    assert h.startswith(prefix), f"{rel}: {h}"
    return raw.decode("utf-8"), h

eg_txt, eg_h = load_checked("src/ecmult_gen_impl.h", "4aff7f1c")
tv_txt, tv_h = load_checked("src/test_verify.c", "1fb43448")
tc_txt, tc_h = load_checked("src/tests.c", "d6e5dcc2")
ref_txt, ref_h = load_checked("reference.py", "4dd44db5")
print(f"Verified blobs: ecmult_gen_impl.h={eg_h[:8]}, test_verify.c={tv_h[:8]}, tests.c={tc_h[:8]}, reference.py={ref_h[:8]}")

# 1. Confirm ecmult_gen_impl.h uses raw unframed 'p521/gen_blind/1' (16B) || keydata (66B) || seed32 (32B) -> 132B
eg = eg_txt.splitlines()
assert "'p','5','2','1','/','g','e','n','_','b','l','i','n','d','/','1'" in eg[124]
assert "p521_shake256_initialize(&st);" in eg[140]
assert "p521_shake256_write(&st, tag, sizeof(tag));" in eg[141]
assert "p521_shake256_write(&st, keydata, sizeof(keydata));" in eg[142]
assert "p521_shake256_write(&st, seed32, 32);" in eg[143]
assert "p521_shake256_squeeze(&st, blind_out, sizeof(blind_out));" in eg[145]
assert "p521_shake256_v4_" not in eg_txt
print("Confirmed ecmult_gen_impl.h L125, L141-146 uses raw unframed SHAKE256('p521/gen_blind/1' || keydata || seed32) -> 132B.")

# 2. Confirm zero pinning across test_verify.c, tests.c, reference.py, shake256.txt
assert "gen_blind" not in tv_txt
assert "gen_blind" not in tc_txt and "context_randomize" not in tc_txt
assert "gen_blind" not in ref_txt and "context_randomize" not in ref_txt
shk_path = os.path.join(BASE, "shake256.txt")
if os.path.exists(shk_path):
    shk_txt = open(shk_path).read()
    assert "gen_blind" not in shk_txt
    print("Confirmed shake256.txt has 0 mentions of gen_blind.")

tv_lines = tv_txt.splitlines()
cr_lines = [i + 1 for i, l in enumerate(tv_lines) if "context_randomize" in l]
assert cr_lines == [1088], f"Unexpected context_randomize lines: {cr_lines}"
assert "CHECK(secp521r1_context_randomize(ctx, seed32) == 1);" in tv_lines[1087]
print("Confirmed test_verify.c calls context_randomize only once at L1088 (return value == 1 only).")

# 3. Independent Python hashlib.shake_256 oracle for raw transcript format (example keydata=0x00^66, seed32=0x37^32)
sample_transcript = b"p521/gen_blind/1" + bytes(66) + bytes([0x37] * 32)
assert len(sample_transcript) == 114
oracle132 = hashlib.shake_256(sample_transcript).digest(132)
print(f"Independent SHAKE256(114B)->132B oracle prefix: {oracle132[:16].hex()}..{oracle132[-8:].hex()}")
print("ALL ASSERTIONS PASSED")
