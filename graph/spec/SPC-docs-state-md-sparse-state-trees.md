---
id: "SPC-docs-state-md-sparse-state-trees"
type: "spec-section"
title: "docs/state.md: Sparse state trees with precomputed all-zero subtree roots"
summary: "Since most counters stay at zero, many leaves and subtrees of the offloaded counter tree are identical. The host can precompute the roots Z[i] of all-zero subtrees of each height and send the index i instead of the hash; the device recomputes those roots or caches them."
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
    lines: "129-148"
    symbol: "Sparse State Trees"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX/docs/state.md#L129-L148"
links:
  - type: "part-of"
    target: "SPC-docs-state-md-offloading"
    note: "subsection of Offloading; applies to the packed tree of the preceding subsection"
license: "MIT"
---

# docs/state.md: Sparse state trees with precomputed all-zero subtree roots

- Lines 131-133: unused keys all have counter zero, so the tree is sparse. Each `Z[i]`, the root of a height-`i` subtree of zero counters, follows from `Z[i-1]` by hashing it with itself, and can be named by its index.
- Lines 135-147: an example in which three of four packed leaves are all zero; the host sends the pointers 0 and 1 in place of two hashes, and the device either recomputes them with two hash calls or reads them from a cache.

Location: `bip-XXXX/docs/state.md` lines 129-148 at R4 (`PIN-R4-bip`, `SHRINCS/bips` commit `7bfbd44`, blob `67ab237b`). The heading is at line 129 and the next heading ("Redundancy") is at line 149. The blob is the one `SPC-docs-state-md` pins as `docs/state.md` at R1, so the line numbers are the same there.

This description is my own summary and makes no judgement about whether the advice is sound. The file states no licence of its own, so nothing is quoted. Read the pinned text before relying on it.
