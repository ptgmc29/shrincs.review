#!/usr/bin/env python3
"""Clean-room verification of FND-162225 against SHRINCS/libshrincs@8d3798fe.

Verifies:
1. shrincs_fxmss_rom_refused_payload constructs nseq (2^61) 0 (2,305,843,009,213,693,952 bytes).
2. shrincs_fxmss_rom_route_query maps any invalid fxmss_sf_hash_input (even a 0-byte payload with
   leaf_height >= 256 or leaf_index >= 2^64) to that 2^61-byte sentinel payload.
3. All 9 fxmss_R_* reductions (via shrincs_fxmss_rom_adapter) and all 7 shrincs_R_sf_* reductions
   (via shrincs_R_stateful) route HASH through shrincs_fxmss_rom_route_query to an internal
   shrincs_fxmss_op_hash that runs size x.2.2.2 <= 2^61 - 111.
4. Concrete work blowup across q_h values independent of tree_depth and q_s.
"""
import math
import os
import re
import sys

REPO = sys.argv[1] if len(sys.argv) > 1 else "/tmp/glovebox-scratch/repos/libshrincs-full"

def read(rel):
    with open(os.path.join(REPO, rel), "r", encoding="utf-8") as f:
        return f.read()

adapter = read("proof/internal/ssprove/fxmss/bridge/adapter.v")
games = read("proof/internal/ssprove/fxmss/games.v")
oracles = read("proof/internal/ssprove/fxmss/bridge/oracles.v")
stateful = read("proof/internal/ssprove/shrincs/router/stateful.v")
fxmss_thm = read("proof/internal/ssprove/fxmss/theorem.v")
shrincs_thm = read("proof/internal/ssprove/shrincs/theorem.v")

# 1. Verify sentinel payload and routing definitions
assert "nseq (Z.to_nat (Z.pow 2 61)) (uint U8 0)" in adapter, "Missing 2^61 sentinel in adapter.v"
assert "if fxmss_sf_hash_valid x then shrincs_fxmss_rom_internal_query x" in adapter
assert "shrincs_fxmss_rom_refused_payload" in adapter
assert "shrincs_fxmss_rom_route_query x" in adapter
assert "Local Opaque shrincs_fxmss_rom_refused_payload." in oracles

# 2. Verify internal op_hash checks size x.2.2.2 <= 2^61 - 111 after incrementing hcnt
assert "#put shrincs_fxmss_hcnt_loc := hc.+1 ;;" in games
assert "if Z.leb (Z.of_nat (size x.2.2.2)) (Z.sub (Z.pow 2 61) 111) then" in games

# 3. Verify shrincs_R_stateful calls shrincs_fxmss_rom_route_query in HASH
assert "shrincs_stateful_hash_body" in stateful
assert "(shrincs_fxmss_rom_route_query x)" in stateful

# 4. Count affected public reductions
fxmss_reds = re.findall(r"Definition\s+(fxmss_R_\w+)[^.]*shrincs_fxmss_rom_adapter", fxmss_thm, re.S)
shrincs_sf_reds = re.findall(r"Definition\s+(shrincs_R_sf_\w+)[^.]*shrincs_R_stateful", shrincs_thm, re.S)

assert len(fxmss_reds) == 9, f"Expected 9 fxmss_R_* reductions, got {fxmss_reds}"
assert len(shrincs_sf_reds) == 7, f"Expected 7 shrincs_R_sf_* reductions, got {shrincs_sf_reds}"

sentinel_bytes = 2 ** 61
cap_bytes = 2 ** 61 - 111
assert sentinel_bytes > cap_bytes

print(f"Sentinel list length: 2^61 = {sentinel_bytes:,} bytes ({sentinel_bytes / 1e18:.3f} EB)")
print(f"Internal op_hash cap: 2^61 - 111 = {cap_bytes:,} bytes")
print(f"Affected fxmss_R_* reductions ({len(fxmss_reds)}): {', '.join(fxmss_reds)}")
print(f"Affected shrincs_R_sf_* reductions ({len(shrincs_sf_reds)}): {', '.join(shrincs_sf_reds)}")
print(f"Total affected public reductions: {len(fxmss_reds) + len(shrincs_sf_reds)}")
print()
print("Concrete work for O(1) 0-byte invalid HASH queries (e.g. h=256, i=0, payload=[], d=1, q_s=0):")
for log_qh in (0, 20, 40, 64, 67, 68):
    qh = 2 ** log_qh
    total_steps = qh * sentinel_bytes
    print(f"  q_h = 2^{log_qh:2d} -> total list-build/size steps >= 2^{math.log2(total_steps):.1f} ({total_steps:.3e})")
print("OK: all assertions passed.")
