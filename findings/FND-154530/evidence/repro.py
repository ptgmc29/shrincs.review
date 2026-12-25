#!/usr/bin/env python3
"""Reproducer for FND-154530 (TASK-931851):
Audits p521/src/test_verify.c (blob 1fb43448) and p521/src/tests.c (blob d6e5dcc2)
to verify which 66-byte secret/tweak entry points receive the 5-element bad_keys
set (0, n, n+1, 2^521, 2^528-1) and which omit some or all out-of-range cases.
"""
import hashlib
import os

SCR = "/home/glovebox/.gemini/antigravity-cli/brain/15669490-b7fb-4750-bc15-593a0c7690b7/scratch/p521/src"
BASE = os.environ.get("LIBSECP521R1_SRC", SCR)

def load_checked(name, prefix):
    raw = open(os.path.join(BASE, name), "rb").read()
    h = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
    assert h.startswith(prefix), f"{name}: {h}"
    return raw.decode("utf-8"), h

tv_txt, tv_h = load_checked("test_verify.c", "1fb43448")
tc_txt, tc_h = load_checked("tests.c", "d6e5dcc2")
tv = tv_txt.splitlines()
print(f"Verified blobs: test_verify.c={tv_h[:8]}, tests.c={tc_h[:8]}")

# 1. bad_keys[5][66] loop (L806-815) calls exactly 6 functions
loop_block = "\n".join(tv[805:815])
loop_fns = [
    "secp521r1_ec_seckey_verify",
    "secp521r1_ec_pubkey_create",
    "secp521r1_ec_seckey_negate",
    "secp521r1_ecdsa_sign",
    "secp521r1_ecdh",
    "secp521r1_keypair_create",
]
for fn in loop_fns:
    assert fn in loop_block, f"Expected {fn} in L806-815"
print(f"Confirmed bad_keys[0..4] loop (L806-815) covers only {len(loop_fns)} entry points.")

# 2. Additional public 66-byte secret/tweak entry points omitted from bad_keys[0..4]
audited = {
    "secp521r1_keypair_tweak_add": ([729, 775], "never passed any bad_keys[0..4] tweak"),
    "secp521r1_ec_seckey_tweak_add": ([540, 541, 734, 824, 831, 836], "never passed bad_keys[0..4] as seckey66; omits bad_keys[2..4] tweaks"),
    "secp521r1_ec_pubkey_tweak_add": ([739, 825, 832, 837], "only bad_keys[1] (n); omits bad_keys[2..4] tweaks"),
    "secp521r1_ec_seckey_tweak_mul": ([826], "only zero66; omits bad_keys[1..4] tweaks and bad seckey66"),
    "secp521r1_ec_pubkey_tweak_mul": ([827], "only zero66; omits bad_keys[1..4] tweaks"),
    "secp521r1_adaptor_adapt": ([254, 269, 455, 1058, 1066, 1071], "adaptor_secret tested with bad_keys[0] only (L1071); omits bad_keys[1..4]"),
    "secp521r1_silentpayments_recipient_label_create": ([510], "single positive call; omits all bad_keys[0..4] scan_key66"),
    "secp521r1_silentpayments_recipient_scan_outputs": ([530, 563, 572, 574, 576, 578, 580, 613], "always passes valid scan_sk; omits all bad_keys[0..4] scan_key66"),
    "secp521r1_silentpayments_sender_create_outputs": ([522, 593, 611], "L593 tests all-zero bad_sk only; omits all >= n input seckeys (bad_keys[1..4])"),
}

for fn, (expected_lines, note) in audited.items():
    got_tv = [i + 1 for i, l in enumerate(tv) if fn in l]
    assert got_tv == expected_lines, f"{fn}: got {got_tv}, expected {expected_lines}"
    assert fn not in tc_txt, f"Unexpected call to {fn} in tests.c"
    assert fn not in loop_block
    print(f"PASS {fn} (test_verify lines {got_tv}, tests.c=[]): {note}")

# Verify exact bad_keys usage outside loop
bad_key_lines = [i + 1 for i, l in enumerate(tv) if "bad_keys[" in l]
print(f"All bad_keys[] lines in test_verify.c: {bad_key_lines}")
assert all(l not in (510, 522, 530, 593, 729, 775, 826, 827) for l in bad_key_lines)
assert "bad_keys[0]" in tv[1070] and "bad_keys[1]" not in tv[1070]
print("ALL ASSERTIONS PASSED")
