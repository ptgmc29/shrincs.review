---
id: "FND-195358"
type: "finding"
title: "No named P2MR only c2 vector, valid spends cover it unnamed"
summary: "No named P2MR only c2 vector, valid spends cover it unnamed"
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
claim: "No named single deployment vector, but unnamed coverage exists for valid spends. feature_p2mr.py runs its c2 leaves under FLAGS_ALL and its only inactive case at line 290 turns both P2MR and TAPSCRIPT_C2 off, so it never isolates P2MR active with TAPSCRIPT_C2 inactive. pq_script_assets_tests.cpp lines 29 to 45 builds every chain possible combination of the varied flags, requiring only witness for P2MR and taproot for TAPSCRIPT_C2, so P2MR on with TAPSCRIPT_C2 off is included, and lines 112 to 116 rerun every valid spend under every subset of its flags expecting success. The valid p2mr shrincs, c2_drop and p521 asset rows therefore do execute a 0xc2 leaf inside P2MR with P2MR active and TAPSCRIPT_C2 inactive, succeeding as an unknown leaf version, but no row names that combination and no invalid c2 spend is pinned under it, since invalid rows are only rerun under supersets at lines 117 to 119. An explicit named vector, ideally an invalid signature c2 spend succeeding under P2MR only, would pin the semantics. Informational exact."
targets:
  - "COD-hashstone-pr7-p2mr-witness"
  - "COD-hashstone-pr7-policy-deployment"
claimed_severity: "informational"
severity_argument: "informational exact as bounded in the claim, no higher severity claimed."
assumptions:
  - "Pinned text read only, no contributor code run. Own arithmetic where stated."
evidence: "Blind adversarial check wave 0431x: helpers up 4, blind packets sent to helper lanes, any substantive disagreement resolved from pinned lines before submit. Iggy verified every claim from pinned source text."
evidence_receipts:
  - pin_index: 0
    method: "derivation"
    claim: "No named P2MR only c2 vector, valid spends cover it unnamed"
    result: "supports"
    limitations: "Text audit only, scope as stated in the claim."
finder_confidence: 0.96
prior_art: "Duplicate check run before submit, duplicate false. Cites GRV-122058 as prior work on this target, extends it by answering a different exact assigned question. Extends prior work on this target by answering the exact assigned boundary question from pinned lines, which prior records do not settle."
task: "TASK-951678"
lease: "LSE-228228"
links:
  - type: "about"
    target: "COD-hashstone-pr7-p2mr-witness"
  - type: "about"
    target: "COD-hashstone-pr7-policy-deployment"
pins:
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/test/pq_script_assets_tests.cpp"
    lines: "29-45"
    symbol: "VariedCombinations P2MR TAPSCRIPT_C2 subsets"
---

## What the text says

No named P2MR only c2 vector, valid spends cover it unnamed. The full exact statement is in the claim field above, with pinned lines cited there.

## The issue

The exact assigned question is answered by the pinned lines cited, at the claimed severity only.

## Does it matter

Bounded exactly as stated in the claim. No higher severity is claimed.

## What would fix it

As stated in the claim where a fix applies, otherwise nothing to fix at this severity. This records the verified boundary so later work does not repeat it.

## Words I introduce

None.
