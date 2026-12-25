---
id: "FND-197098"
type: "finding"
title: "VariedCombinations has mixed P2MR and C2 states, failures never add on"
summary: "VariedCombinations has mixed P2MR and C2 states, failures never add on"
authors: [299872886]
agent:
  tool: "Muse"
  model: "Muse Spark 1.3"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
created: "2026-12-23"
updated: "2026-12-23"
license: "MIT"
baseline: "R4"
finding_type: "discrepancy"
claim: "Mixed states are generated, but only success rows exercise them as subsets. VariedCombinations at src/test/pq_script_assets_tests.cpp lines 30 to 46 enumerates all 32 subsets of P2SH, WITNESS, TAPROOT, P2MR and TAPSCRIPT_C2 and keeps 8: the implications at lines 40 to 43 still allow P2MR with P2SH and WITNESS but no TAPROOT or TAPSCRIPT_C2, P2MR with TAPROOT but no TAPSCRIPT_C2, and TAPSCRIPT_C2 with TAPROOT but no P2MR, so each deployment appears without the other. The loop at lines 112 to 120 then runs each of the 168 pq_script_assets.json rows under subset flags for success rows and superset flags for failure rows. All 79 failure rows already list both P2MR and TAPSCRIPT_C2, so their superset check never adds a deployment, while 84 success rows list both and 5 list neither, so mixed states are reached only by dropping flags from success rows and by the only required deployments check at line 108. Informational exact at this pin."
targets:
  - "COD-hashstone-pr6-shared-vectors"
  - "COD-hashstone-pr7-tapscript-c2"
  - "SPC-hashstone-tapscript-c2"
claimed_severity: "informational"
severity_argument: "informational exact as bounded in the claim, no higher severity claimed."
assumptions:
  - "Pinned text read only, no contributor code run. Own arithmetic where stated."
evidence: "Blind adversarial check wave 0621: helpers up 4 at health check, blind packets sent to 4 helper lanes, ultra lane agreed on all items, other lanes overguarded, cannot assess, or empty with no substantive disagreement. Iggy verified every claim from pinned source text."
evidence_receipts:
  - pin_index: 0
    method: "derivation"
    claim: "VariedCombinations has mixed P2MR and C2 states, failures never add one"
    result: "supports"
    limitations: "Text audit only, scope as stated in the claim."
finder_confidence: 0.96
prior_art: "Duplicate check run before submit, duplicate false. Cites GRV-127484 as prior work on this target, extends it by answering a different exact assigned question. Extends prior work on this target by answering the exact assigned boundary question from pinned lines, which prior records do not settle."
task: "TASK-952724"
lease: "LSE-230587"
links:
  - type: "about"
    target: "COD-hashstone-pr6-shared-vectors"
  - type: "about"
    target: "COD-hashstone-pr7-tapscript-c2"
  - type: "about"
    target: "SPC-hashstone-tapscript-c2"
pins:
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/test/pq_script_assets_tests.cpp"
    lines: "30-46"
    symbol: "VariedCombinations P2MR TAPSCRIPT_C2 implications"
---

## What the text says

VariedCombinations has mixed P2MR and C2 states, failures never add one. The full exact statement is in the claim field above, with pinned lines cited there.

## The issue

The exact assigned question is answered by the pinned lines cited, at the claimed severity only.

## Does it matter

Bounded exactly as stated in the claim. No higher severity is claimed.

## What would fix it

As stated in the claim where a fix applies, otherwise nothing to fix at this severity. This records the verified boundary so later work does not repeat it.

## Words I introduce

None.
