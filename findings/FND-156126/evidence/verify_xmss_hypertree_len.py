#!/usr/bin/env python3
"""Reproducer for FND-156126: omitted length checks in xmss_pubkey_from_sig, xmss_sign, and hypertree_sign.

Usage:
  python3 verify_xmss_hypertree_len.py [path/to/shrincs.py]

Defaults to impl/shrincs.py from a pinned SHRINCS/shrincs-bip checkout if present,
or set SHRINCS_PY env var to the path of impl/shrincs.py.
"""
import hashlib
import importlib.util
import os
import pathlib
import sys


def load_shrincs(path: pathlib.Path):
    data = path.read_bytes()
    blob = hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
    spec = importlib.util.spec_from_file_location("shrincs_pinned", path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod, blob


def main():
    if len(sys.argv) > 1:
        py_path = pathlib.Path(sys.argv[1])
    elif os.environ.get("SHRINCS_PY"):
        py_path = pathlib.Path(os.environ["SHRINCS_PY"])
    else:
        py_path = pathlib.Path("impl/shrincs.py")

    s, blob = load_shrincs(py_path)
    print(f"blob={blob}")
    print(f"SPHX_XMSS_SIGNATURE_SIZE={s.SPHX_XMSS_SIGNATURE_SIZE}")
    print(f"HYPERTREE_SIGNATURE_SIZE={s.HYPERTREE_SIGNATURE_SIZE}")

    sk_seed = bytes([0x01]) * 16
    pk_seed = bytes([0x02]) * 16
    msg_1b = b"\xaa"
    msg_16b = b"\xaa" + bytes(15)
    msg_17b = msg_16b + b"\xff"

    # 1. xmss_sign message length checks
    xs_1 = s.xmss_sign(msg_1b, sk_seed, 0, pk_seed, 0, 0)
    xs_16 = s.xmss_sign(msg_16b, sk_seed, 0, pk_seed, 0, 0)
    xs_17 = s.xmss_sign(msg_17b, sk_seed, 0, pk_seed, 0, 0)
    print(f"xmss_sign len(xs_16)={len(xs_16)}")
    print(f"xmss_sign(1B) == xmss_sign(16B zero-padded): {xs_1 == xs_16}")
    print(f"xmss_sign(17B) == xmss_sign(16B zero-padded): {xs_17 == xs_16}")

    # 2. xmss_pubkey_from_sig signature and message length checks
    expected_root = s.xmss_node(sk_seed, 0, s.SPHX_XMSS_HEIGHT, pk_seed, 0, 0)
    valid_root = s.xmss_pubkey_from_sig(0, xs_16, msg_16b, pk_seed, 0, 0)
    print(f"xmss_pubkey_from_sig valid (704 B): matches xmss_node={valid_root == expected_root}")

    for label, sig in [
        ("oversized 705 B (+aa)", xs_16 + b"\xaa"),
        ("oversized 708 B (+deadbeef)", xs_16 + b"\xde\xad\xbe\xef"),
        ("oversized 804 B (+100xaa)", xs_16 + b"\xaa" * 100),
    ]:
        got = s.xmss_pubkey_from_sig(0, sig, msg_16b, pk_seed, 0, 0)
        print(f"xmss_pubkey_from_sig {label}: matches xmss_node={got == expected_root}")

    for label, sig in [
        ("short 0 B", b""),
        ("short 1 B", b"\x00"),
        ("short 559 B", xs_16[:559]),
        ("short 560 B", xs_16[:560]),
        ("short 703 B", xs_16[:703]),
    ]:
        got = s.xmss_pubkey_from_sig(0, sig, msg_16b, pk_seed, 0, 0)
        print(f"xmss_pubkey_from_sig {label}: no exception, matches xmss_node={got == expected_root}, root={got.hex()}")

    r_m1 = s.xmss_pubkey_from_sig(0, xs_16, msg_1b, pk_seed, 0, 0)
    r_m17 = s.xmss_pubkey_from_sig(0, xs_16, msg_17b, pk_seed, 0, 0)
    print(f"xmss_pubkey_from_sig(msg 1B) == expected_root: {r_m1 == expected_root}")
    print(f"xmss_pubkey_from_sig(msg 17B) == expected_root: {r_m17 == expected_root}")

    # 3. hypertree_sign message length checks
    ht_1 = s.hypertree_sign(msg_1b, sk_seed, pk_seed, 0, 0)
    ht_16 = s.hypertree_sign(msg_16b, sk_seed, pk_seed, 0, 0)
    ht_17 = s.hypertree_sign(msg_17b, sk_seed, pk_seed, 0, 0)
    print(f"hypertree_sign len(ht_16)={len(ht_16)}")
    print(f"hypertree_sign(1B) == hypertree_sign(16B zero-padded): {ht_1 == ht_16}")
    print(f"hypertree_sign(17B) == hypertree_sign(16B zero-padded): {ht_17 == ht_16}")


if __name__ == "__main__":
    main()
