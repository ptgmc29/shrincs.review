---
id: "SPC-docs-state-md-compression"
type: "spec-section"
title: "docs/state.md: Compressing UXMSS state counters"
summary: "UXMSS counters cluster between 0 and 2, so blocks of them compress well losslessly (Huffman coding; gzip alone gives about 3x). A compression format tailored to UXMSS counters could be standardised across wallets."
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
    lines: "188-196"
    symbol: "Compression"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX/docs/state.md#L188-L196"
links:
  - type: "part-of"
    target: "SPC-docs-state-md"
license: "MIT"
---

# docs/state.md: Compressing UXMSS state counters

- Line 190: UXMSS counters follow a consistent distribution, mostly from 0 to 2 inclusive.
- Lines 192-193: lossless compression such as Huffman trees shrinks a block of counters a lot; even plain gzip reduces the combined size by about a factor of three.
- Line 195: a dedicated UXMSS counter format could be designed and standardised across wallets.

Location: `bip-XXXX/docs/state.md` lines 188-196 at R4 (`PIN-R4-bip`, `SHRINCS/bips` commit `7bfbd44`, blob `67ab237b`). The heading is at line 188 and the next heading ("Footnotes") is at line 197. The blob is the one `SPC-docs-state-md` pins as `docs/state.md` at R1, so the line numbers are the same there. Links to `SPC-docs-state-md` and `SPC-on-managing-state` cross baselines: both are pinned at R1, and the R4 `bip-XXXX.md` keeps the R1 line numbers of On Managing State (2974-3001).

This description is my own summary and makes no judgement about whether the advice is sound. The file states no licence of its own, so nothing is quoted. Read the pinned text before relying on it.
