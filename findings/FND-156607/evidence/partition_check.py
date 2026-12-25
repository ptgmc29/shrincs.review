#!/usr/bin/env python3
"""Exhaustively check the custom 24-bit, two-layer, 11-bit index split."""
from collections import Counter

counts = Counter()
examples = {}
for idx in range(1 << 24):
    work = idx
    leaves = []
    trees = []
    for _ in range(2):
        leaves.append(work & ((1 << 11) - 1))
        work >>= 11
        trees.append(work)
    counts[trees[1]] += 1
    if idx in (0, 0x3FFFFF, 0x400000, 0xFFFFFF):
        examples[hex(idx)] = {
            "leaf_idx": leaves,
            "tree_idx": trees,
            "pors_tree_address": trees[0] * (1 << 11) + leaves[0],
        }

print("top-tree counts over all 2^24 indices:", dict(sorted(counts.items())))
print("examples:", examples)
print("zero fraction:", counts[0], "/", 1 << 24, "=", counts[0] / (1 << 24))
assert counts == Counter({0: 1 << 22, 1: 1 << 22, 2: 1 << 22, 3: 1 << 22})
assert all((idx >> 24) == 0 for idx in range(1 << 24))
print("default H_PRIME=12 control: every 24-bit index has top tree zero")
