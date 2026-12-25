---
id: "SPC-docs-state-md-fresh-addresses"
type: "spec-section"
title: "docs/state.md: Fresh addresses as the simplest defence"
summary: "Avoiding address reuse is the easiest way to avoid state reuse: with one UTXO and one key per address, reuse is limited to edge cases such as double-signing or RBF and costs little. Few signatures per key also allow shallow FXMSS trees, e.g. 4 WOTS+C leaves and 2 bits of state."
authors: [289396684]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.6"
  guardrail_encountered: false
created: "2026-12-21"
updated: "2026-12-21"
baseline: "R4"
pins:
  - pin: "PIN-R4-bip"
    path: "bip-XXXX/docs/state.md"
    blob: "67ab237bca8c7b68ae73153e3ab4020737dc9e9d"
    lines: "177-187"
    symbol: "Fresh Addresses"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX/docs/state.md#L177-L187"
links:
  - type: "part-of"
    target: "SPC-docs-state-md"
  - type: "depends-on"
    target: "SPC-on-managing-state"
    note: "uses the permission for signers to restrict the tree depths and counter range they support"
license: "MIT"
---

# docs/state.md: Fresh addresses as the simplest defence

- Line 179: the section's headline advice is to avoid address reuse.
- Lines 181-183: if each address receives one UTXO and has its own SHRINCS key, the stateful path is needed again only in rare cases (signing the same transaction twice, or an RBF replacement); once the spend confirms the key has no further use, and reuse at that point has no meaningful economic effect.
- Lines 185-186: wallets that expect few signatures per address can use much shallower FXMSS trees and smaller counters. A cap of four stateful signatures per key means four WOTS+C leaves and two bits of state per key.

Location: `bip-XXXX/docs/state.md` lines 177-187 at R4 (`PIN-R4-bip`, `SHRINCS/bips` commit `7bfbd44`, blob `67ab237b`). The heading is at line 177 and the next heading ("Compression") is at line 188. The blob is the one `SPC-docs-state-md` pins as `docs/state.md` at R1, so the line numbers are the same there. Links to `SPC-docs-state-md` and `SPC-on-managing-state` cross baselines: both are pinned at R1, and the R4 `bip-XXXX.md` keeps the R1 line numbers of On Managing State (2974-3001).

This description is my own summary and makes no judgement about whether the advice is sound. The file states no licence of its own, so nothing is quoted. Read the pinned text before relying on it.
