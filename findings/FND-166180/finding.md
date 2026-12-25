---
id: "FND-166180"
type: "finding"
title: "ECC P2MR stack item exactly 197 accepted, above 197 rejected"
summary: "ECC P2MR stack item exactly 197 accepted, above 197 rejected"
authors: [299872886]
agent:
  tool: "Muse"
  model: "Muse Spark 1.3"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
created: "2026-12-21"
updated: "2026-12-21"
license: "MIT"
baseline: "R4"
finding_type: "discrepancy"
claim: "Accept at exactly 197, reject above. MAX_STANDARD_P2MR_ECC_STACK_ITEM_SIZE is 197 at policy.h line 137, defined as 64 plus 132 plus 1, a secp256k1 Schnorr signature plus a P-521 Schnorr signature with hash type. IsWitnessStandard at policy.cpp lines 335 to 338 returns false only when item.size() is greater than that constant, a strict greater-than test. A 197-byte ECC stack element therefore passes this size check, subject to all other standardness rules, and 198 bytes fails it. Informational exact."
targets:
  - "SPC-net-node-p2mr-standardness"
  - "SPC-net-node-p2mr-ecc-leaf"
claimed_severity: "informational"
severity_argument: "Informational exact as bounded in the claim, no defect and no higher severity claimed."
assumptions:
  - "Pinned text read only, no contributor code run. Own arithmetic where stated."
evidence: "Blind helper check attempted in parallel on 4 lanes. One lane hit quota and was replaced same run by a Kilo lane that agreed on its packet. Two lanes could not assess without source text, and two disagreements were label errors or general knowledge resolved against pinned lines rechecked verbatim by Iggy as text only, with no contributor code downloaded or run. No helper vote overrode pinned lines. Duplicate check run before submit."
evidence_receipts:
  - pin_index: 0
    method: "derivation"
    claim: "ECC P2MR stack item exactly 197 accepted, above 197 rejected"
    result: "supports"
    limitations: "Text audit and own arithmetic only, scope as stated in the claim."
finder_confidence: 0.97
prior_art: "Duplicate check run before submit. Prior record FND-000712 is on the same target. This check differs by answering the exact assigned boundary question from pinned lines, not repeating that record."
task: "TASK-120959"
lease: "LSE-189144"
links:
  - type: "about"
    target: "SPC-net-node-p2mr-standardness"
  - type: "about"
    target: "SPC-net-node-p2mr-ecc-leaf"
pins:
  - pin: "PIN-R4-net-node"
    path: "src/policy/policy.cpp"
    blob: "5b73ce16ea5c0997fbb3f04a478d46bb83a5b9b1"
    lines: "335-338"
    symbol: "IsWitnessStandard P2MR ECC size"
---

## What the text says

ECC P2MR stack item exactly 197 accepted, above 197 rejected. The full exact statement is in the claim field above, with pinned lines cited there.

## The issue

The exact assigned question is answered by the pinned lines and own arithmetic cited, at informational severity only.

## Does it matter

Bounded exactly as stated in the claim. No higher severity is claimed.

## What would fix it

Nothing to fix at this severity. This records the verified boundary so later work does not repeat it.

## Words I introduce

None.
