#!/usr/bin/env python3
"""Clean-room probe for FND-153714 against pinned SHRINCS/shrincs-bip.

Usage:
  python3 repro.py /path/to/shrincs-bip
"""
import hashlib
import pathlib
import sys

EXPECTED_IMPL_SHA1 = "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
EXPECTED_GEN_SHA1 = "2dfbbec79496aa958a73889410961f10d1c263a5"


def git_blob_sha1(path: pathlib.Path) -> str:
    data = path.read_bytes()
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python3 repro.py /path/to/shrincs-bip")
    repo = pathlib.Path(sys.argv[1])
    assert git_blob_sha1(repo / "impl" / "shrincs.py") == EXPECTED_IMPL_SHA1
    assert git_blob_sha1(repo / "tools" / "gen_test_vectors.py") == EXPECTED_GEN_SHA1

    sys.path.insert(0, str(repo))
    from impl import shrincs
    import tools.gen_test_vectors as gtv

    # Confirm generator only produces valid vectors (6 rows)
    assert len(gtv.SIGNATURES_VALID_TEST_VEC_INPUTS) == 6
    gen_src = (repo / "tools" / "gen_test_vectors.py").read_text(encoding="utf-8")
    assert "signatures_invalid" not in gen_src

    inp = gtv.SIGNATURES_VALID_TEST_VEC_INPUTS[0]
    sig = shrincs.shrincs_sign(inp.message, inp.ctx, inp.seckey, inp.state_ctr, inp.opt_rand)
    pub = shrincs.shrincs_pubkey_from_seckey(inp.seckey)
    assert shrincs.shrincs_verify(inp.message, sig, inp.ctx, pub) is True

    leaf_height = sig[0]
    leaf_depth = shrincs.FXMSS_HEIGHT - leaf_height
    leaf_index_size = shrincs.ceildiv(min(leaf_depth, shrincs.FXMSS_INDEX_BITS), 8)
    leaf_index = shrincs.from_bytes(sig[17 : 17 + leaf_index_size])
    fxmss_off = 17 + leaf_index_size
    counter = shrincs.from_bytes(sig[fxmss_off : fxmss_off + 2])

    pk_seed, sl_root, sf_root = pub[0:16], pub[16:32], pub[32:48]
    bound_msg = shrincs.to_bytes(0, 1) + shrincs.to_bytes(len(inp.ctx), 1) + inp.ctx + sl_root + inp.message
    md = shrincs.H_msg_sf(sig[1:17], pk_seed, sf_root, leaf_height, leaf_index, bound_msg)
    idxs = shrincs.wots_c_map_digest(pk_seed, md, leaf_height, leaf_index, counter)
    assert idxs is not None and sum(idxs) == shrincs.WOTS_C_CONSTANT_SUM
    print(f"Fixture 1: counter={counter}, sum={sum(idxs)}, d==0={[i for i,d in enumerate(idxs) if d==0]}, d==15={[i for i,d in enumerate(idxs) if d==15]}")

    for label, chain_idx, mask in [("chain0", 0, 0x01), ("digit0_chain1", 1, 0x80), ("digit15_chain16", 16, 0x80)]:
        bad = bytearray(sig)
        bad[fxmss_off + 2 + chain_idx * 16] ^= mask
        bad_b = bytes(bad)
        rec_pk = shrincs.wots_c_pubkey_from_sig(bad_b[fxmss_off : fxmss_off + 2 + 512], md, pk_seed, leaf_height, leaf_index)
        rec_root = shrincs.fxmss_pubkey_from_sig(leaf_index, leaf_height, bad_b[fxmss_off:], md, pk_seed)
        assert rec_pk is not None and rec_root is not None and rec_root != sf_root
        assert shrincs.shrincs_verify(inp.message, bad_b, inp.ctx, pub) is False
        print(f"CONFIRMED {label} (digit={idxs[chain_idx]}): valid counter={counter}, rec_root={rec_root.hex()} != sf_root={sf_root.hex()}, verify=False")


if __name__ == "__main__":
    main()
