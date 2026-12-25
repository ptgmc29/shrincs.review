---
id: "IMP-hashstone-bitcoin"
type: "implementation"
title: "bitcoin-hashstone/bitcoin: Reference implementation of P2MR & Tapleaf 0xc2 (SHRINCS + P-521)"
summary: "Stacked Bitcoin Core integration across PR 5 (libsecp521r1 0b8f672835 subtree), PR 6 (SHRINCS & P-521 verifiers and shared vectors), and PR 7 (P2MR witness v2, leaf 0xc2, SharedStackItem, sigcache, policy, deployment)."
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
    path: "src/script/interpreter.cpp"
    blob: "49112ff94aa1f95e4c4afdda35a0b3d1d7162330"
    lines: "360-540"
    symbol: "Tapleaf 0xc2, SharedStackItem, P2MR VerifyWitnessProgram & signature checkers"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/b469e9c9409301429f46a1fbeda005df702e7ca0/src/script/interpreter.cpp#L360-L540"
  - pin: "PIN-EXT-ext-hashstone-crypto"
    path: "src/crypto/shrincs.cpp"
    blob: "50daa127ea48a46451a1b8b8c4788e61c855bd1b"
    lines: "1-389"
    symbol: "C++ SHRINCS verifier and SignatureSize"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/crypto/shrincs.cpp#L1-L389"
  - pin: "PIN-EXT-ext-hashstone-crypto"
    path: "src/script/p521.cpp"
    blob: "b67947398fbf1a52fb771aba90e1132b339bd25b"
    lines: "1-33"
    symbol: "P521Verify wrapper over libsecp521r1 static context"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/script/p521.cpp#L1-L33"
links:
  - type: "cites"
    target: "PIN-EXT-ext-hashstone-rest"
  - type: "cites"
    target: "PIN-EXT-ext-hashstone-crypto"
  - type: "cites"
    target: "PIN-EXT-ext-hashstone-interop"
  - type: "implements"
    target: "SPC-hashstone-tapscript-c2"
  - type: "implements"
    target: "SPC-hashstone-p521-schnorr"
  - type: "implements"
    target: "SPC-hashstone-bip360-p2mr"
  - type: "implements"
    target: "SPC-bip363-shrincs"
  - type: "cites"
    target: "IMP-net-node"
  - type: "cites"
    target: "IMP-ext-libsecp521r1"
license: "MIT"
---

# `bitcoin-hashstone/bitcoin`: Stacked P2MR & Tapleaf `0xc2` Implementation

Pinned read-only across `PIN-EXT-ext-hashstone-crypto` (`PR 6`, commit `99618baa37`), `PIN-EXT-ext-hashstone-rest` (`PR 7` post-merge tree, commit `b469e9c940`), and `PIN-EXT-ext-hashstone-interop` (`PR 3`, commit `229c3c2b3f`). Evaluated assuming `PR 6` and `PR 7` merge together, with review commentary isolated per upstream PR in `shrincsnet/review-bitcoin-hashstone`.
