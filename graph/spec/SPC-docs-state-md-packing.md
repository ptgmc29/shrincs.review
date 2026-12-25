---
id: "SPC-docs-state-md-packing"
type: "spec-section"
title: "docs/state.md: Packing several counters per Merkle leaf"
summary: "Refinement of offloading: instead of one counter per leaf, pack p counters into each leaf so the tree is log2(n/p) high instead of log2(n). With 32 counters per leaf, a wallet of 2^32 keys needs proofs of 27 hashes plus the counter packet."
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
    lines: "112-128"
    symbol: "Packing"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX/docs/state.md#L112-L128"
links:
  - type: "part-of"
    target: "SPC-docs-state-md-offloading"
    note: "subsection of Offloading"
license: "MIT"
---

# docs/state.md: Packing several counters per Merkle leaf

- Line 114: one counter per leaf works but is wasteful.
- Lines 115-116: grouping `p` counters into a leaf (a packet) lowers the tree height from log2(n) to log2(n/p).
- Line 127: the worked figure, `p = 32` and 2^32 keys, gives 27-hash proofs plus the packet (32 - 5 = 27).

Location: `bip-XXXX/docs/state.md` lines 112-128 at R4 (`PIN-R4-bip`, `SHRINCS/bips` commit `7bfbd44`, blob `67ab237b`). The heading is at line 112 and the next heading ("Sparse State Trees") is at line 129. The blob is the one `SPC-docs-state-md` pins as `docs/state.md` at R1, so the line numbers are the same there.

This description is my own summary and makes no judgement about whether the advice is sound. The file states no licence of its own, so nothing is quoted. Read the pinned text before relying on it.
