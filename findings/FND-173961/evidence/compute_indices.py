#!/usr/bin/env python3
"""Recompute the stateless SHRINCS-MPC test vector's tree/leaf indices.

Input: shrincs/tests/vectors/shrincs.txt at pGerhart/SHRINCS-MPC commit
431a01456b2376fb9bb0082ba7da2b19af1822e0 (PIN-R4-impl-mpc).
The stateless row is the line whose first field is "sl".
Formula mirrors shrincs/src/stateless.rs L124-146 and H_msg_sl.
"""
import hashlib
import sys

lines = open(sys.argv[1]).read().strip().splitlines()
head = lines[0].split()
pk = bytes.fromhex(head[2])
pk_seed, sl_root, sf_root = pk[0:16], pk[16:32], pk[32:48]
for line in lines[1:]:
    f = line.split()
    if f[0] != "sl":
        continue
    msg, ctx, sig = bytes.fromhex(f[1]), bytes.fromhex(f[2]), bytes.fromhex(f[3])
    assert sig[0] == 0xFF and len(sig) == 5777
    R = sig[1:17]
    M = bytes([0, len(ctx)]) + ctx + sf_root + msg
    inner = hashlib.sha256(R + pk_seed + sl_root + M).digest()
    d = hashlib.sha256(R + pk_seed + inner + b"\x00" * 4).digest()
    tree_index = int.from_bytes(d[17:22], "big") % (1 << 36)
    leaf_index = int.from_bytes(d[22:24], "big") % (1 << 9)
    layers = []
    t, l = tree_index, leaf_index
    for layer in range(5):
        layers.append((layer, t, l))
        l = t % (1 << 9)
        t >>= 9
    print("tree_index", tree_index, "of max", (1 << 36) - 1)
    print("leaf_index", leaf_index, "of max", (1 << 9) - 1)
    print("layers (layer, tree, keypair):", layers)
