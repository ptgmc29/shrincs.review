#!/usr/bin/env python3
"""Reproduce FND-157694 against SHRINCS/shrincs-bip@aba7b302fbd97059a52f06c3feb2acde9d3f56e0.

Verifies:
  1. docs/state.md (blob c3dc47f54d33ac5168f6d693508d196ef92861b4) contains zero
     mentions of `ctx` or `context`, while L16 says "two different messages" and
     L181 says reuse on a 1-UTXO fresh address is "only possible when double-signing
     the same transaction, or replacing an unconfirmed transaction using RBF."
  2. Double-signing the exact same (message, ctx) at state_ctr=0 returns a
     bit-identical 548-byte signature even with distinct opt_rand values
     (confirming SHRINCS.md L1136-1138 and refuting docs/state.md L181).
  3. Signing the exact same 32-byte message under two distinct ctx strings
     (b"tx-spend" vs b"bip322-proof") at state_ctr=0 hits the identical WOTS+C
     leaf (leaf_height=254, leaf_index=1), reveals distinct chain elements on
     31/32 chains, lowers the exposed chain floor sum from 240 to 165 (-75 steps),
     and expands the attacker's forgeable constant-sum digest space from 1 to
     37,076,470,711,273,827,466,178,819 (2^84.94) vectors (84.94 bits lost).
"""

import hashlib
import math
import os
import re
import sys

REPO_DIR = os.environ.get("SHRINCS_BIP_DIR", "/tmp/src/shrincs-bip")
sys.path.insert(0, REPO_DIR)
import impl.shrincs as S  # noqa: E402


def main() -> None:
    state_md = open(os.path.join(REPO_DIR, "docs", "state.md"), encoding="utf-8").read()
    ctx_hits = re.findall(r"\bctx\b|context", state_md, flags=re.IGNORECASE)
    print(f"[0] docs/state.md mentions of 'ctx' or 'context': {len(ctx_hits)}")
    assert len(ctx_hits) == 0

    seed = bytes(range(48))
    sf_structure = bytes([S.FXMSS_SHAPE_UNBALANCED, 4])
    sk, pk = S.shrincs_keygen(seed, sf_structure)
    pk_seed, sl_root, sf_root = pk[0:16], pk[16:32], pk[32:48]
    msg = hashlib.sha256(b"single-utxo-spend-sighash").digest()

    # Part A: deterministic double-signing of identical (message, ctx) at state_ctr=0
    sig_same1 = S.shrincs_sign(msg, b"tx-v1", sk, state_ctr=0, opt_rand=b"\x01" * 16)
    sig_same2 = S.shrincs_sign(msg, b"tx-v1", sk, state_ctr=0, opt_rand=b"\x02" * 16)
    assert isinstance(sig_same1, bytes) and isinstance(sig_same2, bytes)
    assert sig_same1 == sig_same2
    assert S.shrincs_verify(msg, sig_same1, b"tx-v1", pk)
    print("[A] Identical (msg, ctx=b'tx-v1', state_ctr=0) with distinct opt_rand:")
    print(f"    bit_identical={sig_same1 == sig_same2}, len={len(sig_same1)}, "
          f"sha256={hashlib.sha256(sig_same1).hexdigest()}")

    # Part B: identical message, same key, same state_ctr=0, distinct ctx
    ctx1, ctx2 = b"tx-spend", b"bip322-proof"
    sig1 = S.shrincs_sign(msg, ctx1, sk, state_ctr=0, opt_rand=None)
    sig2 = S.shrincs_sign(msg, ctx2, sk, state_ctr=0, opt_rand=None)
    assert isinstance(sig1, bytes) and isinstance(sig2, bytes)
    assert sig1 != sig2
    assert S.shrincs_verify(msg, sig1, ctx1, pk)
    assert S.shrincs_verify(msg, sig2, ctx2, pk)

    def parse_sf(sig: bytes, ctx: bytes):
        leaf_height = sig[0]
        leaf_depth = S.FXMSS_HEIGHT - leaf_height
        R = sig[1:17]
        idx_size = (min(leaf_depth, S.FXMSS_INDEX_BITS) + 7) // 8
        leaf_index = int.from_bytes(sig[17:17 + idx_size], "big")
        fxmss_sig = sig[17 + idx_size:]
        grind_ctr = int.from_bytes(fxmss_sig[:2], "big")
        wots_sig = fxmss_sig[:2 + S.WOTS_C_CHAINS_SIZE]
        auth_path = fxmss_sig[2 + S.WOTS_C_CHAINS_SIZE:]
        bm = bytes([0, len(ctx)]) + ctx + sl_root + msg
        m_digest = S.H_msg_sf(R, pk_seed, sf_root, leaf_height, leaf_index, bm)
        idxs = S.wots_c_map_digest(pk_seed, m_digest, leaf_height, leaf_index, grind_ctr)
        wots_pk = S.wots_c_pubkey_from_sig(wots_sig, m_digest, pk_seed, leaf_height, leaf_index)
        return leaf_height, leaf_index, R, grind_ctr, idxs, wots_pk, auth_path

    lh1, li1, R1, gc1, idxs1, wpk1, ap1 = parse_sf(sig1, ctx1)
    lh2, li2, R2, gc2, idxs2, wpk2, ap2 = parse_sf(sig2, ctx2)
    assert lh1 == lh2 == 254 and li1 == li2 == 1
    assert wpk1 == wpk2 and ap1 == ap2
    target = sum(idxs1)
    assert target == sum(idxs2) == 240

    mins = [min(a, b) for a, b in zip(idxs1, idxs2)]
    diffs = sum(1 for a, b in zip(idxs1, idxs2) if a != b)

    dp = {0: 1}
    for lo in mins:
        ndp = {}
        for s, cnt in dp.items():
            for v in range(lo, 16):
                ns = s + v
                if ns <= target:
                    ndp[ns] = ndp.get(ns, 0) + cnt
        dp = ndp
    forgeable = dp[target]

    dp_tot = {0: 1}
    for _ in range(S.WOTS_C_CHAIN_COUNT):
        ndp = {}
        for s, cnt in dp_tot.items():
            for v in range(16):
                ns = s + v
                if ns <= target:
                    ndp[ns] = ndp.get(ns, 0) + cnt
        dp_tot = ndp
    total_cs = dp_tot[target]

    print(f"[B] Same msg, ctx1={ctx1!r} vs ctx2={ctx2!r}, state_ctr=0:")
    print(f"    same_wots_leaf=(leaf_height={lh1}, leaf_index={li1}), "
          f"wots_pk={wpk1.hex()}, auth_path_identical={ap1 == ap2}")
    print(f"    sig1: R={R1.hex()}, grind_ctr={gc1}, sum={sum(idxs1)}, idxs={idxs1}")
    print(f"    sig2: R={R2.hex()}, grind_ctr={gc2}, sum={sum(idxs2)}, idxs={idxs2}")
    print(f"    distinct_chains={diffs}/{S.WOTS_C_CHAIN_COUNT}")
    print(f"    chain_floor_sum={sum(mins)} (drop={target - sum(mins)} from {target})")
    print(f"    forgeable_vectors={forgeable} (2^{math.log2(forgeable):.2f})")
    print(f"    total_cs_vectors={total_cs} (2^{math.log2(total_cs):.2f})")
    print(f"    single_grind_prob=2^{math.log2(forgeable / total_cs):.2f} "
          f"(bits_lost={math.log2(forgeable):.2f})")


if __name__ == "__main__":
    main()
