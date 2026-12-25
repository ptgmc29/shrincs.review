---
id: "SPC-docs-state-md-offloading"
type: "spec-section"
title: "docs/state.md: Offloading counters to a host under a Merkle commitment"
summary: "A storage-limited signer keeps only a Merkle-root commitment to all counters and leaves the counters to an untrusted host. To sign, the host sends the key's counter and an opening proof; the device checks it and stores the new root, with the next counter or exhaustion, before signing."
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
    lines: "49-111"
    symbol: "Offloading"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX/docs/state.md#L49-L111"
links:
  - type: "part-of"
    target: "SPC-docs-state-md"
  - type: "depends-on"
    target: "SPC-on-managing-state"
    note: "the device commits the next counter or the exhaustion record before it signs, as the persist-before-release and exhaustion rules require"
license: "MIT"
---

# docs/state.md: Offloading counters to a host under a Merkle commitment

- Lines 51-57: with one UXMSS key per address a wallet may track thousands or millions of keys, so state grows with use, and a secure element may not have room for it. Capping the number of keys is possible but unattractive for Bitcoin hardware wallets.
- Lines 59-72: the device stores a commitment, pictured as a Merkle tree whose leaves are counters, and the host stores the counters. When signing, the host supplies the chosen key's counter with an opening proof against the stored commitment; the device must write the updated commitment (next counter, or exhaustion) to non-volatile storage before signing.
- Lines 74-94: a worked case with four leaves, where the third key's counter goes from 5 to 6 and the device recomputes the root from the proof alone.
- Lines 96-97: device compute is logarithmic in the number of keys; memory can also be kept small by streaming the path in chunks.
- Lines 99-110 (collapsed `Example`): the streaming procedure, hashing the old and the new leaf side by side up the path, comparing the old root with the stored commitment and replacing it with the new one before signing with the old counter.
- The subsections Packing (`SPC-docs-state-md-packing`) and Sparse State Trees (`SPC-docs-state-md-sparse-state-trees`) refine this scheme.

Location: `bip-XXXX/docs/state.md` lines 49-111 at R4 (`PIN-R4-bip`, `SHRINCS/bips` commit `7bfbd44`, blob `67ab237b`). The heading is at line 49 and the next heading ("Packing") is at line 112. The blob is the one `SPC-docs-state-md` pins as `docs/state.md` at R1, so the line numbers are the same there. Links to `SPC-docs-state-md` and `SPC-on-managing-state` cross baselines: both are pinned at R1, and the R4 `bip-XXXX.md` keeps the R1 line numbers of On Managing State (2974-3001).

This description is my own summary and makes no judgement about whether the advice is sound. The file states no licence of its own, so nothing is quoted. Read the pinned text before relying on it.
