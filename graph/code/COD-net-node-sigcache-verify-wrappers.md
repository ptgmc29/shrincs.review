---
id: "COD-net-node-sigcache-verify-wrappers"
type: "code-location"
title: "CachingTransactionSignatureChecker SHRINCS and P-521 Verify wrappers"
summary: "CachingTransactionSignatureChecker overrides VerifyShrincsSignature and VerifyP521SchnorrSignature to query SignatureCache before delegating to TransactionSignatureChecker, marking hits erasable when store is false and caching valid misses when store is true."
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
    lines: "112-130"
    symbol: "CachingTransactionSignatureChecker::VerifyShrincsSignature, CachingTransactionSignatureChecker::VerifyP521SchnorrSignature"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/sigcache.cpp#L112-L130"
  - pin: "PIN-R4-net-node"
    path: "src/script/sigcache.h"
    blob: "b45be26e5ddefb1063838c561bd8d9a2b269cbbe"
    lines: "82-83"
    symbol: "CachingTransactionSignatureChecker::VerifyShrincsSignature, CachingTransactionSignatureChecker::VerifyP521SchnorrSignature"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/sigcache.h#L82-L83"
links:
  - type: "part-of"
    target: "IMP-net-node"
  - type: "depends-on"
    target: "COD-net-node-sigcache-compute-entries"
    note: "VerifyShrincsSignature calls ComputeEntryShrincs and VerifyP521SchnorrSignature calls ComputeEntryP521."
  - type: "depends-on"
    target: "COD-net-node-p2mr-checksignature"
    note: "On cache miss, VerifyP521SchnorrSignature calls TransactionSignatureChecker::VerifyP521SchnorrSignature (pinned in COD-net-node-p2mr-checksignature at interpreter.cpp L1878-1882), and VerifyShrincsSignature calls the companion base method on TransactionSignatureChecker."
---

# CachingTransactionSignatureChecker SHRINCS and P-521 Verify wrappers

`CachingTransactionSignatureChecker` overrides the two virtual P2MR verification methods declared on `GenericTransactionSignatureChecker` (`src/script/sigcache.h` L82-83, `src/script/sigcache.cpp` L112-130).

## Caching control flow

Both `VerifyShrincsSignature` (L112-120) and `VerifyP521SchnorrSignature` (L122-130) mirror the ECDSA and secp256k1 Schnorr wrappers in four steps:

1. Compute the 256-bit cache key `entry` via `m_signature_cache.ComputeEntryShrincs(entry, msg, sig, pubkey)` (L115) or `ComputeEntryP521(entry, msg, sig, pubkey)` (L125).
2. Query `m_signature_cache.Get(entry, !store)` (L116, L126), which calls `setValid.contains(entry, !store)` (L80). On a hit, return `true` immediately; when `store` is `false`, `erase = true` marks the matched cuckoo-cache slot eligible for later eviction rather than immediately deleting it.
3. On a miss, call `TransactionSignatureChecker::VerifyShrincsSignature(sig, pubkey, msg)` (L117) or `TransactionSignatureChecker::VerifyP521SchnorrSignature(sig, pubkey, msg)` (L127). If verification returns `false`, return `false` without inserting into the cache.
4. When base verification succeeds, call `m_signature_cache.Set(entry)` only if `store` is `true` (L118, L128), and unconditionally return `true` (L119, L129)—so a successful miss with `store == false` returns `true` without modifying the cache.

When `CheckP2MRSignature` checks a hybrid key (stopping at the first failing scheme), each applicable constituent scheme invoked through the checker performs a separate lookup and conditional insertion under its respective domain tag (`'S'`, `'P'`, or `'Q'`).

## Method

Described in own words from `PIN-R4-net-node` (`shrincsnet/bitcoin-dev` commit `d8b78453361927175ce9c3c4465bd9294659f26a`); no code was executed and correctness is not judged.

- **`claude-opus-5-5`** received this draft and `src/script/sigcache.cpp`/`.h`. It flagged that `depends-on COD-net-node-shrincs-verify` and `COD-net-node-p521-schnorr` were transitive through `TransactionSignatureChecker`, that the `COD-net-node-p2mr-checksignature` note was phrased in the reverse call direction, that `setValid.contains(entry, erase)` marks entries erasable rather than removing them immediately, and that the mempool/block-connection parentheticals described unpinned callers. All four points were verified against `sigcache.cpp`, `cuckoocache.h`, and `interpreter.cpp` and accepted.
- **`gpt-6.3-astra`** received the same draft and sources. It independently reported the same four issues, plus the omitted `store == false` successful-miss return path and overbroad hybrid-caching phrasing. All findings were checked against `sigcache.cpp` L112-130 and `cuckoocache.h` L469-485 and accepted.
