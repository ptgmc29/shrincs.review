---
id: "SPC-bip363-shrincs"
type: "spec-section"
title: "BIP 363 SHRINCS specification & reference implementation at commit 19e39029f7"
summary: "The BIP 363 revision (SHRINCS/bips@19e39029f7) explicitly targeted by bitcoin-hashstone/bitcoin PR 6 src/crypto/shrincs.h, including the 32-bit stateful FXMSS leaf index width cap."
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
  - pin: "PIN-EXT-ext-bip363"
    path: "bip-0363.md"
    blob: "66d8e87fa73bf276adfb66582ab71f21ea414c38"
    symbol: "BIP 363 SHRINCS specification at commit 19e39029f7"
    permalink: "https://github.com/SHRINCS/bips/blob/19e39029f73ff8a1b096ec67798d8d9675955406/bip-0363.md"
  - pin: "PIN-EXT-ext-bip363"
    path: "bip-0363/docs/state.md"
    blob: "4ef263406599b7aee1272c43db573946ad1c3784"
    symbol: "BIP 363 stateful signing state-management guidance"
    permalink: "https://github.com/SHRINCS/bips/blob/19e39029f73ff8a1b096ec67798d8d9675955406/bip-0363/docs/state.md"
  - pin: "PIN-EXT-ext-bip363"
    path: "bip-0363/impl/shrincs.py"
    blob: "f689306aeefdbe5c51a369e7f2bfc8ea143f0a76"
    symbol: "BIP 363 Python normative reference implementation"
    permalink: "https://github.com/SHRINCS/bips/blob/19e39029f73ff8a1b096ec67798d8d9675955406/bip-0363/impl/shrincs.py"
links:
  - type: "part-of"
    target: "PIN-EXT-ext-bip363"
  - type: "cites"
    target: "PIN-R4-bip"
  - type: "cites"
    target: "CON-shrincs"
  - type: "cites"
    target: "SPC-shrincs-algorithms"
license: "MIT"
---

# BIP 363 SHRINCS Target Revision (`19e39029f7`)

Pinned read-only via `PIN-EXT-ext-bip363` so conformance tasks against `bitcoin-hashstone/bitcoin PR 6` (`src/crypto/shrincs.{h,cpp}` and `test_framework/crypto/shrincs.py`) check the exact BIP 363 revision named in `src/crypto/shrincs.h` (including `FXMSS_INDEX_BITS = 32`) while cross-referencing `PIN-R4-bip` and `PIN-R4-libshrincs`.
