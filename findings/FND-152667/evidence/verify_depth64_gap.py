#!/usr/bin/env python3
"""Reproduce FND-152667: Official SHRINCS signature vectors skip leaf_depth 63 and 64.

Loads the pinned SHRINCS/shrincs-bip impl/shrincs.py (blob 414ed01cf03ab909cc4c3e1e248b890a33d9b04b)
and tools/gen_test_vectors.py (blob 2dfbbec79496aa958a73889410961f10d1c263a5) at commit
aba7b302fbd97059a52f06c3feb2acde9d3f56e0, verifies both Git blob SHA-1 digests, runs all six
official SIGNATURES_VALID_TEST_VEC_INPUTS vectors against reference shrincs_verify and two
leaf_depth <= 64 shift-overflow verifier mutants, and demonstrates that both mutants pass 6/6
official vectors while rejecting a valid UXMSS-255 signature at state_ctr=63 (leaf_depth=64).
"""
import argparse
import hashlib
import importlib.util
import os
import sys
import tempfile
import types
import urllib.request

COMMIT = "aba7b302fbd97059a52f06c3feb2acde9d3f56e0"
BASE_URL = f"https://raw.githubusercontent.com/SHRINCS/shrincs-bip/{COMMIT}"
EXPECTED_IMPL_BLOB = "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
EXPECTED_GTV_BLOB = "2dfbbec79496aa958a73889410961f10d1c263a5"


def git_blob_sha1(data: bytes) -> str:
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def fetch_verified(rel_path: str, expected_blob: str, local_path: str | None) -> tuple[str, bool, str]:
    created = False
    if local_path is None:
        fd, local_path = tempfile.mkstemp(suffix="_" + os.path.basename(rel_path))
        os.close(fd)
        urllib.request.urlretrieve(f"{BASE_URL}/{rel_path}", local_path)
        created = True
    with open(local_path, "rb") as f:
        blob = git_blob_sha1(f.read())
    assert blob == expected_blob, f"{rel_path} blob mismatch: {blob} != {expected_blob}"
    return local_path, created, blob


def mutated_verify(s, message: bytes, signature: bytes, ctx: bytes, pubkey: bytes, mode: str) -> bool:
    if len(ctx) > 255 or len(signature) == 0:
        return False
    indicator = signature[0]
    if indicator == s.FXMSS_HEIGHT:
        return s.shrincs_verify(message, signature, ctx, pubkey)
    if not s.SHRINCS_SF_SIGNATURE_SIZE_MIN <= len(signature) <= s.SHRINCS_SF_SIGNATURE_SIZE_MAX:
        return False
    leaf_depth = s.FXMSS_HEIGHT - indicator
    leaf_index_size = s.ceildiv(min(leaf_depth, s.FXMSS_INDEX_BITS), 8)
    leaf_index = s.from_bytes(signature[17 : 17 + leaf_index_size])
    if mode == "le64_u64_trunc":
        # Off-by-one (<= 64) with 64-bit unsigned shift truncation ((1 << 64) mod 2^64 == 0).
        if leaf_depth <= s.FXMSS_INDEX_BITS and leaf_index >= ((1 << leaf_depth) & 0xFFFFFFFFFFFFFFFF):
            return False
    elif mode == "le64_x86_wrap":
        # Off-by-one (<= 64) with 64-bit masked shift (1u64.wrapping_shl(64) == 1 << 0 == 1).
        if leaf_depth <= s.FXMSS_INDEX_BITS and leaf_index >= (1 << (leaf_depth & 63)):
            return False
    return s.shrincs_verify(message, signature, ctx, pubkey)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--impl", default=None)
    ap.add_argument("--gtv", default=None)
    args = ap.parse_args()

    impl_path, impl_tmp, impl_blob = fetch_verified("impl/shrincs.py", EXPECTED_IMPL_BLOB, args.impl)
    gtv_path, gtv_tmp, gtv_blob = fetch_verified("tools/gen_test_vectors.py", EXPECTED_GTV_BLOB, args.gtv)
    try:
        spec_i = importlib.util.spec_from_file_location("impl.shrincs", impl_path)
        s = importlib.util.module_from_spec(spec_i)
        pkg = types.ModuleType("impl")
        pkg.shrincs = s
        sys.modules["impl"] = pkg
        sys.modules["impl.shrincs"] = s
        spec_i.loader.exec_module(s)

        spec_g = importlib.util.spec_from_file_location("gen_test_vectors", gtv_path)
        gtv = importlib.util.module_from_spec(spec_g)
        spec_g.loader.exec_module(gtv)

        print(f"impl_blob={impl_blob}")
        print(f"gtv_blob={gtv_blob}")
        m1_pass = 0
        m2_pass = 0
        for idx, inp in enumerate(gtv.SIGNATURES_VALID_TEST_VEC_INPUTS, 1):
            sig = s.shrincs_sign(inp.message, inp.ctx, inp.seckey, inp.state_ctr, inp.opt_rand)
            pk = s.shrincs_pubkey_from_seckey(inp.seckey)
            ld = "stateless" if sig[0] == 255 else str(255 - sig[0])
            v_ref = s.shrincs_verify(inp.message, sig, inp.ctx, pk)
            v_m1 = mutated_verify(s, inp.message, sig, inp.ctx, pk, "le64_u64_trunc")
            v_m2 = mutated_verify(s, inp.message, sig, inp.ctx, pk, "le64_x86_wrap")
            assert v_ref
            m1_pass += int(v_m1)
            m2_pass += int(v_m2)
            print(f"official_vec_{idx} (state_ctr={inp.state_ctr}, leaf_depth={ld}): ref={v_ref} le64_u64_trunc={v_m1} le64_x86_wrap={v_m2}")
        print(f"official_vectors_passed: le64_u64_trunc={m1_pass}/6 le64_x86_wrap={m2_pass}/6")

        sk_ux255 = gtv.SIGNATURES_VALID_TEST_VEC_INPUTS[4].seckey
        pk_ux255 = s.shrincs_pubkey_from_seckey(sk_ux255)
        for ctr in (62, 63):
            sig = s.shrincs_sign(b"hello", b"", sk_ux255, ctr, None)
            ld = 255 - sig[0]
            v_ref = s.shrincs_verify(b"hello", sig, b"", pk_ux255)
            v_m1 = mutated_verify(s, b"hello", sig, b"", pk_ux255, "le64_u64_trunc")
            v_m2 = mutated_verify(s, b"hello", sig, b"", pk_ux255, "le64_x86_wrap")
            print(f"uxmss255_ctr_{ctr} (leaf_depth={ld}, leaf_index=1): ref={v_ref} le64_u64_trunc={v_m1} le64_x86_wrap={v_m2}")
    finally:
        if impl_tmp and os.path.exists(impl_path):
            os.remove(impl_path)
        if gtv_tmp and os.path.exists(gtv_path):
            os.remove(gtv_path)


if __name__ == "__main__":
    main()
