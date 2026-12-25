#!/usr/bin/env python3
"""Reproduce FND-152874: wots_tw_pubkey_from_sig and wots_tw_sign omit length checks.

Loads pinned SHRINCS/shrincs-bip impl/shrincs.py (commit aba7b302, blob
414ed01cf03ab909cc4c3e1e248b890a33d9b04b), verifies its Git blob SHA-1, and
demonstrates on direct calls that:
  1. wots_tw_sign and wots_tw_pubkey_from_sig collide 1-byte, 16-byte, and
     18-byte messages to identical 560-byte signatures and public keys because
     wots_tw_message_to_indexes calls base_2b without checking len(message) == 16.
  2. wots_tw_pubkey_from_sig recovers the exact valid public key on a 564-byte
     oversized signature and silently hashes empty/truncated slices on 0-byte
     and 559-byte signatures without raising an error.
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
    msg16 = b"\xab" + b"\x00" * 15
    msg1 = b"\xab"
    msg18 = msg16 + b"\xff\xff"

    pk = s.wots_tw_pubkey_gen(sk_seed, pk_seed, 0, 0, 0)
    sig16 = s.wots_tw_sign(msg16, sk_seed, pk_seed, 0, 0, 0)
    sig1 = s.wots_tw_sign(msg1, sk_seed, pk_seed, 0, 0, 0)
    sig18 = s.wots_tw_sign(msg18, sk_seed, pk_seed, 0, 0, 0)

    print(f"blob={blob}")
    print(f"WOTS_TW_CHAINS_SIZE={s.WOTS_TW_CHAINS_SIZE} len(sig16)={len(sig16)}")
    print(f"sig_16B_equals_sig_1B={sig16 == sig1}")
    print(f"sig_16B_equals_sig_18B={sig16 == sig18}")
    print(f"verify_valid_560B={s.wots_tw_pubkey_from_sig(sig16, msg16, pk_seed, 0, 0, 0) == pk}")
    print(f"verify_oversized_564B={s.wots_tw_pubkey_from_sig(sig16 + b'\xde\xad\xbe\xef', msg16, pk_seed, 0, 0, 0) == pk}")
    print(f"verify_short_1B_msg={s.wots_tw_pubkey_from_sig(sig16, msg1, pk_seed, 0, 0, 0) == pk}")
    print(f"verify_over_18B_msg={s.wots_tw_pubkey_from_sig(sig16, msg18, pk_seed, 0, 0, 0) == pk}")
    print(f"verify_empty_0B_sig_recovered={s.wots_tw_pubkey_from_sig(b'', msg16, pk_seed, 0, 0, 0).hex()}")
    print(f"verify_short_559B_sig_recovered={s.wots_tw_pubkey_from_sig(sig16[:559], msg16, pk_seed, 0, 0, 0).hex()}")


if __name__ == "__main__":
    main()
