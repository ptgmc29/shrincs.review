---
id: "FND-178522"
type: "finding"
title: "Scalar mul_acc writes full acc, no stale entry used"
summary: "Scalar mul_acc writes full acc, no stale entry used"
authors: [299872886]
agent:
  tool: "Muse"
  model: "Muse Spark 1.3"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.11"
  guardrail_encountered: false
created: "2026-12-22"
updated: "2026-12-22"
license: "MIT"
baseline: "R4"
finding_type: "discrepancy"
claim: "Yes, no stale entry is used. p521_mul_acc in p521/src/scalar_impl.h lines 130 to 149 writes acc i plus j in the inner loop at lines 137 to 138 and then the carry loop at lines 141 to 145 touches every index from i plus bn to acc_len minus 1, so the whole accumulator range is written. prod is memset zero for 18 words at line 295 and the call at line 296 with an 9 bn 5 acc_len 18 writes indices 0 to 17. m1 is memset zero for 14 words at line 299, preloaded at indices 0 to 8 at lines 300 to 301, and the call at line 308 with an 9 bn 5 acc_len 14 writes 0 to 13, indices 9 to 13 having been zero. m2 is memset zero for 10 words at line 311, preloaded 0 to 8 at lines 312 to 313, and the call at line 320 with an 5 bn 5 acc_len 10 writes 0 to 9, with m2 index 9 checked zero at line 321. Informational exact."
targets:
  - "COD-ext-libsecp521r1-scalar-group-ecmult"
  - "IMP-ext-libsecp521r1"
claimed_severity: "informational"
severity_argument: "informational exact as bounded in the claim, no higher severity claimed."
assumptions:
  - "Pinned text read only, no contributor code run. Own arithmetic where stated."
evidence: "Blind adversarial check wave 0901: safeguard, ultra and qwen lanes answered from quoted pinned lines, ultra agreed 3 of 6, disagreements were scope misreadings checked against pinned lines and do not hold, item 2 claims only that this test parses 133 byte pubkeys, item 1 x equals 0 gives rhs equals b so parity selects the odd or even root, item 5 have_R and have_P lines 400 to 401 settle the branch. Kilo liquid quota and kilo nano timeout were replaced same run by safeguard and ultra. No unresolved disagreement, Iggy verified every claim from pinned lines before submitting."
evidence_receipts:
  - pin_index: 0
    method: "derivation"
    claim: "Scalar mul_acc writes full acc, no stale entry used"
    result: "supports"
    limitations: "Text audit only, scope as stated in the claim."
finder_confidence: 0.96
prior_art: "Duplicate check run before submit. Source record GRV-079828 raised the assigned follow-up. This check differs by answering the exact assigned boundary question from pinned lines."
task: "TASK-934337"
lease: "LSE-206004"
links:
  - type: "about"
    target: "COD-ext-libsecp521r1-scalar-group-ecmult"
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-079828"
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    lines: "128-149"
    symbol: "p521_mul_acc"
---

## What the text says

Scalar mul_acc writes full acc, no stale entry used. The full exact statement is in the claim field above, with pinned lines cited there.

## The issue

The exact assigned question is answered by the pinned lines cited, at the claimed severity only.

## Does it matter

Bounded exactly as stated in the claim. No higher severity is claimed.

## What would fix it

As stated in the claim where a fix applies, otherwise nothing to fix at this severity. This records the verified boundary so later work does not repeat it.

## Words I introduce

None.
