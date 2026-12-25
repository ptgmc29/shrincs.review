#!/usr/bin/env python3
"""Reproducer for FND-154699 (TASK-114869):
Verifies exact byte thresholds where non-empty ctx or longer messages invalidate
the hardcoded 4-compression H_msg_sl / H_msg_sf terms in impl/meta/stateless_params.py
and impl/meta/stateful_params.py, and checks the omitted zeros(4) length at L196.
"""
import hashlib
import os
import sys

SCR = "/home/glovebox/.gemini/antigravity-cli/brain/15669490-b7fb-4750-bc15-593a0c7690b7/scratch/bip"
BASE = os.environ.get("SHRINCS_BIP_DIR", SCR)
sys.path.insert(0, BASE)

from impl.meta.common import sha256_compressions  # type: ignore
from impl.meta.stateless_params import StatelessParameterSet  # type: ignore
from impl.meta.stateful_params import StatefulParameterSet  # type: ignore

def verify_blob(rel, prefix):
    raw = open(os.path.join(BASE, rel), "rb").read()
    h = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
    assert h.startswith(prefix), f"{rel}: {h} != {prefix}*"
    return raw.decode("utf-8"), h

sl_txt, sl_h = verify_blob("impl/meta/stateless_params.py", "6e3d4d0c")
sf_txt, sf_h = verify_blob("impl/meta/stateful_params.py", "e068dca0")
shr_txt, shr_h = verify_blob("impl/shrincs.py", "414ed01c")
print(f"Verified blobs: stateless_params={sl_h[:8]}, stateful_params={sf_h[:8]}, shrincs={shr_h[:8]}")

# 1. Exact H_msg_sl preimage sizes per impl/shrincs.py L531, L1672-1678, L1935:
#    contextualized_msg = 0x00 (1) || len(ctx) (1) || ctx || sf_root (16) || message
#    H_msg_sl inner = R (16) || pk_seed (16) || sl_root (16) || contextualized_msg
#                   = 66 + len(ctx) + len(message)
#    H_msg_sl outer = R (16) || pk_seed (16) || inner_digest (32) || zeros(4) = 68 bytes (2 compressions)
def actual_h_msg_sl_compressions(msg_len: int, ctx_len: int) -> int:
    inner = 16 + 16 + 16 + (1 + 1 + ctx_len + 16 + msg_len)
    outer = 16 + 16 + 32 + 4
    return sha256_compressions(inner) + sha256_compressions(outer)

# 2. Exact H_msg_sf preimage sizes per impl/shrincs.py L558, L1961-1965:
#    bound_message = 0x00 (1) || len(ctx) (1) || ctx || sl_root (16) || message
#    H_msg_sf inner = R (16) || pk_seed (16) || sf_root (16) || height (1) || index (8) || bound_message
#                   = 75 + len(ctx) + len(message)
#    H_msg_sf outer = R (16) || pk_seed (16) || inner_digest (32) || height (1) || index (8) = 73 bytes (2 compressions)
def actual_h_msg_sf_compressions(msg_len: int, ctx_len: int) -> int:
    inner = 16 + 16 + 16 + 9 + (1 + 1 + ctx_len + 16 + msg_len)
    outer = 16 + 16 + 32 + 9
    return sha256_compressions(inner) + sha256_compressions(outer)

# Confirm exact breakpoints where hardcoded 4 fails
assert actual_h_msg_sl_compressions(32, 21) == 4  # 66 + 53 = 119 -> 2 + 2 = 4
assert actual_h_msg_sl_compressions(32, 22) == 5  # 66 + 54 = 120 -> 3 + 2 = 5
assert actual_h_msg_sl_compressions(53, 0) == 4
assert actual_h_msg_sl_compressions(54, 0) == 5
assert actual_h_msg_sl_compressions(32, 255) == 8  # 66 + 287 = 353 -> 6 + 2 = 8
print("PASS H_msg_sl hardcoded 4 breaks at len(ctx)+len(msg) >= 54 (32B msg + 22B ctx -> 5; 255B ctx -> 8)")

assert actual_h_msg_sf_compressions(32, 12) == 4  # 75 + 44 = 119 -> 2 + 2 = 4
assert actual_h_msg_sf_compressions(32, 13) == 5  # 75 + 45 = 120 -> 3 + 2 = 5
assert actual_h_msg_sf_compressions(44, 0) == 4
assert actual_h_msg_sf_compressions(45, 0) == 5
assert actual_h_msg_sf_compressions(32, 255) == 8  # 75 + 287 = 362 -> 6 + 2 = 8
print("PASS H_msg_sf hardcoded 4 breaks at len(ctx)+len(msg) >= 45 (32B msg + 13B ctx -> 5; 255B ctx -> 8)")

# Confirm hardcoded 4 and omitted zeros(4) in stateless_params.py & stateful_params.py
sl_lines = sl_txt.splitlines()
assert "sha256_compressions(16 + 16 + 32)" in sl_lines[202]  # L203 omits + 4 (zeros(4))
assert "verify_min = 4 + fors_verify" in sl_lines[214]       # L215 hardcodes 4
assert "verify_max = 4 + fors_verify" in sl_lines[215]       # L216 hardcodes 4
sf_lines = sf_txt.splitlines()
assert "return 4 + 1 + wots_verify" in sf_lines[107]         # L108 hardcodes 4

# Compute SHRINCS R4 concrete discrepancy at len(ctx)=255, len(msg)=32
sl_ps = StatelessParameterSet(h=45, d=5, a=13, k=10, log_w=4, qs=2**40, tsec=128)
sf_ps = StatefulParameterSet(log_w=4)
assert sl_ps.verify_compressions_max() == 2792
assert sf_ps.verify_compressions_max() == 509
print(f"PASS Model max verify: stateless={sl_ps.verify_compressions_max()} (actual w/ 255B ctx: {sl_ps.verify_compressions_max() + 4}), stateful={sf_ps.verify_compressions_max()} (actual w/ 255B ctx: {sf_ps.verify_compressions_max() + 4})")
print("ALL ASSERTIONS PASSED")
