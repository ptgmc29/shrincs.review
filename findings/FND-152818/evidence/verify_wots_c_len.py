#!/usr/bin/env python3
"""Reproduce FND-152818: wots_c_pubkey_from_sig omits signature length validation.

Loads pinned SHRINCS/shrincs-bip impl/shrincs.py (commit aba7b302, blob
414ed01cf03ab909cc4c3e1e248b890a33d9b04b), verifies its Git blob SHA-1, and
demonstrates that direct calls to wots_c_pubkey_from_sig:
  1. Return the exact valid 16-byte public key on oversized signatures (518 B).
  2. Return a non-None 16-byte recovered key without raising on empty (0 B),
     1-byte, 2-byte, and 513-byte truncated signatures whenever counter 0
     satisfies constant-sum 240, colliding b"", b"\x00", and b"\x00\x00" to
     the exact same 16-byte digest.
"""
import argparse
import hashlib
import importlib.util
import os
import tempfile
import urllib.request

PINNED_URL = (
    "https://raw.githubusercontent.com/SHRINCS/shrincs-bip/"
    "aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py"
)
EXPECTED_BLOB = "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"


def git_blob_sha1(data: bytes) -> str:
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def load_impl(path: str | None):
    tmp = None
    if path is None:
        fd, tmp = tempfile.mkstemp(suffix="_shrincs.py")
        os.close(fd)
        urllib.request.urlretrieve(PINNED_URL, tmp)
        path = tmp
    with open(path, "rb") as f:
        blob = git_blob_sha1(f.read())
    assert blob == EXPECTED_BLOB, f"blob mismatch: {blob} != {EXPECTED_BLOB}"
    spec = importlib.util.spec_from_file_location("shrincs_pinned", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if tmp and os.path.exists(tmp):
        os.remove(tmp)
    return mod, blob


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--impl", default=None)
    args = ap.parse_args()

    s, blob = load_impl(args.impl)
    sk_seed = bytes(range(16))
    pk_seed = bytes(range(16, 32))
    md0 = None
    found_n = None
    for n in range(1000):
        cand = s.sha256(f"test-{n}".encode())
        if s.wots_c_map_digest(pk_seed, cand, 254, 1, 0) is not None:
            md0 = cand
            found_n = n
            break
    assert md0 is not None

    pk = s.wots_c_pubkey_gen(sk_seed, pk_seed, 254, 1, 0, 1)
    sig = s.wots_c_sign(md0, sk_seed, pk_seed, 254, 1, 0, 1)
    expected_len = 2 + s.WOTS_C_CHAINS_SIZE

    print(f"blob={blob}")
    print(f"counter0_digest_n={found_n} md0={md0.hex()}")
    print(f"expected_len={expected_len} len(sig)={len(sig)} counter={s.from_bytes(sig[:2])}")
    print(f"valid_514B_matches_pk={s.wots_c_pubkey_from_sig(sig, md0, pk_seed, 254, 1) == pk}")
    oversized = sig + b"\xde\xad\xbe\xef"
    print(
        f"oversized_{len(oversized)}B_matches_pk="
        f"{s.wots_c_pubkey_from_sig(oversized, md0, pk_seed, 254, 1) == pk}"
    )

    outs = {}
    for slen in (0, 1, 2, 513):
        out = s.wots_c_pubkey_from_sig(sig[:slen], md0, pk_seed, 254, 1)
        outs[slen] = out
        print(f"short_{slen}B: non_none={out is not None} recovered={out.hex() if out else None}")
    print(f"empty_1B_2B_identical={outs[0] == outs[1] == outs[2]}")


if __name__ == "__main__":
    main()
