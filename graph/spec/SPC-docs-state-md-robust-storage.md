---
id: "SPC-docs-state-md-robust-storage"
type: "spec-section"
title: "docs/state.md: Simple Tips and Robust Storage"
summary: "With a single storage site, counters belong only on durable, rollback-resistant media such as secure elements, TPMs or signing devices; files, databases, RAM, USB drives, cloud, IPFS, Nostr and the chain are unfit as the only store. Mixed media work if one robust medium holds at least a commitment."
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
    lines: "23-35"
    symbol: "Simple Tips; Robust Storage"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX/docs/state.md#L23-L35"
links:
  - type: "part-of"
    target: "SPC-docs-state-md"
  - type: "depends-on"
    target: "SPC-on-managing-state"
    note: "serves the rules that counters must not live in unprotected storage and should be kept in durable, rollback-resistant storage"
license: "MIT"
---

# docs/state.md: Simple Tips and Robust Storage

- Lines 23-25: the `Simple Tips` heading and a one-line introduction to the practices that follow (Robust Storage through Compression).
- Line 29: with one storage site, keep counters only on durable, rollback-resistant media: secure elements, TPMs or dedicated signing devices.
- Lines 31-32: a list of media that must not hold the state on their own: standard filesystems, SQL databases, RAM, USB drives, cloud servers, IPFS, Nostr and the blockchain.
- Line 34: several weak media can be combined (see Redundancy), but at least one robust medium is the safest arrangement, even if it keeps only a commitment (see Offloading).

Location: `bip-XXXX/docs/state.md` lines 23-35 at R4 (`PIN-R4-bip`, `SHRINCS/bips` commit `7bfbd44`, blob `67ab237b`). The heading is at line 23 and the next heading ("Store-then-Sign") is at line 36. The blob is the one `SPC-docs-state-md` pins as `docs/state.md` at R1, so the line numbers are the same there. Links to `SPC-docs-state-md` and `SPC-on-managing-state` cross baselines: both are pinned at R1, and the R4 `bip-XXXX.md` keeps the R1 line numbers of On Managing State (2974-3001).

This description is my own summary and makes no judgement about whether the advice is sound. The file states no licence of its own, so nothing is quoted. Read the pinned text before relying on it.
