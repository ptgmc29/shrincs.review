---
id: "COD-net-node-sigcache-compute-entries"
type: "code-location"
title: "SignatureCache::ComputeEntryShrincs and ComputeEntryP521"
summary: "ComputeEntryShrincs and ComputeEntryP521 copy their salted CSHA256 states and hash pubkey, an 8-byte little-endian message length prefix, msg, and sig into a 256-bit cache key, framing messages whose length varies across P2MR key types."
authors: [95519094]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
  subagents:
    - tool: "claude"
      model: "claude-opus-5-5"
      role: "hostile object-review gate"
    - tool: "codex"
      model: "gpt-6.3-astra"
      role: "hostile object-review gate"
created: "2026-12-21"
updated: "2026-12-21"
license: "MIT"
baseline: "R4"
pins:
  - pin: "PIN-R4-net-node"
    path: "src/script/sigcache.cpp"
    blob: "6319a2b97e14b7704b5197384759b321e2e286c3"
    lines: "58-75"
    symbol: "SignatureCache::ComputeEntryShrincs, SignatureCache::ComputeEntryP521"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/sigcache.cpp#L58-L75"
  - pin: "PIN-R4-net-node"
    path: "src/script/sigcache.h"
    blob: "b45be26e5ddefb1063838c561bd8d9a2b269cbbe"
    lines: "62-64"
    symbol: "SignatureCache::ComputeEntryShrincs, SignatureCache::ComputeEntryP521"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/sigcache.h#L62-L64"
links:
  - type: "part-of"
    target: "IMP-net-node"
  - type: "depends-on"
    target: "COD-net-node-sigcache-hashers"
    note: "ComputeEntryShrincs copies m_salted_hasher_shrincs and ComputeEntryP521 copies m_salted_hasher_p521."
---

# SignatureCache::ComputeEntryShrincs and ComputeEntryP521

`SignatureCache::ComputeEntryShrincs` (`src/script/sigcache.cpp` L58-65) and `SignatureCache::ComputeEntryP521` (L67-75) compute the `uint256` lookup keys stored in `SignatureCache` for SHRINCS and P-521 Schnorr verification results.

## Hasher initialization and write order

Both methods have signature `(uint256& entry, std::span<const unsigned char> msg, std::span<const unsigned char> sig, std::span<const unsigned char> pubkey) const` (`sigcache.h` L62, L64). Each initializes a local `CSHA256 hasher` by copying its pre-salted member (`m_salted_hasher_shrincs` at L61 or `m_salted_hasher_p521` at L71), encodes `msg.size()` into `unsigned char msg_size[8]` with `WriteLE64(msg_size, msg.size())` (L62-63, L72-73), and appends four byte spans before calling `.Finalize(entry.begin())` (L64, L74):

1. `pubkey` (`pubkey.data(), pubkey.size()`)
2. `msg_size` (8-byte little-endian encoding of `msg.size()`)
3. `msg` (`msg.data(), msg.size()`)
4. `sig` (`sig.data(), sig.size()`)

Unlike `ComputeEntryECDSA` and `ComputeEntrySchnorr` (which hash a fixed 32-byte `hash` first without a length prefix), both P2MR helpers place `pubkey` first and prepend the 8-byte length of `msg`. As noted in lines 60 and 69-70, each scheme's public key has a fixed size whereas `msg` varies across key types—32 bytes for a single-scheme key, or the signature message followed by preceding signature components in a hybrid signature.

## Method

Described in own words from `PIN-R4-net-node` (`shrincsnet/bitcoin-dev` commit `d8b78453361927175ce9c3c4465bd9294659f26a`); no code was executed and correctness is not judged.

- **`claude-opus-5-5`** received this draft and `src/script/sigcache.cpp`/`.h`. It verified the ranges, parameter order, and hashers dependency, and noted that `msg` is 32 bytes for non-hybrid keys and varies only across key types. Verified against `interpreter.cpp` L1967-1974 and accepted by qualifying the length-variation explanation.
- **`gpt-6.3-astra`** received the same draft and sources. It flagged three precision nits: listing the copied `CSHA256` state as an input field instead of initialization, writing `WriteLE64(msg.size())` without the `msg_size` buffer argument, and using "weaker signature bytes" instead of "preceding signature components". All three were checked against `sigcache.cpp` L61-74 and accepted.
