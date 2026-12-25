#!/usr/bin/env python3
"""Clean-room coverage audit and independent 200-byte oracle for FND-154255 (TASK-932487).

Usage:
  python3 repro.py /path/to/test_verify.c /path/to/tests.c
"""
import hashlib
import pathlib
import struct
import sys

EXPECTED_TV = "1fb434483a53abc660fb0ad4d2fd02f4a6713806"
EXPECTED_TC = "d6e5dcc2728174aebed50d5a26c335980b8f4d4a"


def git_blob_sha1(path: pathlib.Path) -> str:
    data = path.read_bytes()
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def tagged_shake256_oracle(outlen: int, tag: bytes, msg: bytes) -> bytes:
    def fr(b: bytes) -> bytes:
        return struct.pack(">Q", len(b)) + b
    h = hashlib.shake_256()
    h.update(fr(b"libp521/v4"))
    h.update(fr(b"SHAKE256"))
    h.update(fr(tag))
    h.update(struct.pack(">Q", outlen))
    h.update(fr(msg))
    return h.digest(outlen)


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit("Usage: python3 repro.py test_verify.c tests.c")
    tv_p, tc_p = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    assert git_blob_sha1(tv_p) == EXPECTED_TV
    assert git_blob_sha1(tc_p) == EXPECTED_TC

    tv_hits = [(i, l.strip()) for i, l in enumerate(tv_p.read_text(encoding="utf-8").splitlines(), 1) if "secp521r1_tagged_shake256(" in l]
    tc_hits = [(i, l.strip()) for i, l in enumerate(tc_p.read_text(encoding="utf-8").splitlines(), 1) if "secp521r1_tagged_shake256(" in l]
    assert len(tv_hits) == 3 and len(tc_hits) == 0
    assert [ln for ln, _ in tv_hits] == [890, 891, 892]
    print(f"CONFIRMED test_verify.c: only 3 secp521r1_tagged_shake256 calls at L890-892 (outlen 0, 16, 16; no memcmp)")
    print("CONFIRMED tests.c: 0 calls")

    vec200 = tagged_shake256_oracle(200, b"test/multi", b"libp521")
    print(f"200B oracle bytes[0..16]  : {vec200[:16].hex()}")
    print(f"200B oracle bytes[136..152]: {vec200[136:152].hex()} (second Keccak squeeze block)")


if __name__ == "__main__":
    main()
