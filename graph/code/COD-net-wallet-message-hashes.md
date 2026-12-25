---
id: "COD-net-wallet-message-hashes"
type: "code-location"
title: "Wallet crate message digests and message PRFs (crates/shrincs/src/hash.rs)"
summary: "H_msg_sl and H_msg_sf as two-pass SHA-256 over randomiser, public seed and root, with the stateful form binding a 9-byte leaf tag in both passes. PRF_msg_sl and PRF_msg_sf are HMAC-SHA256 with a one-block key padded with zero bytes on the stateless path and 0xFF bytes on the stateful path."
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
    lines: "162-275"
    symbol: "h_msg_sl; leaf_bytes; h_msg_sf; hmac_sha256; prf_msg_sl; prf_msg_sf"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/hash.rs#L162-L275"
links:
  - type: "part-of"
    target: "IMP-net-wallet"
  - type: "implements"
    target: "SPC-message-digests"
  - type: "implements"
    target: "SPC-prfs"
license: "MIT"
---

# Wallet crate message digests and message PRFs (crates/shrincs/src/hash.rs)

Both message digests are two-pass SHA-256 and return the full 32 bytes. `h_msg_sl` absorbs the randomiser `r`, the
public seed, the stateless root and the message parts; the second pass absorbs `r`, the public seed, the inner
digest and four zero bytes. `h_msg_sf` absorbs `r`, the public seed, the stateful root, a 9-byte leaf tag and the
message parts; its second pass absorbs `r`, the public seed, the inner digest and the same leaf tag. The leaf tag
(`leaf_bytes`) is the leaf height byte followed by the big-endian 64-bit leaf index, so the stateful digest is bound
to the position it was signed at, while the stateless digest ends in a fixed four-byte zero suffix of the same width.

The message parts arrive as a slice of byte slices and are concatenated in order by the caller's framing, so the
context and message separation is decided outside this module.

The two message PRFs are HMAC-SHA256 built on a key already padded to exactly one 64-byte block, which lets the
helper skip the usual key-shortening step. The padding byte is what separates the two domains: `prf_msg_sl` pads
`sk_prf` with zero bytes and absorbs the optional randomness then the message parts, while `prf_msg_sf` pads with
`0xFF` bytes and absorbs the public seed, the 9-byte leaf tag and the message parts. Both truncate the 32-byte HMAC
output to 16 bytes.

Key-derived material is scrubbed on a best-effort basis: `hmac_sha256` zeroes its `ipad` and `opad` buffers and both
PRFs zero the padded key, each followed by `core::hint::black_box` so the writes are harder for the compiler to
remove. The crate makes no constant-time claim (`constant_time_claim: false` in the pin), so this is a defence
against dead-store elimination rather than a timing guarantee.

Location: `crates/shrincs/src/hash.rs` lines 162-275 of `shrincsnet/bdk-dev` at
`88a2202a87c4cce92db474c5c0c4997ada2d4cab` (`PIN-R4-net-wallet`, lane as-deployed; spec window
`ab78e53e09736576adc53a76a0e6aa0efbc8b6b7`). The file blob at the pinned commit was re-fetched and hashed for this
record and matches the pin: `12023b83558dad81d2de04f46b3ab829cfb35bd2`. Structural description in our own words;
nothing is copied from the source.
