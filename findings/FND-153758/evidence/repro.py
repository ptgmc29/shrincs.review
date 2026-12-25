#!/usr/bin/env python3
"""Clean-room probe for FND-153758 against pinned SHRINCS/shrincs-bip impl/shrincs.py.

Usage:
  python3 repro.py /path/to/shrincs-bip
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
        raise SystemExit("Usage: python3 repro.py /path/to/shrincs-bip")
    repo = pathlib.Path(sys.argv[1])
    impl_path = repo / "impl" / "shrincs.py"
    actual = git_blob_sha1(impl_path)
    assert actual == EXPECTED_BLOB_SHA1, f"blob mismatch: {actual} != {EXPECTED_BLOB_SHA1}"

    sys.path.insert(0, str(repo))
    from impl import shrincs

    sk_seed = bytes(range(16))
    pk_seed = bytes(range(16, 32))
    md = bytes(range(32))
    node_h, node_i = 254, 1

    real_pk = shrincs.wots_c_pubkey_gen(sk_seed, pk_seed, node_h, node_i, shrincs.FXMSS_SHAPE_UNBALANCED, 2)
    real_sig = shrincs.wots_c_sign(md, sk_seed, pk_seed, node_h, node_i, shrincs.FXMSS_SHAPE_UNBALANCED, 2)
    assert len(real_sig) == 514
    assert shrincs.wots_c_pubkey_from_sig(real_sig, md, pk_seed, node_h, node_i) == real_pk

    # Short signatures silently return 16-byte digests
    for sz in (2, 10, 100, 513):
        out = shrincs.wots_c_pubkey_from_sig(real_sig[:sz], md, pk_seed, node_h, node_i)
        assert isinstance(out, bytes) and len(out) == 16 and out != real_pk
        print(f"len={sz:3d}: returned bogus 16B digest {out.hex()}")

    # Overlong signatures silently ignore trailing bytes and match real_pk
    for extra in (1, 86):
        out = shrincs.wots_c_pubkey_from_sig(real_sig + b"\xff" * extra, md, pk_seed, node_h, node_i)
        assert out == real_pk
        print(f"len={514+extra:3d}: returned real_pk {out.hex()} (trailing {extra}B ignored)")

    # 0-byte empty signature returns a 16-byte digest when counter 0 is valid
    md_c0 = shrincs.sha256(bytes([21]))
    out0 = shrincs.wots_c_pubkey_from_sig(b"", md_c0, pk_seed, node_h, node_i)
    assert isinstance(out0, bytes) and len(out0) == 16
    print(f"len=  0 (b''): returned 16B digest {out0.hex()} for counter=0 message")


if __name__ == "__main__":
    main()
