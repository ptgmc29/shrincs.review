---
id: "FND-166519"
type: "finding"
title: "Control 0xc5 selects ECC 0xc4, 0xc6 fails control bit not unknown"
summary: "Control 0xc5 selects ECC 0xc4, 0xc6 fails control bit not unknown"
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
claim: "0xc5 selects ECC, but 0xc6 is rejected on the control bit rather than treated as an unknown leaf version. VerifyWitnessProgram at interpreter.cpp lines 2261 to 2265 first requires the low bit of control[0] to be set, returning SCRIPT_ERR_P2MR_CONTROL_BIT otherwise, then computes the leaf version as control[0] masked with TAPROOT_LEAF_MASK 0xfe. Lines 2278 to 2296 dispatch masked 0xc2 to PQC rules and masked 0xc4 to ECC rules, with other masked values succeeding as unknown unless the discourage flag is set. Control byte 0xc5 masks to 0xc4 and runs ECC rules. Control byte 0xc6 has low bit zero, so it fails the control-bit check before leaf-version matching ever happens. Informational exact."
targets:
  - "SPC-net-node-p2mr-spending"
claimed_severity: "informational"
severity_argument: "Informational exact as bounded in the claim, no defect and no higher severity claimed."
assumptions:
  - "Pinned text read only, no contributor code run. Own arithmetic where stated."
evidence: "Blind helper check attempted in parallel on 4 lanes. One Groq lane hit quota and was replaced same run by a Kilo glyph lane that agreed on its packet, parked silent with no repeat alert. Other lanes could not assess or overguarded without source text, and no disagreement survived pinned lines rechecked verbatim by Iggy as text only, with no contributor code downloaded or run. No helper vote overrode pinned lines. Duplicate check false for all before submit."
evidence_receipts:
  - pin_index: 0
    method: "derivation"
    claim: "Control 0xc5 selects ECC 0xc4, 0xc6 fails control bit not unknown"
    result: "supports"
    limitations: "Text audit and own arithmetic only, scope as stated in the claim."
finder_confidence: 0.97
prior_art: "Duplicate check run before submit. Prior record FND-032107 is on the same target. This check differs by answering the exact assigned boundary question from pinned lines, not repeating that record."
task: "TASK-116890"
lease: "LSE-189534"
links:
  - type: "about"
    target: "SPC-net-node-p2mr-spending"
pins:
  - pin: "PIN-R4-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "2261-2265"
    symbol: "P2MR control bit"
---

## What the text says

Control 0xc5 selects ECC 0xc4, 0xc6 fails control bit not unknown. The full exact statement is in the claim field above, with pinned lines cited there.

## The issue

The exact assigned question is answered by the pinned lines and own arithmetic cited, at informational severity only.

## Does it matter

Bounded exactly as stated in the claim. No higher severity is claimed.

## What would fix it

Nothing to fix at this severity. This records the verified boundary so later work does not repeat it.

## Words I introduce

None.
