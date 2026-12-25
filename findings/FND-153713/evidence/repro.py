#!/usr/bin/env python3
"""Clean-room probe for FND-153713 against pinned SHRINCS/shrincs-bip impl/shrincs.py.

Usage:
  python3 repro.py /path/to/shrincs-bip
  python3 -O repro.py /path/to/shrincs-bip
"""
import hashlib
import pathlib
import sys

EXPECTED_BLOB_SHA1 = "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"


def git_blob_sha1(path: pathlib.Path) -> str:
    data = path.read_bytes()
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python3 [-O] repro.py /path/to/shrincs-bip")
    repo = pathlib.Path(sys.argv[1])
    impl_path = repo / "impl" / "shrincs.py"
    actual = git_blob_sha1(impl_path)
    assert actual == EXPECTED_BLOB_SHA1, f"blob mismatch: {actual} != {EXPECTED_BLOB_SHA1}"

    sys.path.insert(0, str(repo))
    from impl import shrincs

    sk, pk = shrincs.shrincs_keygen(bytes(range(48)), bytes([shrincs.FXMSS_SHAPE_UNBALANCED, 2]))
    sk_seed, sk_prf, pk_seed, sl_root = sk[0:16], sk[16:32], sk[32:48], sk[48:64]

    # Outer wrappers reject len(ctx) == 256 cleanly
    assert shrincs.shrincs_sign(b"msg", b"a" * 256, sk, None, None) == shrincs.Err(shrincs.ContextTooLong())
    sig255 = shrincs.shrincs_sign(b"msg", b"a" * 255, sk, None, None)
    assert shrincs.shrincs_verify(b"msg", sig255, b"a" * 255, pk) is True
    assert shrincs.shrincs_verify(b"msg", sig255, b"a" * 256, pk) is False

    # Direct slh_dsa_sign / slh_dsa_verify succeed at 255 bytes
    slh255 = shrincs.slh_dsa_sign(b"msg", b"a" * 255, sk_seed, sk_prf, pk_seed, sl_root, None)
    assert shrincs.slh_dsa_verify(b"msg", slh255, b"a" * 255, pk_seed, sl_root) is True

    # Direct slh_dsa_sign / slh_dsa_verify crash at 256 bytes (AssertionError default, OverflowError -O)
    expected_exc = AssertionError if __debug__ else OverflowError
    for name, fn in [
        ("slh_dsa_sign(ctx=256)", lambda: shrincs.slh_dsa_sign(b"msg", b"a" * 256, sk_seed, sk_prf, pk_seed, sl_root, None)),
        ("slh_dsa_verify(valid_sig, ctx=256)", lambda: shrincs.slh_dsa_verify(b"msg", slh255, b"a" * 256, pk_seed, sl_root)),
        ("slh_dsa_verify(empty_sig, ctx=256)", lambda: shrincs.slh_dsa_verify(b"msg", b"", b"a" * 256, pk_seed, sl_root)),
    ]:
        try:
            fn()
            raise SystemExit(f"UNEXPECTED SUCCESS for {name}")
        except expected_exc as exc:
            print(f"CONFIRMED {name} -> {type(exc).__name__}: {exc!r}")


if __name__ == "__main__":
    main()
