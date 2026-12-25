---
id: "SPC-docs-state-md-problems"
type: "spec-section"
title: "docs/state.md: Problems (why signer state is hard)"
summary: "Opening section of the state guide: each SHRINCS key carries a counter of stateful signatures issued, kept in durable, rollback-resistant, tamper-proof storage that the reference code leaves to the caller; reusing a counter lets an observer forge, and tracking many keys costs a bit or byte each."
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
    lines: "8-22"
    symbol: "Problems"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX/docs/state.md#L8-L22"
links:
  - type: "part-of"
    target: "SPC-docs-state-md"
  - type: "depends-on"
    target: "SPC-on-managing-state"
    note: "restates the counter, the reuse-is-fatal argument and the storage properties that the normative rules require"
license: "MIT"
---

# docs/state.md: Problems (why signer state is hard)

- Lines 10-14: the stateful path uses FXMSS, and every key has a state counter equal to the number of signatures it has issued. The counter, or a record that the key is exhausted, belongs in persistent, durable, rollback-resistant and tamper-proof storage. The reference signer interface provides no storage, so wallets and SDKs must supply it.
- Line 16: signing two different messages with the same key and counter gives an observer of both signatures the means to forge.
- Lines 18-19: storage cost. A naive signer holding `n` keys needs at least one used/unused bit per key; with UXMSS it more likely keeps a one-byte counter per key.
- Line 21 introduces the defensive measures that the following sections describe.

Location: `bip-XXXX/docs/state.md` lines 8-22 at R4 (`PIN-R4-bip`, `SHRINCS/bips` commit `7bfbd44`, blob `67ab237b`). The heading is at line 8 and the next heading ("Simple Tips") is at line 23. The blob is the one `SPC-docs-state-md` pins as `docs/state.md` at R1, so the line numbers are the same there. Links to `SPC-docs-state-md` and `SPC-on-managing-state` cross baselines: both are pinned at R1, and the R4 `bip-XXXX.md` keeps the R1 line numbers of On Managing State (2974-3001).

This description is my own summary and makes no judgement about whether the advice is sound. The file states no licence of its own, so nothing is quoted. Read the pinned text before relying on it.
