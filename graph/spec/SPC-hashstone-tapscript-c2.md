---
id: "SPC-hashstone-tapscript-c2"
type: "spec-section"
title: "Hashstone BIP draft: Tapscript leaf version 0xc2 with SHRINCS and P-521 keys"
summary: "Specification of tapscript leaf version 0xc2 under BIP 341 and BIP 360: 32/48/66-byte pubkey dispatch, sigops costs 50/160/750/201, key_version 0x00/0x03/0x04, bitcoin/tapscript context, 6,000B stack elements, >520B shared-item memoization assumption, and 200 test vectors."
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
  - pin: "PIN-EXT-ext-hashstone-bips"
    path: "bip-tapscript-c2.md"
    blob: "5d3b3e8692ffc73f5a11abcc75c45c9cb4a6cd59"
    lines: "1-572"
    symbol: "Tapscript leaf version 0xc2 specification, costs, sighash & implementation assumption"
    permalink: "https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2.md#L1-L572"
  - pin: "PIN-EXT-ext-hashstone-bips"
    path: "bip-tapscript-c2/test-vectors.json"
    blob: "0a57e3e2c891f327d31691cf13b0a9de43875a3f"
    lines: "1-202"
    symbol: "200 tapscript 0xc2, P-521, and P2MR spend test vectors"
    permalink: "https://github.com/bitcoin-hashstone/bips/blob/621d3bb8e3ccf8643a1313177a997361cb538d52/bip-tapscript-c2/test-vectors.json#L1-L202"
links:
  - type: "part-of"
    target: "PIN-EXT-ext-hashstone-bips"
  - type: "cites"
    target: "SPC-hashstone-p521-schnorr"
  - type: "cites"
    target: "SPC-hashstone-bip360-p2mr"
  - type: "cites"
    target: "SPC-bip363-shrincs"
  - type: "cites"
    target: "CON-checksigmux"
  - type: "cites"
    target: "SPC-net-node-p2mr-pqc-leaf"
license: "MIT"
---

# Hashstone BIP Draft: Tapscript Leaf Version 0xc2

Pinned read-only via `PIN-EXT-ext-hashstone-bips` (`bitcoin-hashstone/bips PR 4`, commit `621d3bb8e3cc`). Covers leaf version `0xc2` rules across Taproot and P2MR, key-length scheme selection (32B BIP 340, 48B SHRINCS, 66B P-521, other non-empty unknown), validation weight deductions (50 / 160 / 750 / 201), `key_version` domain separation (`0x00`, `0x03`, `0x04`), 6,000-byte stack/push limit, the >520-byte shared-element and single-hash/truth memoization implementation assumption, and the 200 spend vectors in `bip-tapscript-c2/test-vectors.json`.
