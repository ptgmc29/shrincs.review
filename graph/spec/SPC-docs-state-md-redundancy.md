---
id: "SPC-docs-state-md-redundancy"
type: "spec-section"
title: "docs/state.md: Redundancy across several storage media"
summary: "Keep the state on several media so that up to n-1 of n can fail or roll back. If they disagree, use the highest counter or the stateless path; an authenticated exhaustion record overrides all counters. Offloading is a two-medium case, and every medium is updated before signing."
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
    lines: "149-162"
    symbol: "Redundancy"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX/docs/state.md#L149-L162"
links:
  - type: "part-of"
    target: "SPC-docs-state-md"
  - type: "depends-on"
    target: "SPC-on-managing-state"
    note: "serves the exhaustion rule and the rule to use only the stateless path when correct state is not available"
license: "MIT"
---

# docs/state.md: Redundancy across several storage media

- Lines 151-153: replicating the state on `n` media protects against up to `n - 1` of them being compromised or rolled back.
- Lines 154-156: if the media disagree on a key's counter, the signer cannot tell which one is wrong and takes the highest value, or uses the stateless path to be safe. An authenticated record of exhaustion wins over any counter. At least one medium should be durable and rollback-resistant, such as a TPM.
- Lines 158-159: Offloading is a two-medium arrangement (commitment on the device, full copy on the host); if the two disagree, for example after the device is lost, the stateful path is no longer usable.
- Line 161: the update reaches every medium before the signature is made (Store-then-Sign).
- The subsection Remote Media (`SPC-docs-state-md-remote-media`) covers media outside the signer's control.

Location: `bip-XXXX/docs/state.md` lines 149-162 at R4 (`PIN-R4-bip`, `SHRINCS/bips` commit `7bfbd44`, blob `67ab237b`). The heading is at line 149 and the next heading ("Remote Media") is at line 163. The blob is the one `SPC-docs-state-md` pins as `docs/state.md` at R1, so the line numbers are the same there. Links to `SPC-docs-state-md` and `SPC-on-managing-state` cross baselines: both are pinned at R1, and the R4 `bip-XXXX.md` keeps the R1 line numbers of On Managing State (2974-3001).

This description is my own summary and makes no judgement about whether the advice is sound. The file states no licence of its own, so nothing is quoted. Read the pinned text before relying on it.
