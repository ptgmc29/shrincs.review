#!/usr/bin/env python3
"""Standalone reproducer for TASK-964163 (wallet.py ec_tweak unliftable EC key).

Usage:
  python3 repro.py /path/to/anthropics-crypto-notes/notes/000011-bitcoin-upgrade/scripts
  # or set CRYPTO_NOTES_SCRIPTS=/path/to/.../notes/000011-bitcoin-upgrade/scripts

Imports the unmodified pinned files from anthropics/crypto-notes at commit
a9d52cd52f439085d5bcb306a8c318cd258878e9 (PIN-R4-anthropic-000011) after
verifying their exact Git blob SHAs with `git hash-object`.
"""

import os
import subprocess
import sys
import types

BASE = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("CRYPTO_NOTES_SCRIPTS", "")
if not BASE or not os.path.isdir(BASE):
    sys.exit(
        "Usage: python3 repro.py <path-to-notes/000011-bitcoin-upgrade/scripts> "
        "(or set CRYPTO_NOTES_SCRIPTS)"
    )

EXPECTED_BLOBS = {
    "backup/wallet.py": "01441b9ef72b3604b6f07b1ac6e348270467dc25",
    "schnorr/schnorr.py": "0c64b8bb30d160a9a8effaad7a975208be8cf5a9",
    "backup/wallet.out": "cee89a37665172a9325e742cc88ec89f003eaac2",
    "bips/bips.py": "b6495d096f0f1c35bf4c073696d9cfc9331c4da3",
    "weights.py": "e9475be85b124440797df893778aa571f320630d",
    "shrincs/reference.py": "87d8d341b6936b77ba821705ecc8bee81fd8d3a4",
    "shrincs/shrincs.py": "979a5807f761dd9f2a8a77135ea5654f4228214f",
}

for rel, expected in EXPECTED_BLOBS.items():
    full = os.path.join(BASE, rel)
    actual = subprocess.check_output(["git", "hash-object", full], text=True).strip()
    assert actual == expected, f"Blob mismatch for {rel}: {actual} != {expected}"

os.chdir(os.path.join(BASE, "backup"))
sys.path.insert(0, os.path.join(BASE, "schnorr"))
import schnorr  # noqa: E402


class _PubNums:
    def __init__(self, x, y):
        self.x, self.y = x, y


class _PubKey:
    def __init__(self, pt):
        self._pt = pt

    def public_numbers(self):
        return _PubNums(*self._pt)


class _PrivKey:
    def __init__(self, secret):
        self._pt = schnorr.P521.mul(secret, schnorr.G)

    def public_key(self):
        return _PubKey(self._pt)


try:
    import cryptography.hazmat.primitives.asymmetric.ec  # noqa: F401
except ImportError:
    ec_mod = types.ModuleType("cryptography.hazmat.primitives.asymmetric.ec")
    ec_mod.SECP521R1 = lambda: None
    ec_mod.derive_private_key = lambda secret, curve: _PrivKey(secret)
    for name in (
        "cryptography",
        "cryptography.hazmat",
        "cryptography.hazmat.primitives",
        "cryptography.hazmat.primitives.asymmetric",
    ):
        sys.modules[name] = types.ModuleType(name)
    sys.modules["cryptography.hazmat.primitives.asymmetric"].ec = ec_mod
    sys.modules["cryptography.hazmat.primitives.asymmetric.ec"] = ec_mod

sys.path.insert(0, os.path.join(BASE, "backup"))
import wallet  # noqa: E402

# Positive control against pinned wallet.out
devices = [wallet.Device(bytes([i]) * 32) for i in (1, 2, 3)]
with open(os.path.join(BASE, "backup/wallet.out")) as f:
    wallet_out = f.read()

honest_2of3 = wallet.Descriptor(2, [d.export for d in devices])
assert honest_2of3.view_key.hex() in wallet_out
for at in (wallet.position(0), wallet.position(1), wallet.position(0, change=True)):
    assert honest_2of3.output(at).hex() in wallet_out
print("CONTROL PASS: unmodified wallet.py matches pinned wallet.out on view_key and all 3 outputs")

# Verify all 4 unliftable 66-byte key classes
unliftable_cases = [
    ("top_bits_ge_2", bytes([0x04]) + bytes(65)),
    ("x_eq_p", bytes([0x01]) + bytes([0xFF] * 65)),
    ("non_residue_x5", bytes(65) + bytes([5])),
    ("all_0xff", bytes([0xFF] * 66)),
]

for name, bad_ec in unliftable_cases:
    assert len(bad_ec) == 66
    assert schnorr.decode(bad_ec) is None

    bad_export = devices[2].export._replace(ec_key=bad_ec)
    desc = wallet.Descriptor(2, [devices[0].export, devices[1].export, bad_export])

    at0 = wallet.position(0)
    out0 = desc.output(at0)
    assert devices[0].accepts(desc) and devices[0].rebuilds(desc, at0, out0)
    assert devices[1].accepts(desc) and devices[1].rebuilds(desc, at0, out0)
    assert not devices[2].accepts(desc)

    t0 = desc.tweak(at0, bad_ec)
    derived_bad = wallet.ec_tweak(bad_ec, t0)
    assert derived_bad == schnorr.encode(schnorr.P521.mul(t0, schnorr.G))
    assert derived_bad in desc.ec_keys(at0)

    msg = b"p2mr-ecc-spend-sighash-demo"
    sig_from_descriptor = schnorr.sign(t0, msg)
    assert schnorr.verify(derived_bad, msg, sig_from_descriptor)

    sig_dev0 = schnorr.sign(devices[0].ec_secret_at(desc, at0), msg)
    valid_count = sum(
        any(schnorr.verify(pk, msg, sig) for sig in (sig_dev0, sig_from_descriptor))
        for pk in desc.ec_keys(at0)
    )
    assert valid_count == 2

    sig_dev2 = schnorr.sign((devices[2].ec_secret + t0) % wallet.ORDER, msg)
    assert not any(schnorr.verify(pk, msg, sig_dev2) for pk in desc.ec_keys(at0))

    print(f"CASE PASS ({name}): decode=None -> ec_tweak==encode(t*G), 2-of-3 ECC met by dev0 + descriptor holder")

# 1-of-2 wallet with 1 unliftable cosigner export: descriptor holder meets threshold alone
bad_export_12 = devices[1].export._replace(ec_key=bytes(65) + bytes([5]))
desc_12 = wallet.Descriptor(1, [devices[0].export, bad_export_12])
at0 = wallet.position(0)
assert devices[0].accepts(desc_12) and devices[0].rebuilds(desc_12, at0, desc_12.output(at0))
t_solo = desc_12.tweak(at0, bad_export_12.ec_key)
sig_solo = schnorr.sign(t_solo, b"solo-spend-sighash")
assert any(schnorr.verify(pk, b"solo-spend-sighash", sig_solo) for pk in desc_12.ec_keys(at0))
print("CASE PASS (1-of-2 solo): dev0 accepts+rebuilds=True, descriptor holder meets 1-of-2 ECC threshold alone")
