#!/usr/bin/env python3
"""Clean-room source coverage audit for FND-154163 (TASK-933769).

Usage:
  python3 repro.py /path/to/test_verify.c /path/to/tests.c
"""
import hashlib
import pathlib
import re
import sys

EXPECTED_TV = "1fb434483a53abc660fb0ad4d2fd02f4a6713806"
EXPECTED_TC = "d6e5dcc2728174aebed50d5a26c335980b8f4d4a"


def git_blob_sha1(path: pathlib.Path) -> str:
    data = path.read_bytes()
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit("Usage: python3 repro.py test_verify.c tests.c")
    tv_p, tc_p = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    assert git_blob_sha1(tv_p) == EXPECTED_TV
    assert git_blob_sha1(tc_p) == EXPECTED_TC

    tv_lines = tv_p.read_text(encoding="utf-8").splitlines()
    calls = [(i, l.strip()) for i, l in enumerate(tv_lines, 1) if "secp521r1_schnorrsig_verify(" in l]
    pos = [c for c in calls if "== 1" in c[1]]
    neg = [c for c in calls if "== 0" in c[1]]
    assert len(calls) == 9 and len(pos) == 8 and len(neg) == 1
    assert neg[0][0] == 243 and "sig132[131] ^= 1" in tv_lines[241]

    # Verify 0x7e / reserved-bit loop only calls ec_pubkey_parse
    loop_block = "\n".join(tv_lines[855:863])
    assert "secp521r1_ec_pubkey_parse" in loop_block
    assert "secp521r1_schnorrsig_verify" not in loop_block
    assert "sig132[0]" not in tv_p.read_text(encoding="utf-8")
    assert "secp521r1_schnorrsig_verify" not in tc_p.read_text(encoding="utf-8")

    print(f"CONFIRMED test_verify.c: {len(calls)} schnorrsig_verify calls ({len(pos)} positive, {len(neg)} negative at L243 mutating sig132[131])")
    print("CONFIRMED: 0 mutations of sig132[0] / 0x7e reserved bits tested against secp521r1_schnorrsig_verify")


if __name__ == "__main__":
    main()
