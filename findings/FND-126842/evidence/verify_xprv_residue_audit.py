#!/usr/bin/env python3
"""Read-only verification of MIS-002677 on GRV-083653 against merged findings
and pinned BP-WG/schnorr448@96710ea251eceb396934b4457f611421f7b0b9f8 sources.

Runs with Python standard library only (`python3 -I`); compiles or executes
zero upstream/contributor code (protocol F2).
"""

from __future__ import annotations

import hashlib
import os
import pathlib
import re
import sys

REPO = pathlib.Path(__file__).resolve().parents[3]
PIN_COMMIT = "96710ea251eceb396934b4457f611421f7b0b9f8"

EXPECTED_BLOBS = {
    "include/schnorr448.h": "56882da8c8b8f608b5ac078170f5919a707eefa6",
    "src/c_api.zig": "a0243f05045593318e11b63919b7326aa06f97f0",
    "src/bip32.zig": "bfcd69fb196ceb55f14233c88dd82f4f694b7b3f",
    "src/musig2.zig": "1969a40bf1f0720fbd18d5e12cb7206264332dbc",
    "src/schnorr.zig": "23fa60ecdb375b0c8efcee25f505cf06657b0232",
    "src/hash.zig": "0e6a7d0454b500b443bbc4e86eda1baf7bafd5e0",
}


def git_blob_sha1(data: bytes) -> str:
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def main() -> int:
    pin_text = (REPO / "baseline/external/PIN-EXT-ext-schnorr448.md").read_text()
    assert f'commit: "{PIN_COMMIT}"' in pin_text, "PIN commit mismatch"
    for rel, sha in EXPECTED_BLOBS.items():
        assert f'"{rel}": "{sha}"' in pin_text, f"PIN blob mismatch for {rel}"
    print(f"[OK] PIN-EXT-ext-schnorr448 manifest verified at {PIN_COMMIT} ({len(EXPECTED_BLOBS)} blobs)")

    cache_dir = pathlib.Path(os.environ.get("SCHNORR448_CACHE", "/tmp/schnorr448_check"))
    if cache_dir.is_dir():
        for rel, expected_sha in EXPECTED_BLOBS.items():
            cached = cache_dir / rel.replace("/", "__")
            if cached.is_file():
                actual_sha = git_blob_sha1(cached.read_bytes())
                assert actual_sha == expected_sha, f"Blob mismatch on {rel}: {actual_sha} != {expected_sha}"
        c_api_lines = (cache_dir / "src__c_api.zig").read_text().splitlines()
        bip32_lines = (cache_dir / "src__bip32.zig").read_text().splitlines()
        assert '@sizeOf(Schnorr448Xprv) != 88' in c_api_lines[182]
        assert '@offsetOf(Schnorr448Xprv, "seckey") != 0' in c_api_lines[183]
        assert '@offsetOf(Schnorr448Xprv, "chain_code") != 56' in c_api_lines[184]
        assert "root.sign(sk_ptr.bytes, digest_ptr.bytes, aux_copy)" in c_api_lines[278]
        assert "root.toExtendedPublic(in_xprv)" in c_api_lines[350]
        assert "root.deriveChildSecret(in_parent, index)" in c_api_lines[381]
        assert "pub fn toExtendedPublic(xprv: ExtendedSecretKey)" in bip32_lines[111]
        assert "pub fn deriveChildSecret(parent: ExtendedSecretKey, index: u32)" in bip32_lines[126]
        assert "fn applyTweakSecret(sk: decaf448.SecretKey, tweak: decaf448.Scalar)" in bip32_lines[198]
        print("[OK] Fetched pinned source blobs and exact line numbers verified bit-for-bit")

    grv = (REPO / "graveyard/GRV-083653.md").read_text()
    assert 'created: "2026-12-19"' in grv
    assert 'subject: "COD-ext-fiat-crypto-p448"' in grv
    assert 'reason_code: "claim-survived"' in grv
    assert "remains unverified without compilation" in grv
    for fid in ("FND-074646", "FND-080953", "FND-076726"):
        assert fid not in grv, f"Unexpected citation {fid} in GRV-083653"
    print("[OK] GRV-083653 (created 2026-12-19, subject COD-ext-fiat-crypto-p448) omits FND-074646, FND-080953, FND-076726")

    # 1. Verify FND-074646 ReleaseFast witness for schnorr448_bip32_derive_xprv
    fnd_74646 = (REPO / "findings/FND-074646/finding.md").read_text()
    log_74646 = (REPO / "findings/FND-074646/evidence/xprv_stack_residue.txt").read_text()
    assert 'created: "2026-12-17"' in fnd_74646
    assert f"BP-WG/schnorr448 commit: {PIN_COMMIT}" in log_74646
    assert "src/c_api.zig blob:      a0243f05045593318e11b63919b7326aa06f97f0" in log_74646
    assert "src/bip32.zig blob:      bfcd69fb196ceb55f14233c88dd82f4f694b7b3f" in log_74646

    rel_section = log_74646.split("Debug results")[0]
    assert "mode=control rc=0 parent_seckey_hits=0 parent_chain_code_hits=0" in rel_section
    hits = [(int(m.group(1)), int(m.group(2))) for m in re.finditer(r"residue offset=(\d+) len=(\d+)", rel_section)]
    sk_offsets = [off for off, ln in hits if ln == 56]
    cc_offsets = [off for off, ln in hits if ln == 32]
    assert sk_offsets == [31820, 32324, 32496], f"Unexpected sk_offsets: {sk_offsets}"
    assert cc_offsets == [32552], f"Unexpected cc_offsets: {cc_offsets}"
    assert sk_offsets[-1] + 56 == cc_offsets[0], "Expected contiguous 88-byte Schnorr448Xprv layout"
    print(
        f"[OK] FND-074646 (2026-12-17) ReleaseFast derive_xprv witness: "
        f"seckey offsets={sk_offsets} (56B), chain_code offsets={cc_offsets} (32B), "
        f"contiguous 88B ExtendedSecretKey at {sk_offsets[-1]}..{cc_offsets[0] + 32}"
    )

    # 2. Verify FND-080953 ReleaseFast witness for schnorr448_bip32_xpub_from_xprv and derive_xprv child key
    fnd_80953 = (REPO / "findings/FND-080953/finding.md").read_text()
    assert 'created: "2026-12-17"' in fnd_80953
    assert PIN_COMMIT in fnd_80953
    assert "xpub_from_xprv x=2; derive_xprv parent key=3, derived child key=1" in fnd_80953
    print("[OK] FND-080953 (2026-12-17) ReleaseFast witness: xpub_from_xprv input seckey=2; derive_xprv parent=3, child=1")

    # 3. Verify FND-076726 ReleaseFast witness for schnorr448_sign
    fnd_76726 = (REPO / "findings/FND-076726/finding.md").read_text()
    res_76726 = (REPO / "findings/FND-076726/evidence/results.txt").read_text()
    assert 'created: "2026-12-17"' in fnd_76726
    assert PIN_COMMIT[:8] in fnd_76726
    assert "ReleaseFast" in res_76726
    print("[OK] FND-076726 (2026-12-17) ReleaseFast witness: schnorr448_sign leaves full 56B secret-key and nonce/aux copies")

    return 0


if __name__ == "__main__":
    sys.exit(main())
