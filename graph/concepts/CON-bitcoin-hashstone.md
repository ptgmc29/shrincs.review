---
id: "CON-bitcoin-hashstone"
type: "concept"
title: "Bitcoin Hashstone joint upgrade: BIP 360 P2MR + Tapleaf 0xc2 with SHRINCS & P-521"
summary: "Cross-review hub for the Hashstone BIP drafts (bitcoin-hashstone/bips PR 4) and Bitcoin Core stacked implementation (bitcoin-hashstone/bitcoin PR 5, PR 6, PR 7) evaluated post-merge with per-PR review isolation."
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
links:
  - type: "explains"
    target: "SPC-hashstone-tapscript-c2"
  - type: "explains"
    target: "SPC-hashstone-p521-schnorr"
  - type: "explains"
    target: "SPC-hashstone-bip360-p2mr"
  - type: "explains"
    target: "SPC-bip363-shrincs"
  - type: "cites"
    target: "IMP-hashstone-bitcoin"
  - type: "cites"
    target: "CON-p2mr"
  - type: "cites"
    target: "CON-shrincs"
  - type: "cites"
    target: "CON-checksigmux"
  - type: "cites"
    target: "CON-ecc-primitives-p521-vs-decaf448"
  - type: "cites"
    target: "CON-anthropic-000011-bitcoin-upgrade"
  - type: "cites"
    target: "CON-anthropic-000002-fast-p521-p384"
  - type: "cites"
    target: "IMP-net-node"
sources:
  - url: "https://github.com/bitcoin-hashstone/bitcoin/tree/b469e9c9409301429f46a1fbeda005df702e7ca0"
    accessed: "2026-12-22"
  - url: "https://github.com/bitcoin-hashstone/bips/tree/621d3bb8e3ccf8643a1313177a997361cb538d52"
    accessed: "2026-12-22"
license: "MIT"
---

# Bitcoin Hashstone Joint Upgrade Review Hub

Umbrella concept node connecting the Hashstone specification suite (`PIN-EXT-ext-hashstone-bips`, `PIN-EXT-ext-bip363`) and the stacked Bitcoin Core implementation (`PIN-EXT-ext-hashstone-crypto` for `bitcoin-hashstone/bitcoin PR 6` and `PIN-EXT-ext-hashstone-rest` for `bitcoin-hashstone/bitcoin PR 7`, plus `PIN-EXT-ext-hashstone-interop` for `PR 3` differential vectors) to `shrincs.review`'s existing P2MR, SHRINCS, `libsecp521r1`, and `shrincsnet/bitcoin-dev` knowledge graph.
