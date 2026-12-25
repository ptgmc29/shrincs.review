#!/usr/bin/env python3
"""Reproduce FND-152495: hypertree_verify omits runtime signature length check.

Loads the pinned SHRINCS/shrincs-bip impl/shrincs.py (commit aba7b302, blob
414ed01cf03ab909cc4c3e1e248b890a33d9b04b) either from --impl <path> or by
fetching the commit-pinned raw URL into a temporary file, verifies its Git
blob SHA-1, and tests hypertree_verify on valid, oversized, and truncated
signatures.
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
    ap.add_argument("--impl", default=None, help="Path to pinned impl/shrincs.py")
    args = ap.parse_args()

    s, blob = load_impl(args.impl)
    sk_seed = bytes(range(16))
    pk_seed = bytes(range(16, 32))
    msg = bytes(range(32, 48))
    tree_index = 0
    leaf_index = 0

    sl_root = s.xmss_node(sk_seed, 0, s.SPHX_XMSS_HEIGHT, pk_seed, s.SPHX_LAYER_COUNT - 1, 0)
    sig = s.hypertree_sign(msg, sk_seed, pk_seed, tree_index, leaf_index)

    print(f"blob={blob}")
    print(f"HYPERTREE_SIGNATURE_SIZE={s.HYPERTREE_SIGNATURE_SIZE}, len(sig)={len(sig)}")
    print(f"valid sig (3520 B): {s.hypertree_verify(msg, sig, pk_seed, tree_index, leaf_index, sl_root)}")
    oversized = sig + b"\xde\xad\xbe\xef"
    print(
        f"oversized sig ({len(oversized)} B, +deadbeef): "
        f"{s.hypertree_verify(msg, oversized, pk_seed, tree_index, leaf_index, sl_root)}"
    )

    for short_len in (0, 1, 703, 704, 3504, 3519):
        short_sig = sig[:short_len]
        vs_real = s.hypertree_verify(msg, short_sig, pk_seed, tree_index, leaf_index, sl_root)
        m = msg
        ti, li = tree_index, leaf_index
        for j in range(s.SPHX_LAYER_COUNT):
            lsig = short_sig[j * s.SPHX_XMSS_SIGNATURE_SIZE : (j + 1) * s.SPHX_XMSS_SIGNATURE_SIZE]
            m = s.xmss_pubkey_from_sig(li, lsig, m, pk_seed, j, ti)
            li = ti % (2**s.SPHX_XMSS_HEIGHT)
            ti >>= s.SPHX_XMSS_HEIGHT
        vs_recovered = s.hypertree_verify(msg, short_sig, pk_seed, tree_index, leaf_index, m)
        print(
            f"short sig ({short_len} B): vs real sl_root={vs_real}, "
            f"no exception, recovered root={m.hex()}, vs recovered root={vs_recovered}"
        )


if __name__ == "__main__":
    main()
