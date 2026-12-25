---
id: "COD-net-wallet-wots-tw-chains"
type: "code-location"
title: "Wallet crate WOTS-TW chains, checksum and public key recovery (crates/shrincs/src/wots.rs)"
summary: "Four-bit chains: 32 message chains plus 3 checksum chains, checksum 480 minus the message sum, written into the last three chains least significant group first. Signing walks each chain to its index; recovery walks from the index to 15 and hashes the 35 tips under the public key address."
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
    lines: "9-119"
    symbol: "CHAIN_BITS; CHAIN_MAX; WOTS_TW_CHAIN_COUNT1; WOTS_TW_CHAIN_COUNT2; WOTS_TW_CHAIN_COUNT; WOTS_TW_CHECKSUM_MAX; WOTS_TW_CHAINS_SIZE; chain_iter; wots_tw_message_to_indexes; wots_tw_pubkey_gen; wots_tw_sign; wots_tw_pubkey_from_sig"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/wots.rs#L9-L119"
links:
  - type: "part-of"
    target: "IMP-net-wallet"
  - type: "implements"
    target: "SPC-wots-tw"
  - type: "implements"
    target: "SPC-wots-chains"
license: "MIT"
---

# Wallet crate WOTS-TW chains, checksum and public key recovery (crates/shrincs/src/wots.rs)

Parameters, as named constants: `CHAIN_BITS = 4` and `CHAIN_MAX = 15` for both Winternitz variants;
`WOTS_TW_CHAIN_COUNT1 = 32` message chains, `WOTS_TW_CHAIN_COUNT2 = 3` checksum chains, 35 chains in total;
`WOTS_TW_CHECKSUM_MAX = 32 * 15 = 480`; `WOTS_TW_CHAINS_SIZE = 35 * 16 = 560` bytes.

`chain_iter(h, node, start, stop, adrs)` applies the tweakable hash `stop - start` times, rewriting the address's
hash-index word with the current step `j` before each call, so the address advances with the chain. A debug
assertion requires `start <= stop <= 15`.

`wots_tw_message_to_indexes` splits the 16-byte message into 32 four-bit groups with `base_2b`, sums them, and sets
the checksum to `480 - sum`. The three checksum groups are written to the end of the array from the back:
index `34 - i` receives bits `4 * i` of the checksum, so the last chain carries the least significant group. A full
message of zeros therefore gives a maximal checksum, and the sum of all 35 indexes is not constant, which is what
distinguishes this variant from the constant-sum WOTS+C path.

Key generation derives each chain secret as `PRF(sk_seed, wots_tw_prf(layer, tree, keypair, i))`, walks it to the
end of the chain (0 to 15), concatenates the 35 tips into one 560-byte buffer and hashes that buffer under the
`wots_tw_pk` address. Signing derives the same secrets and stops each chain at its message index, appending the 35
nodes to the output buffer. Recovery reads the 35 nodes back out of the signature, walks each from its index to 15
with the same chain address, and hashes the tips under the same `wots_tw_pk` address, so a correct signature yields
the key-generation output. Key generation and recovery share one buffer layout, which is what makes them agree.

The signature functions take the hypertree layer, tree address and key pair index as plain arguments, so this module
holds no state of its own; the caller's leaf selection decides which one-time key is used.

Location: `crates/shrincs/src/wots.rs` lines 9-119 of `shrincsnet/bdk-dev` at
`88a2202a87c4cce92db474c5c0c4997ada2d4cab` (`PIN-R4-net-wallet`, lane as-deployed; spec window
`ab78e53e09736576adc53a76a0e6aa0efbc8b6b7`). The file blob at the pinned commit was re-fetched and hashed for this
record and matches the pin: `3b0d213eefd015cb38d0e433f6d4969aacf0a25b`. Structural description in our own words;
nothing is copied from the source.
