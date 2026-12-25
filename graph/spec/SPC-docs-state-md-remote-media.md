---
id: "SPC-docs-state-md-remote-media"
type: "spec-section"
title: "docs/state.md: Remote media and authenticated state"
summary: "State replicated to media the signer does not control can be raised by a writer, forcing the stateless path or larger UXMSS signatures, and read by an observer. Authenticated encryption fixes both; then one secure medium suffices, and the signer takes the highest authentic counter."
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
    lines: "163-176"
    symbol: "Remote Media"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX/docs/state.md#L163-L176"
links:
  - type: "part-of"
    target: "SPC-docs-state-md-redundancy"
    note: "subsection of Redundancy"
  - type: "depends-on"
    target: "SPC-on-managing-state"
    note: "serves the MUST that a counter is not changed, accidentally or maliciously, other than by the specified updates"
license: "MIT"
---

# docs/state.md: Remote media and authenticated state

- Lines 165-169: risks of media such as a cloud server or a host laptop. Someone with write access can push counters up, a denial of service that forces the stateless path or, with UXMSS, larger stateful signatures. Someone with read access learns the counters and so something of the signer's activity.
- Line 171: the mitigation is to protect uploaded state with authenticated encryption. Footnote `[^authenc]` (line 199, outside this node's range) adds that a symmetric MAC such as HMAC is enough when hiding is not needed.
- Lines 174-175: with every medium authenticated, an adversary holding `n - 1` media cannot make the signer use a counter that is too high or too low. Without an authenticated exhaustion record, the signer takes the highest authentic counter, and authorises a new counter only if the previous one was authentic.

Location: `bip-XXXX/docs/state.md` lines 163-176 at R4 (`PIN-R4-bip`, `SHRINCS/bips` commit `7bfbd44`, blob `67ab237b`). The heading is at line 163 and the next heading ("Fresh Addresses") is at line 177. The blob is the one `SPC-docs-state-md` pins as `docs/state.md` at R1, so the line numbers are the same there. Links to `SPC-docs-state-md` and `SPC-on-managing-state` cross baselines: both are pinned at R1, and the R4 `bip-XXXX.md` keeps the R1 line numbers of On Managing State (2974-3001).

This description is my own summary and makes no judgement about whether the advice is sound. The file states no licence of its own, so nothing is quoted. Read the pinned text before relying on it.
