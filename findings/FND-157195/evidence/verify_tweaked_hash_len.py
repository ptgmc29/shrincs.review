#!/usr/bin/env python3
"""Clean-room reproducer for omitted byte-length checks in T_sl, T_sf, T_k, F, H, and PRF."""
import hashlib
import importlib.util
import pathlib
import sys

if len(sys.argv) < 2:
    raise SystemExit("usage: python3 -I verify_tweaked_hash_len.py <path-to-shrincs.py>")
IMPL_PATH = pathlib.Path(sys.argv[1])
raw = IMPL_PATH.read_bytes()
blob = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()

spec = importlib.util.spec_from_file_location("shrincs", IMPL_PATH)
s = importlib.util.module_from_spec(spec)
sys.modules["shrincs"] = s
spec.loader.exec_module(s)

pk = b"\x00" * 16
adrs_fors = s.ForsTree(0, 0, 0, 0, 0)
adrs_tw_h = s.WotsTwHash(0, 0, 0, 0, 0)
adrs_tw_pk = s.WotsTwPk(0, 0, 0)
adrs_c_pk = s.WotsCPk(254, 0)
adrs_fr = s.ForsRoots(0, 0, 0)
adrs_prf = s.WotsTwPrf(0, 0, 0, 0)

print(f"blob={blob}")
m32 = bytes(range(32))
f_32 = s.F(pk, adrs_fors, m32)
h_32 = s.H(pk, adrs_fors, m32)
print(f"F(pk, ForsTree, m32) == H(pk, ForsTree, m32): {f_32 == h_32} ({f_32.hex()})")

cases = [
    ("T_sl", s.T_sl, (b"", adrs_tw_pk, b"")),
    ("T_sl_15B_pk_560B_msg", s.T_sl, (b"\xaa" * 15, adrs_tw_pk, b"\xbb" * s.WOTS_TW_CHAINS_SIZE)),
    ("T_sl_20B_pk_600B_msg", s.T_sl, (b"\xaa" * 20, adrs_tw_pk, b"\xbb" * 600)),
    ("T_sf", s.T_sf, (b"", adrs_c_pk, b"")),
    ("T_sf_15B_pk_512B_msg", s.T_sf, (b"\xaa" * 15, adrs_c_pk, b"\xbb" * s.WOTS_C_CHAINS_SIZE)),
    ("T_sf_20B_pk_600B_msg", s.T_sf, (b"\xaa" * 20, adrs_c_pk, b"\xbb" * 600)),
    ("T_k", s.T_k, (b"", adrs_fr, b"")),
    ("T_k_15B_pk_160B_msg", s.T_k, (b"\xaa" * 15, adrs_fr, b"\xbb" * (s.SPHX_FORS_COUNT * 16))),
    ("T_k_20B_pk_200B_msg", s.T_k, (b"\xaa" * 20, adrs_fr, b"\xbb" * 200)),
    ("F_0B_pk_0B_msg", s.F, (b"", adrs_tw_h, b"")),
    ("F_15B_pk_16B_msg", s.F, (b"\xaa" * 15, adrs_tw_h, b"\xbb" * 16)),
    ("F_20B_pk_100B_msg", s.F, (b"\xaa" * 20, adrs_tw_h, b"\xbb" * 100)),
    ("H_0B_pk_0B_msg", s.H, (b"", adrs_fors, b"")),
    ("H_15B_pk_32B_msg", s.H, (b"\xaa" * 15, adrs_fors, b"\xbb" * 32)),
    ("H_20B_pk_100B_msg", s.H, (b"\xaa" * 20, adrs_fors, b"\xbb" * 100)),
    ("PRF_0B_pk_0B_sk", s.PRF, (b"", b"", adrs_prf)),
    ("PRF_15B_pk_16B_sk", s.PRF, (b"\xaa" * 15, b"\xbb" * 16, adrs_prf)),
    ("PRF_20B_pk_20B_sk", s.PRF, (b"\xaa" * 20, b"\xbb" * 20, adrs_prf)),
]
for label, fn, args in cases:
    out = fn(*args)
    print(f"{label}: len={len(out)} out={out.hex()}")

# Also verify block-boundary shift when pk_seed is 15 B vs 16 B (padded prefix != 64 B)
assert len(b"\xaa" * 15 + s.zeros(48)) == 63
assert len(b"\xaa" * 16 + s.zeros(48)) == 64
assert len(b"\xaa" * 20 + s.zeros(48)) == 68
print("prefix_lengths_for_pk_seed_15_16_20=63,64,68")
