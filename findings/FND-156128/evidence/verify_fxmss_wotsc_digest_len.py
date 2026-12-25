#!/usr/bin/env python3
"""Reproducer for FND-156128: omitted message_digest length checks in stateful WOTS+C/FXMSS routines.

Usage:
  python3 verify_fxmss_wotsc_digest_len.py [path/to/shrincs.py]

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

    sk_seed = bytes([0x01]) * 16
    pk_seed = bytes([0x02]) * 16
    node_height = 254
    node_index = 1
    tree_shape = s.FXMSS_SHAPE_UNBALANCED
    tree_depth = 1

    expected_wots_pk = s.wots_c_pubkey_gen(sk_seed, pk_seed, node_height, node_index, tree_shape, tree_depth)
    expected_fxmss_root = s.fxmss_node(sk_seed, 0, s.FXMSS_HEIGHT, pk_seed, tree_shape, tree_depth)

    cases = [
        ("empty 0 B", b""),
        ("short 1 B", b"\xbb"),
        ("short 31 B", b"\xbb" * 31),
        ("valid 32 B", b"\xbb" * 32),
        ("overlong 33 B", b"\xbb" * 32 + b"\xff"),
        ("overlong 100 B", b"\xbb" * 100),
    ]

    print("=== wots_c_grind_to_constant_sum / wots_c_map_digest / wots_c_sign ===")
    for label, digest in cases:
        grind = s.wots_c_grind_to_constant_sum(pk_seed, digest, node_height, node_index)
        assert not isinstance(grind, s.Err)
        ctr, idxs = grind
        mapped = s.wots_c_map_digest(pk_seed, digest, node_height, node_index, ctr)
        wsig = s.wots_c_sign(digest, sk_seed, pk_seed, node_height, node_index, tree_shape, tree_depth)
        assert isinstance(wsig, bytes)
        recovered = s.wots_c_pubkey_from_sig(wsig, digest, pk_seed, node_height, node_index)
        print(
            f"  {label}: counter={ctr}, sum={sum(idxs)}, map_non_none={mapped is not None}, "
            f"wots_sig_len={len(wsig)}, verifies={recovered == expected_wots_pk}"
        )

    print("=== fxmss_sign / fxmss_pubkey_from_sig ===")
    for label, digest in cases:
        fsig = s.fxmss_sign(digest, sk_seed, node_index, node_height, pk_seed, tree_shape, tree_depth)
        assert isinstance(fsig, bytes)
        root = s.fxmss_pubkey_from_sig(node_index, node_height, fsig, digest, pk_seed)
        print(
            f"  {label}: fxmss_sig_len={len(fsig)}, verifies={root == expected_fxmss_root}"
        )


if __name__ == "__main__":
    main()
