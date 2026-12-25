---
id: "COD-net-node-sigcache-hashers"
type: "code-location"
title: "SignatureCache 'Q' and 'P' salted SHA-256 hashers for SHRINCS and P-521"
summary: "SignatureCache adds two CSHA256 members, m_salted_hasher_shrincs and m_salted_hasher_p521, and seeds each in its constructor with the shared 32-byte random nonce followed by a 32-byte domain tag ('Q' or 'P' plus 31 zero bytes)."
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
    path: "src/script/sigcache.h"
    blob: "b45be26e5ddefb1063838c561bd8d9a2b269cbbe"
    lines: "45-47"
    symbol: "SignatureCache::m_salted_hasher_shrincs, SignatureCache::m_salted_hasher_p521"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/sigcache.h#L45-L47"
  - pin: "PIN-R4-net-node"
    path: "src/script/sigcache.cpp"
    blob: "6319a2b97e14b7704b5197384759b321e2e286c3"
    lines: "34-39"
    symbol: "SignatureCache::SignatureCache (SHRINCS and P-521 salted hasher setup)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/sigcache.cpp#L34-L39"
links:
  - type: "part-of"
    target: "IMP-net-node"
---

# SignatureCache 'Q' and 'P' salted SHA-256 hashers for SHRINCS and P-521

`SignatureCache` declares two additional salted `CSHA256` members in `src/script/sigcache.h` (L45-47) and initializes them in `SignatureCache::SignatureCache` (`src/script/sigcache.cpp` L34-39).

## Domain-separated hashers

Alongside the existing `'E'` (ECDSA) and `'S'` (secp256k1 Schnorr) hashers in the same constructor, lines 34-39 define two 32-byte zero-padded domain arrays and absorb the constructor's 32-byte random `nonce` followed by the domain array into each hasher (64 bytes total, completing one SHA-256 compression block at construction):

| Member (`sigcache.h`) | Padding constant (`sigcache.cpp`) | First byte | Remaining 31 bytes | Scheme |
| --- | --- | --- | --- | --- |
| `m_salted_hasher_shrincs` (L46) | `PADDING_SHRINCS[32]` (L34) | `'Q'` | `0x00` | SHRINCS |
| `m_salted_hasher_p521` (L47) | `PADDING_P521[32]` (L35) | `'P'` | `0x00` | P-521 Schnorr |

Lines 36-37 write `nonce` (32 bytes) and `PADDING_SHRINCS` (32 bytes) into `m_salted_hasher_shrincs`; lines 38-39 write `nonce` and `PADDING_P521` into `m_salted_hasher_p521`. Because all schemes share one `setValid` cache table, SHRINCS and P-521 entries are separated from each other and from ECDSA/Schnorr by 256-bit SHA-256 digests computed with distinct domain tags in the hash input.

## Method

Described in own words from `PIN-R4-net-node` (`shrincsnet/bitcoin-dev` commit `d8b78453361927175ce9c3c4465bd9294659f26a`); no code was executed and correctness is not judged.

- **`claude-opus-5-5`** received this draft and the pinned `src/script/sigcache.h` and `src/script/sigcache.cpp` sources. It reported that "domain-prefixed 256-bit cache entries" misstated where the domain tag sits and that the `sigcache.h` pin L42-47 included upstream lines 42-44. Both points were verified against the source and accepted: the header pin was narrowed to L45-47 and the wording was revised to state that the domain tags enter the SHA-256 hash input.
- **`gpt-6.3-astra`** received the same draft and pinned sources. It independently flagged the same "domain-prefixed" wording and noted that the body discussed unpinned lines (`nonce` at `sigcache.cpp` L23, `'E'`/`'S'` at `sigcache.cpp` L28-33, and `setValid` declared in `sigcache.h` L48-49). Verified against `sigcache.h` and `sigcache.cpp` and accepted: the prose was tightened around the pinned `'Q'`/`'P'` lines and the cache-entry phrasing was corrected.
