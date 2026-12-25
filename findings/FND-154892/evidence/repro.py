#!/usr/bin/env python3
"""Reproducer for FND-154892 (TASK-112759):
Audits pinned shrincsnet/bdk-dev src/p2mr/mod.rs (blob 12f14541) and
src/shrincs/sighash.rs (blob 7ae0056f), confirming that verify_p2mr_input omits
prevouts.len() == tx.input.len(), discards SighashError via .ok() at L761, maps
None to SignatureFailure::Encoding at L537 -> VerifyError::InvalidSignature(i)
at L772 (bypassing VerifyError::Sighash at L575), and formats a misleading
Display message at L641-643.
"""
import hashlib
import os

SCR = "/home/glovebox/.gemini/antigravity-cli/brain/15669490-b7fb-4750-bc15-593a0c7690b7/scratch/net_wallet"
BASE = os.environ.get("BDK_DEV_DIR", SCR)

def load_checked(rel, prefix):
    raw = open(os.path.join(BASE, rel), "rb").read()
    h = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
    assert h.startswith(prefix), f"{rel}: {h} != {prefix}*"
    return raw.decode("utf-8"), h

p2mr_txt, p2mr_h = load_checked("src/p2mr/mod.rs", "12f14541")
sh_txt, sh_h = load_checked("src/shrincs/sighash.rs", "7ae0056f")
print(f"Verified blobs: src/p2mr/mod.rs={p2mr_h[:8]}, src/shrincs/sighash.rs={sh_h[:8]}")

p2 = p2mr_txt.splitlines()
sh = sh_txt.splitlines()

# 1. check_signature L537 maps failed sighash callback to SignatureFailure::Encoding
assert "let message = sighash(sighash_type).ok_or(Encoding)?;" in p2[536]
print("PASS L537: check_signature maps failed sighash callback to SignatureFailure::Encoding")

# 2. verify_p2mr_input only checks prevouts.get(input_index) (L708-710), not prevouts.len() == tx.input.len()
init_block = "\n".join(p2[698:745])
assert "prevouts" in init_block and ".get(input_index)" in init_block
assert "prevouts.len()" not in init_block
print("PASS L699-745: verify_p2mr_input never checks prevouts.len() == tx.input.len()")

# 3. verify_p2mr_input L759-763 passes Prevouts::All(prevouts) and discards Err(SighashError) via .ok()
cb_block = "\n".join(p2[758:764])
assert "p2mr_sighash(tx, input_index, &all_prevouts, leaf_hash, key, sighash_type)" in cb_block
assert ".ok()" in cb_block
assert "Err(SignatureFailure::Encoding) => return Err(VerifyError::InvalidSignature(i))," in p2[771]
print("PASS L759-772: verify_p2mr_input discards SighashError via .ok() and returns VerifyError::InvalidSignature(i)")

# 4. VerifyError::Sighash(SighashError) exists at L575, while Display for InvalidSignature (L641-644)
#    omits sighash-computation failure and claims only invalid size or sighash type
assert "Sighash(SighashError)," in p2[574]
disp_block = "\n".join(p2[640:645])
assert "has an invalid size or sighash type" in disp_block
assert "message" not in disp_block and "SINGLE" not in disp_block
print("PASS L575 & L641-644: VerifyError::Sighash bypassed; InvalidSignature Display omits sighash computation failure")

# 5. Confirm mux_sighash maps all taproot_encode_signing_data_to errors (prevout length or SIGHASH_SINGLE) to SighashError::Unsignable
mux_block = "\n".join(sh[58:71])
assert "taproot_encode_signing_data_to(" in mux_block
assert ".map_err(|_| SighashError::Unsignable)?;" in mux_block
print("PASS sighash.rs L59-70: mux_sighash returns Err(SighashError::Unsignable) on prevout mismatch or SIGHASH_SINGLE")

print("ALL ASSERTIONS PASSED")
