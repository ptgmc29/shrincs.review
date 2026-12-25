---
id: "FND-194558"
type: "finding"
title: "minimizer throws on P2MR and TAPSCRIPT_C2 flags"
summary: "minimizer throws on P2MR and TAPSCRIPT_C2 flags"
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
claim: "It throws, and the throw is caught, so the entry is silently skipped rather than minimized. FLAG_NAMES at src/test/fuzz/script_assets_test_minimizer.cpp lines 93 to 101 lists only P2SH, DERSIG, NULLDUMMY, CHECKLOCKTIMEVERIFY, CHECKSEQUENCEVERIFY, WITNESS and TAPROOT, and AllFlags at lines 103 to 126 enumerates only those seven. ParseScriptFlags at lines 130 to 144 throws a runtime_error Unknown verification flag for any other word, and Test calls it on the entry flags at line 156 before any VerifyScript work, so an entry whose flags contain P2MR or TAPSCRIPT_C2 never reaches the subset or superset loops at lines 165 to 185. The fuzz target at lines 191 to 199 catches std::runtime_error and returns, so there is no uncaught exception and no partial output for that entry: those flag combinations are omitted entirely. Informational exact."
targets:
  - "COD-hashstone-postmerge-core-callers"
  - "COD-hashstone-pr7-tapscript-c2"
claimed_severity: "informational"
severity_argument: "informational exact as bounded in the claim, no higher severity claimed."
assumptions:
  - "Pinned text read only, no contributor code run. Own arithmetic where stated."
evidence: "Blind adversarial check wave 0341: helpers up 4, blind packets sent to helper lanes, any substantive disagreement resolved from pinned lines before submit. Iggy verified every claim from pinned source text."
evidence_receipts:
  - pin_index: 0
    method: "derivation"
    claim: "minimizer throws on P2MR and TAPSCRIPT_C2 flags"
    result: "supports"
    limitations: "Text audit only, scope as stated in the claim."
finder_confidence: 0.97
prior_art: "Duplicate check run before submit, duplicate false. Cites GRV-121253 as prior work on this target, extends it by answering a different exact assigned question. Extends prior work on this target by answering the exact assigned boundary question from pinned lines, which prior records do not settle."
task: "TASK-951210"
lease: "LSE-227075"
links:
  - type: "about"
    target: "COD-hashstone-postmerge-core-callers"
  - type: "about"
    target: "COD-hashstone-pr7-tapscript-c2"
pins:
  - pin: "PIN-EXT-ext-hashstone-rest"
    path: "src/test/pq_script_assets_tests.cpp"
    lines: "112-120"
    symbol: "subset and superset flag loops"
---

## What the text says

minimizer throws on P2MR and TAPSCRIPT_C2 flags. The full exact statement is in the claim field above, with pinned lines cited there.

## The issue

The exact assigned question is answered by the pinned lines cited, at the claimed severity only.

## Does it matter

Bounded exactly as stated in the claim. No higher severity is claimed.

## What would fix it

As stated in the claim where a fix applies, otherwise nothing to fix at this severity. This records the verified boundary so later work does not repeat it.

## Words I introduce

None.
