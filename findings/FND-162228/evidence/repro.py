#!/usr/bin/env python3
"""Verification script for FND-162228 against pinned shrincsnet/bdk-dev blobs."""
import hashlib
import os
import sys

BDK_ROOT = "/tmp/hunt/bdk-dev"
EXPECTED_BLOBS = {
    "src/shrincs/verify.rs": "65cf6b778df5f0a9b7d2ba64efe7195a052230d5",
    "src/shrincs/sighash.rs": "7ae0056f1f21b005f37f6477382342f3b8c001c3",
}


def git_blob_sha1(data: bytes) -> str:
    hdr = f"blob {len(data)}\0".encode()
    return hashlib.sha1(hdr + data).hexdigest()


def verify_source_lines():
    for rel, expected_sha in EXPECTED_BLOBS.items():
        path = os.path.join(BDK_ROOT, rel)
        raw = open(path, "rb").read()
        actual_sha = git_blob_sha1(raw)
        assert actual_sha == expected_sha, f"{rel}: {actual_sha} != {expected_sha}"
        print(f"OK blob {rel}: {actual_sha}")

    verify_lines = open(os.path.join(BDK_ROOT, "src/shrincs/verify.rs")).read().splitlines()
    sighash_lines = open(os.path.join(BDK_ROOT, "src/shrincs/sighash.rs")).read().splitlines()

    # Verify VerifyError::Sighash and From<SighashError>
    assert "Sighash(SighashError)," in verify_lines[28]
    assert "impl From<SighashError> for VerifyError" in verify_lines[92]
    # Verify verify_mux_input only checks prevouts.get(input_index), not prevouts.len() == tx.input.len()
    header_slice = "\n".join(verify_lines[122:180])
    assert "prevouts\n        .get(input_index)" in header_slice
    assert "prevouts.len()" not in header_slice
    # Verify both Schnorr (L197) and Shrincs (L214) arms swallow mux_sighash Err via .ok()?
    assert ".ok()?" in verify_lines[196], f"L197={verify_lines[196]!r}"
    assert ".ok()?" in verify_lines[213], f"L214={verify_lines[213]!r}"
    # Verify sigops_budget debit follows match key and precedes !valid -> InvalidSignature(i)
    assert "sigops_budget -= SIGOPS_COST;" in verify_lines[223]
    assert "return Err(VerifyError::InvalidSignature(i));" in verify_lines[228]
    # Verify mux_sighash maps taproot_encode_signing_data_to errors to SighashError::Unsignable
    assert ".map_err(|_| SighashError::Unsignable)?;" in sighash_lines[69]
    print("OK all source assertions matched pinned line numbers")


def simulate_verify_mux_input(num_inputs: int, num_outputs: int, input_index: int, prevouts_len: int, sighash_type: str, key_kind: str):
    """Exact control-flow model of src/shrincs/verify.rs L123-231 + src/shrincs/sighash.rs L49-71."""
    if input_index >= num_inputs:
        return ("Err", f"VerifyError::Sighash(InputIndexOutOfRange({input_index}))")
    if input_index >= prevouts_len:
        return ("Err", f"VerifyError::Sighash(MissingPrevout({input_index}))")

    # mux_sighash (sighash.rs L49-71) via Prevouts::All(prevouts)
    def mux_sighash():
        if sighash_type in ("Default", "All", "None", "Single") and prevouts_len != num_inputs:
            return ("Err", "SighashError::Unsignable")
        if sighash_type in ("Single", "SinglePlusAnyoneCanPay") and input_index >= num_outputs:
            return ("Err", "SighashError::Unsignable")
        return ("Ok", b"\xaa" * 32)

    # Both MuxKey::Schnorr (L197) and MuxKey::Shrincs (L214) do mux_sighash(...).ok()?
    res = mux_sighash()
    valid = res[0] == "Ok"
    if not valid:
        return ("Err", "VerifyError::InvalidSignature(0)")
    return ("Ok", f"MuxSpend({key_kind})")


def main():
    if os.path.isdir(BDK_ROOT):
        verify_source_lines()
    else:
        print("NOTE: /tmp/hunt/bdk-dev not present; running control-flow model only", file=sys.stderr)

    # Case 1: Truncated prevouts slice (2 inputs, 1 prevout, verifying input 0)
    for kind in ("Schnorr", "Shrincs"):
        got = simulate_verify_mux_input(2, 1, 0, 1, "All", kind)
        assert got == ("Err", "VerifyError::InvalidSignature(0)"), got
        print(f"Case 1 ({kind}, truncated prevouts): got {got} (expected Sighash(Unsignable))")

    # Case 2: Out-of-range SIGHASH_SINGLE (2 inputs, 1 output, verifying input 1)
    for kind in ("Schnorr", "Shrincs"):
        got = simulate_verify_mux_input(2, 1, 1, 2, "Single", kind)
        assert got == ("Err", "VerifyError::InvalidSignature(0)"), got
        print(f"Case 2 ({kind}, SIGHASH_SINGLE oob): got {got} (expected Sighash(Unsignable))")

    # Matched control: prevouts.get(input_index) fails early when input_index >= prevouts.len()
    ctrl = simulate_verify_mux_input(2, 1, 1, 1, "All", "Shrincs")
    assert ctrl == ("Err", "VerifyError::Sighash(MissingPrevout(1))"), ctrl
    print(f"Control (missing prevout at input_index=1): got {ctrl}")


if __name__ == "__main__":
    main()
