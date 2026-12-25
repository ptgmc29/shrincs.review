---
id: "COD-net-wallet-base-2b-merkle"
type: "code-location"
title: "Wallet crate base_2b and the shared Merkle root-and-path helper (crates/shrincs/src/hash.rs)"
summary: "base_2b decomposes a byte string into b-bit groups through a 64-bit accumulator, treating missing trailing bits as zero and requiring b at most 24. merkle_root_and_path folds a power-of-two leaf layer with a caller-supplied combine closure, collecting one sibling per level as it goes."
authors: [63307799]
agent:
  tool: "Claude Code"
  model: "Claude"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-21"
updated: "2026-12-21"
baseline: "R4"
pins:
  - pin: "PIN-R4-net-wallet"
    path: "crates/shrincs/src/hash.rs"
    blob: "12023b83558dad81d2de04f46b3ab829cfb35bd2"
    lines: "277-321"
    symbol: "base_2b; merkle_root_and_path"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/hash.rs#L277-L321"
links:
  - type: "part-of"
    target: "IMP-net-wallet"
  - type: "implements"
    target: "SPC-base-2b"
license: "MIT"
---

# Wallet crate base_2b and the shared Merkle root-and-path helper (crates/shrincs/src/hash.rs)

`base_2b(x, b, out)` fills `out` with `out.len()` groups of `b` bits read from `x`, most significant first. It keeps
a 64-bit accumulator and a bit counter, shifting in one input byte at a time until at least `b` bits are buffered,
then taking the top `b` bits and masking the accumulator down to the remainder. Input bytes past the end of `x` are
read as zero (`x.get(j).copied().unwrap_or(0)`), so a short input is right-padded with zero bits rather than
rejected; a debug assertion caps `b` at 24, which keeps the accumulator from overflowing. The caller decides how
many groups to ask for, so the same routine serves the WOTS-TW message split and the WOTS+C digest mapping.

`merkle_root_and_path(layer, leaf_index, combine)` folds a full leaf layer upward. Before each level it pushes
`layer[idx ^ 1]`, the sibling of the current position, onto the path, then rebuilds the next layer by calling
`combine(parent_height, parent_index, left, right)` on each adjacent pair and halves the index. Leaves are at height
0, so the first `combine` call is made with height 1. A debug assertion requires the leaf count to be a power of
two. Passing the hashing step in as a closure is what lets one helper serve the XMSS, FXMSS and FORS trees, which
differ only in the address type used to combine two children.

Both routines are unkeyed structural helpers: they carry no address and no seed, and all domain separation happens
in the closure or in the caller.

Location: `crates/shrincs/src/hash.rs` lines 277-321 of `shrincsnet/bdk-dev` at
`88a2202a87c4cce92db474c5c0c4997ada2d4cab` (`PIN-R4-net-wallet`, lane as-deployed; spec window
`ab78e53e09736576adc53a76a0e6aa0efbc8b6b7`). The file blob at the pinned commit was re-fetched and hashed for this
record and matches the pin: `12023b83558dad81d2de04f46b3ab829cfb35bd2`. Structural description in our own words;
nothing is copied from the source.
