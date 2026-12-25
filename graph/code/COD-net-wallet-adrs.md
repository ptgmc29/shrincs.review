---
id: "COD-net-wallet-adrs"
type: "code-location"
title: "Wallet crate ADRS type flags and 22-byte packing (crates/shrincs/src/hash.rs)"
summary: "Twelve address type flags (0-6 stateless, 16, 17, 18, 21, 22 stateful) and struct Adrs, which packs a height byte, a big-endian 64-bit index, the type byte and three big-endian 32-bit payload words into 22 bytes. One constructor per address type sets only the payload words that type uses."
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
    lines: "6-90"
    symbol: "N; Node; SL_WOTS_TW_HASH; SL_WOTS_TW_PK; SL_XMSS_TREE; SL_FORS_TREE; SL_FORS_ROOTS; SL_WOTS_TW_PRF; SL_FORS_PRF; SF_WOTS_C_HASH; SF_WOTS_C_PK; SF_FXMSS_TREE; SF_WOTS_C_PRF; SF_WOTS_C_GRIND; Adrs; Adrs::pack; Adrs::set_word3"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/hash.rs#L6-L90"
links:
  - type: "part-of"
    target: "IMP-net-wallet"
  - type: "implements"
    target: "SPC-adrs"
license: "MIT"
---

# Wallet crate ADRS type flags and 22-byte packing (crates/shrincs/src/hash.rs)

Twelve address type flags (0-6 stateless, 16, 17, 18, 21, 22 stateful) and struct Adrs, which packs a height byte,
a big-endian 64-bit index, the type byte and three big-endian 32-bit payload words into 22 bytes. One constructor
per address type sets only the payload words that type uses.

The security parameter is set here as `N = 16`, with `Node` as the 16-byte hash value used everywhere in the crate.
A single private `pack` builds every address: byte 0 is the height (hypertree layer on the stateless path, FXMSS
node height on the stateful path), bytes 1-8 the big-endian index, byte 9 the type flag, and bytes 10-21 three
big-endian 32-bit payload words that default to zero.

Type flags present, read against the spec's address table:

- Stateless: 0 WOTS-TW chain hash, 1 WOTS-TW public key, 2 XMSS tree, 3 FORS tree, 4 FORS roots, 5 WOTS-TW PRF,
  6 FORS PRF.
- Stateful: 16 WOTS+C chain hash, 17 WOTS+C public key, 18 FXMSS tree, 21 WOTS+C PRF, 22 WOTS+C grinding.

Unlike the verifier-only transcription in `COD-net-node-shrincs-adrs`, this crate signs, so the three PRF-only types
(5, 6 and 21) are present as well.

Payload use per constructor:

- `wots_tw_hash`: word1 key pair, word2 chain, word3 hash step; `set_word3` rewrites the hash step in place as a
  chain is iterated.
- `wots_tw_prf`: word1 key pair, word2 chain. `wots_tw_pk` and `fors_roots`: word1 key pair only.
- `xmss_tree`: word2 tree height, word3 tree index. `fors_tree`: word1 key pair, word2 tree height, word3 tree index.
- `fors_prf`: word1 key pair, word3 tree index.
- `wots_c_hash`: word2 chain, word3 hash step. `wots_c_prf` packs the balanced flag into bit 24 and the tree depth
  into bits 16-23 of word1, with word2 the chain index.
- `wots_c_pk`, `wots_c_grind` and `fxmss_tree`: no payload words.

Location: `crates/shrincs/src/hash.rs` lines 6-90 of `shrincsnet/bdk-dev` at `88a2202a87c4cce92db474c5c0c4997ada2d4cab`
(`PIN-R4-net-wallet`, lane as-deployed; spec window `ab78e53e09736576adc53a76a0e6aa0efbc8b6b7`). The file blob at the
pinned commit was re-fetched and hashed for this record and matches the pin: `12023b83558dad81d2de04f46b3ab829cfb35bd2`.
Structural description in our own words; nothing is copied from the source.
