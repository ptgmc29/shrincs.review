---
id: "COD-net-wallet-wots-c-grind"
type: "code-location"
title: "Wallet crate WOTS+C constant-sum grinding and signature layout (crates/shrincs/src/wots.rs)"
summary: "32 four-bit chains, no checksum chains, required index sum 240. Signing searches counters 0 to 65535 for the lowest whose H_grind output maps to a constant-sum index set, then emits a 2-byte counter plus 512 bytes of chain nodes. Recovery re-derives the index set and fails closed otherwise."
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
    path: "crates/shrincs/src/wots.rs"
    blob: "3b0d213eefd015cb38d0e433f6d4969aacf0a25b"
    lines: "20-24"
    symbol: "WOTS_C_CHAIN_COUNT; WOTS_C_CHAINS_SIZE; WOTS_C_CONSTANT_SUM; WOTS_C_SIGNATURE_SIZE"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/wots.rs#L20-L24"
  - pin: "PIN-R4-net-wallet"
    path: "crates/shrincs/src/wots.rs"
    blob: "3b0d213eefd015cb38d0e433f6d4969aacf0a25b"
    lines: "121-245"
    symbol: "wots_c_map_digest; wots_c_grind_to_constant_sum; wots_c_pubkey_gen; wots_c_sign; wots_c_pubkey_from_sig"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/wots.rs#L121-L245"
links:
  - type: "part-of"
    target: "IMP-net-wallet"
  - type: "implements"
    target: "SPC-wots-c"
  - type: "implements"
    target: "SPC-h-grind"
license: "MIT"
---

# Wallet crate WOTS+C constant-sum grinding and signature layout (crates/shrincs/src/wots.rs)

Parameters: `WOTS_C_CHAIN_COUNT = 32` chains of 4 bits, `WOTS_C_CHAINS_SIZE = 512` bytes,
`WOTS_C_CONSTANT_SUM = 240`, and `WOTS_C_SIGNATURE_SIZE = 514` bytes, the 2-byte grinding counter plus the chain
nodes. There are no checksum chains: the constant sum replaces them, which is why the stateful path is 46 bytes
shorter per one-time signature than the 560-byte WOTS-TW chain block.

`wots_c_map_digest` hashes the 32-byte message digest together with a counter under the `wots_c_grind` address,
splits the 16-byte result into 32 four-bit groups with `base_2b`, and returns the index set only when the groups sum
to exactly 240; otherwise it returns `None`. `wots_c_grind_to_constant_sum` is `find_map` over `0..=u16::MAX`, so it
returns the lowest counter that works, which makes the stateful signature deterministic given the digest and the
node position. The search is bounded at 65536 attempts; the mean sum of 32 uniform four-bit groups is 240, so a hit
is expected within a few hundred counters, and exhausting the range returns `None` rather than looping.

Key generation derives each chain secret as `PRF(sk_seed, wots_c_prf(node_height, node_index, tree_balanced,
tree_depth, i))`, walks it from 0 to 15 under the `wots_c_hash` address, and hashes the 512-byte tip buffer under
`wots_c_pk`. Note that the tree shape (balanced flag and depth) enters the PRF address but not the chain hash
address or the public key address, so the chain secrets of a balanced and an unbalanced tree at the same node
position differ while their address tweaks for hashing do not.

`wots_c_sign` grinds, writes the counter big-endian, then appends the 32 chain nodes stopped at their indexes,
returning `None` if grinding was exhausted. `wots_c_pubkey_from_sig` reads the counter from the first two bytes,
re-derives the index set with `wots_c_map_digest` and returns `None` if that mapping is not constant-sum, so a
forged counter is rejected before any chain is walked rather than producing a wrong-but-valid-looking key. Otherwise
it walks each node from its index to 15 and hashes the tips under `wots_c_pk`.

Location: `crates/shrincs/src/wots.rs` lines 20-24 and 121-245 of `shrincsnet/bdk-dev` at
`88a2202a87c4cce92db474c5c0c4997ada2d4cab` (`PIN-R4-net-wallet`, lane as-deployed; spec window
`ab78e53e09736576adc53a76a0e6aa0efbc8b6b7`). The file blob at the pinned commit was re-fetched and hashed for this
record and matches the pin: `3b0d213eefd015cb38d0e433f6d4969aacf0a25b`. Structural description in our own words;
nothing is copied from the source.
