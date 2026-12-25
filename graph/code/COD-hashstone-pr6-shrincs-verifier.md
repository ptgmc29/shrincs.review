---
id: "COD-hashstone-pr6-shrincs-verifier"
type: "code-location"
title: "Hashstone PR 6: C++ SHRINCS verifier, SignatureSize, unit tests & Python signer"
summary: "src/crypto/shrincs.{h,cpp} (Verify, SignatureSize, 32-bit FXMSS index cap, Hasher::Grind, WOTS+C/FXMSS, SLH-DSA/FORS/WOTS+TW), shrincs_tests.cpp, and test_framework/crypto/shrincs.py."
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
  - pin: "PIN-EXT-ext-hashstone-crypto"
    path: "src/crypto/shrincs.h"
    blob: "8030d288631d7d78cd5c36cb326be894310b757e"
    lines: "1-60"
    symbol: "shrincs::Verify, SignatureSize & size constants"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/crypto/shrincs.h#L1-L60"
  - pin: "PIN-EXT-ext-hashstone-crypto"
    path: "src/crypto/shrincs.cpp"
    blob: "50daa127ea48a46451a1b8b8c4788e61c855bd1b"
    lines: "1-389"
    symbol: "C++ stateful FXMSS/WOTS+C and stateless SLH-DSA/FORS verifier"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/crypto/shrincs.cpp#L1-L389"
  - pin: "PIN-EXT-ext-hashstone-crypto"
    path: "src/test/shrincs_tests.cpp"
    blob: "d2b5dde8bc2d151844f4f3dad0b270fbb7e20014"
    symbol: "Boost unit tests for SHRINCS verification"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/src/test/shrincs_tests.cpp"
  - pin: "PIN-EXT-ext-hashstone-crypto"
    path: "test/functional/test_framework/crypto/shrincs.py"
    blob: "292e9629c2bab2ada4ba9607a247293ee7c7f3c8"
    symbol: "Python functional-test SHRINCS signer and reference"
    permalink: "https://github.com/bitcoin-hashstone/bitcoin/blob/99618baa373ec6071356d464ae70a91950b965db/test/functional/test_framework/crypto/shrincs.py"
links:
  - type: "part-of"
    target: "IMP-hashstone-bitcoin"
  - type: "implements"
    target: "SPC-bip363-shrincs"
  - type: "cites"
    target: "IMP-libshrincs"
  - type: "cites"
    target: "IMP-net-node"
license: "MIT"
---

# Hashstone PR 6: C++ SHRINCS Verifier & Test Signer

Covers `bitcoin-hashstone/bitcoin PR 6` SHRINCS verification code (`src/crypto/shrincs.{h,cpp}`), unit tests, and functional-test Python signer, evaluated with post-merge callers in `PR 7` (`CheckShrincsSignature`, `VerifyShrincsSignature`, `SignatureCache::ComputeEntryShrincs`).
