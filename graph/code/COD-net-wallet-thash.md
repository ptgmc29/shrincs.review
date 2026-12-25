---
id: "COD-net-wallet-thash"
type: "code-location"
title: "Wallet crate tweakable hashes and the cached pk_seed midstate (crates/shrincs/src/hash.rs)"
summary: "Hasher caches the SHA-256 midstate after absorbing pk_seed padded to one 64-byte block, so every tweakable hash costs one further compression. One method th covers T_sl, T_sf, T_k and F; h2 adds the two-child form; h_grind feeds only the first 10 address bytes; prf is th on the secret seed."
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
    lines: "92-160"
    symbol: "Hasher; truncate; Hasher::new; Hasher::pk_seed; Hasher::engine; Hasher::th; Hasher::h2; Hasher::h_grind; Hasher::prf"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/hash.rs#L92-L160"
links:
  - type: "part-of"
    target: "IMP-net-wallet"
  - type: "implements"
    target: "SPC-tweakable-hash"
  - type: "implements"
    target: "SPC-h-grind"
license: "MIT"
---

# Wallet crate tweakable hashes and the cached pk_seed midstate (crates/shrincs/src/hash.rs)

`Hasher` holds the 16-byte `pk_seed` and the SHA-256 midstate obtained after absorbing that seed zero-padded to one
full 64-byte block. Every tweakable hash restarts from that midstate with a byte count of 64, so a hash over a short
input costs a single further compression function call. All outputs are the SHA-256 digest truncated to the first
16 bytes (`truncate`).

Four entry points share that engine:

- `th(adrs, m)`: absorbs the 22 address bytes then the message. The doc comment states that `T_sl`, `T_sf`, `T_k`,
  `F` and `H` differ only in the address type and the message length, so one method serves all of them.
- `h2(adrs, left, right)`: the two-child form, absorbing the address then both 16-byte children.
- `h_grind(adrs, digest, counter)`: absorbs only the first 10 address bytes (height, index and type), then the
  32-byte message digest, then eight zero bytes, then the big-endian 16-bit counter. The eight zero bytes stand in
  for the payload words the grinding address never sets, so the absorbed length matches the other tweakable hashes.
- `prf(sk_seed, adrs)` is defined as `th(adrs, sk_seed)`: the secret seed is the message and the address is the tweak.

The midstate cache is a performance choice, not a change of definition: the bytes absorbed are `pk_seed` padded to
64 bytes followed by the address and the message, which is what the spec's tweakable hash absorbs.

Location: `crates/shrincs/src/hash.rs` lines 92-160 of `shrincsnet/bdk-dev` at
`88a2202a87c4cce92db474c5c0c4997ada2d4cab` (`PIN-R4-net-wallet`, lane as-deployed; spec window
`ab78e53e09736576adc53a76a0e6aa0efbc8b6b7`). The file blob at the pinned commit was re-fetched and hashed for this
record and matches the pin: `12023b83558dad81d2de04f46b3ab829cfb35bd2`. Structural description in our own words;
nothing is copied from the source.
