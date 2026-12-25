"""Clean-room reproduction for FND-156369:
Verifies that fors_sign and fors_pubkey_from_sig in SHRINCS/shrincs-bip
impl/shrincs.py (commit aba7b302, blob 414ed01cf03ab909cc4c3e1e248b890a33d9b04b)
omit runtime byte-length checks on message_digest (17 B) and signature (2240 B).
"""

import hashlib
import importlib.util
import pathlib
import sys


def load_shrincs(path: pathlib.Path):
    raw = path.read_bytes()
    blob = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
    spec = importlib.util.spec_from_file_location("shrincs", str(path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod, blob


def main() -> int:
    shrincs_path = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path("impl/shrincs.py")
    mod, blob = load_shrincs(shrincs_path)

    print(f"blob={blob}")
    print(f"SPHX_FORS_HEIGHT={mod.SPHX_FORS_HEIGHT}")
    print(f"SPHX_FORS_COUNT={mod.SPHX_FORS_COUNT}")
    print(f"FORS_DIGEST_SIZE={mod.FORS_DIGEST_SIZE}")
    print(f"FORS_SIGNATURE_SIZE={mod.FORS_SIGNATURE_SIZE}")
    print(f"SPHX_SIGNATURE_SIZE={mod.SPHX_SIGNATURE_SIZE}")

    sk_seed = bytes(range(16))
    pk_seed = bytes(range(16, 32))
    layer = 0
    tree_address = 0
    keypair_index = 0

    roots = [
        mod.fors_node(sk_seed, i, mod.SPHX_FORS_HEIGHT, pk_seed, layer, tree_address, keypair_index)
        for i in range(mod.SPHX_FORS_COUNT)
    ]
    expected_pk = mod.T_k(pk_seed, mod.ForsRoots(layer, tree_address, keypair_index), mod.concat(roots))
    print(f"expected_pk={expected_pk.hex()}")

    md_0 = b""
    md_1 = b"\xab"
    md_16 = b"\xab" + bytes(15)
    md_17_pad = b"\xab" + bytes(16)
    md_17_zero = bytes(17)
    md_18 = b"\xab" + bytes(16) + b"\xff"
    md_32 = b"\xab" + bytes(16) + b"\xff" * 15

    sig_17 = mod.fors_sign(md_17_pad, sk_seed, pk_seed, layer, tree_address, keypair_index)
    sig_0 = mod.fors_sign(md_0, sk_seed, pk_seed, layer, tree_address, keypair_index)
    sig_17_zero = mod.fors_sign(md_17_zero, sk_seed, pk_seed, layer, tree_address, keypair_index)

    print(f"fors_sign len(sig_17)={len(sig_17)}")
    print(f"fors_sign(0B) == fors_sign(17B zeros): {sig_0 == sig_17_zero}")
    for label, md in [
        ("1B (0xab)", md_1),
        ("16B (0xab + 15x00)", md_16),
        ("18B (17B + 0xff)", md_18),
        ("32B (17B + 15xff)", md_32),
    ]:
        s = mod.fors_sign(md, sk_seed, pk_seed, layer, tree_address, keypair_index)
        print(f"fors_sign({label}) == fors_sign(17B zero-padded): {s == sig_17}")

    pk_valid = mod.fors_pubkey_from_sig(sig_17, md_17_pad, pk_seed, layer, tree_address, keypair_index)
    print(f"fors_pubkey_from_sig valid (2240 B, 17 B): matches expected_pk={pk_valid == expected_pk}")
    pk_0 = mod.fors_pubkey_from_sig(sig_0, md_0, pk_seed, layer, tree_address, keypair_index)
    print(f"fors_pubkey_from_sig(sig_0, 0B) == expected_pk: {pk_0 == expected_pk}")
    for label, md in [
        ("1B (0xab)", md_1),
        ("16B (0xab + 15x00)", md_16),
        ("18B (17B + 0xff)", md_18),
        ("32B (17B + 15xff)", md_32),
    ]:
        pk = mod.fors_pubkey_from_sig(sig_17, md, pk_seed, layer, tree_address, keypair_index)
        print(f"fors_pubkey_from_sig(sig_17, {label}) == expected_pk: {pk == expected_pk}")

    for label, extra in [
        ("2241 B (+aa)", b"\xaa"),
        ("2244 B (+deadbeef)", bytes.fromhex("deadbeef")),
        ("2340 B (+100xaa)", b"\xaa" * 100),
    ]:
        pk = mod.fors_pubkey_from_sig(sig_17 + extra, md_17_pad, pk_seed, layer, tree_address, keypair_index)
        print(f"fors_pubkey_from_sig oversized {label}: matches expected_pk={pk == expected_pk}")

    for n in (0, 1, 16, 223, 224, 2239):
        pk = mod.fors_pubkey_from_sig(sig_17[:n], md_17_pad, pk_seed, layer, tree_address, keypair_index)
        print(f"fors_pubkey_from_sig short {n} B: no exception, matches expected_pk={pk == expected_pk}, pk={pk.hex()}")

    print(f"slh_dsa_verify(5775 B): {mod.slh_dsa_verify(b'msg', bytes(mod.SPHX_SIGNATURE_SIZE - 1), b'', pk_seed, expected_pk)}")
    print(f"slh_dsa_verify(5777 B): {mod.slh_dsa_verify(b'msg', bytes(mod.SPHX_SIGNATURE_SIZE + 1), b'', pk_seed, expected_pk)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
