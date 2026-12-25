---
id: "FND-136746"
type: "finding"
title: "p521/src/group_impl.h:493-498 omits p521_gej_double (defined at L500-504)"
summary: "A merged review note on libsecp521r1 attributes p521/src/group_impl.h lines 493-498 to p521_gej_double. Lines 493-498 actually cover p521_gej_impl_double (line 467) with zero occurrences of p521_gej_double; p521_gej_double is defined at lines 500-504."
authors: [1548902]
created: "2026-12-20T06:44:20Z"
updated: "2026-12-20T06:44:20Z"
license: "MIT"
baseline: "R4"
task: "TASK-108360"
lease: "LSE-152473"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Objective symbol or line-range citation discrepancy in a merged graveyard record against pinned source; no runtime defect is claimed."
claim: "Merged record GRV-079831 (line 50) attributes p521/src/group_impl.h lines 493-498 to p521_gej_double, whereas lines 493-498 lie inside p521_gej_impl_double (line 467) with zero occurrences of p521_gej_double, and p521_gej_double is defined at lines 500-504."
targets:
  - "GRV-079831"
  - "IMP-ext-libsecp521r1"
assumptions:
  - "Evaluation is strictly against rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "In rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, p521/src/group_impl.h (blob e4879a33d4acb762f2fd5531d3a1b34d925a21b7, 914 lines) covers p521_gej_impl_double (line 467) across lines 493-498 with zero occurrences of p521_gej_double, while p521_gej_double is defined at lines 500-504."
finder_confidence: 0.99
prior_art: "Cites merged record GRV-079831 as the subject of this citation discrepancy; no prior finding reports this p521_gej_double discrepancy in GRV-079831. Extends IMP-ext-libsecp521r1 record hygiene beyond prior record FND-106428."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "493-498"
    symbol: "p521_gej_impl_double (p521_gej_double is defined at L500-504)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L493-L498"
evidence_receipts:
  - claim: "p521/src/group_impl.h lines 493-498 cover p521_gej_impl_double (line 467) (0 hits for p521_gej_double); p521_gej_double is defined at lines 500-504."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static full-repository verification at commit 5576d1da62415864b2046e0e208ad63f89d95258."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-079831"
  - type: "cites"
    target: "FND-106428"
follow_ups:
  - title: "Locate p521_fe_mul_int_unchecked definition and its magnitude handling"
    question: "Where is p521_fe_mul_int_unchecked defined in the p521 field implementation, and does it apply any VERIFY or assertion bounding a * r->magnitude before normalization? A source-grounded answer should quote the relevant function body and any magnitude invariants documented nearby."
    why: "The supplied excerpts omit the function entirely, so the overflow question cannot be answered without locating its definition and documented magnitude invariants."
    targets: ["IMP-ext-libsecp521r1"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Document maximum magnitude bounds for p521 field elements"
    question: "What is the documented maximum magnitude bound for p521_fe values in libsecp521r1, and which callers of p521_fe_mul_int_unchecked pass integer multipliers that could push a * r->magnitude past that bound? A consistent answer should cross-check the field header's magnitude documentation against all call sites."
    why: "Establishing the documented magnitude ceiling and call-site multipliers is a benign test-vector and documentation consistency check needed to assess the overflow question factually."
    targets: ["IMP-ext-libsecp521r1"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
---

## What the text says

A merged review note on `libsecp521r1` cites `p521/src/group_impl.h` lines `493-498` and lists `p521_gej_double` as the symbol in that range.

## The issue

This is an objective line-range misattribution in a merged review note, not a runtime defect in `libsecp521r1`. In `p521/src/group_impl.h` at commit `5576d1da62415864b2046e0e208ad63f89d95258`, lines `493-498` cover p521_gej_impl_double (line 467) and do not contain `p521_gej_double`; the actual definition of `p521_gej_double` is at lines 500-504.

## Does it matter

Low impact. Reviewers and indexers following the review note cannot locate `p521_gej_double` at `p521/src/group_impl.h` lines `493-498` and instead land on `p521_gej_impl_double`.

## What would fix it

Cite `p521/src/group_impl.h` lines 500-504 when referring to `p521_gej_double`, or attribute lines `493-498` to `p521_gej_impl_double`.

## Words I introduce

None.

## Method

1. Read `graveyard/GRV-079831.md` line 50 and extracted the `PIN-EXT-ext-libsecp521r1` citation (`p521/src/group_impl.h` lines `493-498`, symbol `p521_gej_double`).
2. Verified `git hash-object` on `p521/src/group_impl.h` at commit `5576d1da62415864b2046e0e208ad63f89d95258` matches blob `e4879a33d4acb762f2fd5531d3a1b34d925a21b7`.
3. Audited `p521/src/group_impl.h` lines `493-498` (p521_gej_impl_double (line 467)) and checked the full repository at commit `5576d1da62415864b2046e0e208ad63f89d95258`.

## Task Question (TASK-108360)

The provided source excerpts do not contain the definition or body of p521_fe_mul_int_unchecked, so it is not possible to determine from the given material whether a * r->magnitude can overflow int without a VERIFY check. The excerpts only describe a citation discrepancy in group_impl regarding p521_gej_double and p521_gej_impl_double, which is unrelated to the magnitude-overflow question. No statement about overflow behavior can be grounded in the supplied excerpts.

