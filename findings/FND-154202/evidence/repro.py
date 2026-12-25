#!/usr/bin/env python3
"""Clean-room source audit for FND-154202 (TASK-931861).

Usage:
  python3 repro.py /path/to/test_verify.c /path/to/tests.c
"""
import hashlib
import pathlib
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

    sym = "secp521r1_silentpayments_recipient_label_parse"
    tv_hits = [(i, l.strip()) for i, l in enumerate(tv_p.read_text(encoding="utf-8").splitlines(), 1) if sym in l]
    tc_hits = [(i, l.strip()) for i, l in enumerate(tc_p.read_text(encoding="utf-8").splitlines(), 1) if sym in l]
    assert len(tv_hits) == 1 and tv_hits[0][0] == 512 and "== 1" in tv_hits[0][1]
    assert len(tc_hits) == 0
    print(f"CONFIRMED test_verify.c: only 1 call at L{tv_hits[0][0]} (positive == 1); 0 negative calls")
    print("CONFIRMED tests.c: 0 calls")


if __name__ == "__main__":
    main()
