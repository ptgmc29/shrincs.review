---
id: "COD-hashstone-pr7-sigcache"
type: "code-location"
title: "Hashstone PR 7: Four-domain salted SignatureCache for ECDSA, Schnorr, P-521 & SHRINCS"
summary: "SignatureCache ('E', 'S', 'P', 'H' salted SHA-256 pre-states), ComputeEntryP521, ComputeEntryShrincs, and CachingTransactionSignatureChecker in src/script/sigcache.{h,cpp}."
authors: [6456095]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "supervised"
  operator_reviewed: true
  guardrail_encountered: false
  protocol_version: "0.3.11"
created: "2026-12-22"
updated: "2026-12-22"
baseline: "R4"
pins:
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/script/sigcache.h"
    blob: "ffb13df3e43093859f67051fc9bbb22eed55452b"
    lines: "38-84"
    symbol: "SignatureCache m_salted_hasher_{p521,shrincs} & CachingTransactionSignatureChecker"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/sigcache.h#L38-L84"
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/script/sigcache.cpp"
    blob: "97e351b85fd6b2c5f683f785d6c9e34c6cf34f75"
    lines: "20-125"
    symbol: "PADDING_P521/PADDING_SHRINCS, ComputeEntryP521, ComputeEntryShrincs & Verify* caching"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/sigcache.cpp#L20-L125"
links:
  - type: "part-of"
    target: "IMP-hashstone-bitcoin"
  - type: "cites"
    target: "COD-hashstone-pr7-tapscript-c2"
license: "MIT"
---

# Hashstone PR 7: Salted Signature Cache (`P` & `H` Domains)

Covers domain separation, key/signature framing ambiguity freedom, `hashtype`-stripped caching invariants, flag-independence between mempool and block validation, and cache pressure under 5,777-byte SHRINCS witnesses.
