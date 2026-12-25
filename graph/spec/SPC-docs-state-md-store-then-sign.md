---
id: "SPC-docs-state-md-store-then-sign"
type: "spec-section"
title: "docs/state.md: Store-then-Sign"
summary: "Commit the state update to durable storage before the signing code runs, not merely before the signature is released, because a signature made first can leak through side channels or shared memory. Storage faults must still be guarded against, and with several media every one is updated first."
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
    lines: "36-48"
    symbol: "Store-then-Sign"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX/docs/state.md#L36-L48"
links:
  - type: "part-of"
    target: "SPC-docs-state-md"
  - type: "depends-on"
    target: "SPC-on-managing-state"
    note: "serves the rule to increment the counter, or record exhaustion, in persistent storage before an FXMSS signature is returned"
license: "MIT"
---

# docs/state.md: Store-then-Sign

- Line 38: the wallet updates the state and makes sure the change is durably committed before it calls the SHRINCS signing code.
- Lines 40-42: the reason. A signature computed before the commit can escape through side channels or shared memory even if it is never handed out, while committing first makes reuse much less likely.
- Lines 44-45: fault injection against the storage medium still has to be mitigated, and no signature is made until the signer is confident the storage cannot be rolled back.
- Line 47: with several storage media (Redundancy), the update is committed to all of them before signing.
- This is an earlier point than the normative rule, which orders the counter update before the signature is returned to the caller.

Location: `bip-XXXX/docs/state.md` lines 36-48 at R4 (`PIN-R4-bip`, `SHRINCS/bips` commit `7bfbd44`, blob `67ab237b`). The heading is at line 36 and the next heading ("Offloading") is at line 49. The blob is the one `SPC-docs-state-md` pins as `docs/state.md` at R1, so the line numbers are the same there. Links to `SPC-docs-state-md` and `SPC-on-managing-state` cross baselines: both are pinned at R1, and the R4 `bip-XXXX.md` keeps the R1 line numbers of On Managing State (2974-3001).

This description is my own summary and makes no judgement about whether the advice is sound. The file states no licence of its own, so nothing is quoted. Read the pinned text before relying on it.
