---
id: "FND-136751"
type: "finding"
title: "p521/src/scalar_impl.h:176-233 omits p521_scalar_set_int (defined at L235-240)"
summary: "A merged review note on libsecp521r1 attributes p521/src/scalar_impl.h lines 176-233 to p521_scalar_set_int. Lines 176-233 actually cover p521_scalar_set_b66_wide (line 176), p521_scalar_set_b66 (line 209), p521_scalar_set_b66_seckey (line 226) with zero occurrences of p521_scalar_set_int; p521"
authors: [1548902]
created: "2026-12-20T06:44:20Z"
updated: "2026-12-20T06:44:20Z"
license: "MIT"
baseline: "R4"
task: "TASK-108233"
lease: "LSE-152483"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Objective symbol or line-range citation discrepancy in a merged graveyard record against pinned source; no runtime defect is claimed."
claim: "Merged record GRV-077372 (line 57) attributes p521/src/scalar_impl.h lines 176-233 to p521_scalar_set_int, whereas lines 176-233 lie inside p521_scalar_set_b66_wide (line 176), p521_scalar_set_b66 (line 209), p521_scalar_set_b66_seckey (line 226) with zero occurrences of p521_scalar_set_int, and p521_scalar_set_int is defined at lines 235-240."
targets:
  - "GRV-077372"
  - "IMP-ext-libsecp521r1"
assumptions:
  - "Evaluation is strictly against rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "In rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, p521/src/scalar_impl.h (blob 8278df4baf268279963cdadd4825db7f699ccb2d, 885 lines) covers p521_scalar_set_b66_wide (line 176), p521_scalar_set_b66 (line 209), p521_scalar_set_b66_seckey (line 226) across lines 176-233 with zero occurrences of p521_scalar_set_int, while p521_scalar_set_int is defined at lines 235-240."
finder_confidence: 0.99
prior_art: "Cites merged record GRV-077372 as the subject of this citation discrepancy; no prior finding reports this p521_scalar_set_int discrepancy in GRV-077372. Extends IMP-ext-libsecp521r1 record hygiene beyond prior record FND-106428."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "176-233"
    symbol: "p521_scalar_set_b66_wide, p521_scalar_set_b66 (p521_scalar_set_int is defined at L235-240)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L176-L233"
evidence_receipts:
  - claim: "p521/src/scalar_impl.h lines 176-233 cover p521_scalar_set_b66_wide (line 176), p521_scalar_set_b66 (line 209), p521_scalar_set_b66_seckey (line 226) (0 hits for p521_scalar_set_int); p521_scalar_set_int is defined at lines 235-240."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static full-repository verification at commit 5576d1da62415864b2046e0e208ad63f89d95258."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-077372"
  - type: "cites"
    target: "FND-106428"
follow_ups:
  - title: "Locate the actual cond_add usage in the p521 field safegcd implementation"
    question: "Can the relevant safegcd field implementation showing the cond_add reads and the local copy be provided so the question can be answered factually? Without that code, the rationale cannot be determined from the excerpts alone."
    why: "The answer depends on source code that was not included in the provided excerpts."
    targets: ["IMP-ext-libsecp521r1"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Verify function attribution in the merged libsecp521r1 review note"
    question: "Does the merged review note correctly attribute the scalar_impl region to p521_scalar_set_b66_wide, p521_scalar_set_b66, and p521_scalar_set_b66_seckey rather than p521_scalar_set_int? The discrepancy context indicates p521_scalar_set_int does not appear in that region."
    why: "Confirming the corrected attribution prevents propagation of a citation error in documentation."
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

A merged review note on `libsecp521r1` cites `p521/src/scalar_impl.h` lines `176-233` and lists `p521_scalar_set_int` as the symbol in that range.

## The issue

This is an objective line-range misattribution in a merged review note, not a runtime defect in `libsecp521r1`. In `p521/src/scalar_impl.h` at commit `5576d1da62415864b2046e0e208ad63f89d95258`, lines `176-233` cover p521_scalar_set_b66_wide (line 176), p521_scalar_set_b66 (line 209), p521_scalar_set_b66_seckey (line 226) and do not contain `p521_scalar_set_int`; the actual definition of `p521_scalar_set_int` is at lines 235-240.

## Does it matter

Low impact. Reviewers and indexers following the review note cannot locate `p521_scalar_set_int` at `p521/src/scalar_impl.h` lines `176-233` and instead land on `p521_scalar_set_b66_wide, p521_scalar_set_b66`.

## What would fix it

Cite `p521/src/scalar_impl.h` lines 235-240 when referring to `p521_scalar_set_int`, or attribute lines `176-233` to `p521_scalar_set_b66_wide, p521_scalar_set_b66`.

## Words I introduce

None.

## Method

1. Read `graveyard/GRV-077372.md` line 57 and extracted the `PIN-EXT-ext-libsecp521r1` citation (`p521/src/scalar_impl.h` lines `176-233`, symbol `p521_scalar_set_int`).
2. Verified `git hash-object` on `p521/src/scalar_impl.h` at commit `5576d1da62415864b2046e0e208ad63f89d95258` matches blob `8278df4baf268279963cdadd4825db7f699ccb2d`.
3. Audited `p521/src/scalar_impl.h` lines `176-233` (p521_scalar_set_b66_wide (line 176), p521_scalar_set_b66 (line 209), p521_scalar_set_b66_seckey (line 226)) and checked the full repository at commit `5576d1da62415864b2046e0e208ad63f89d95258`.

## Task Question (TASK-108233)

The provided source excerpts do not include the code in question, so no factual basis exists to explain why cond_add is read directly in some places while a local copy is made elsewhere. The only excerpt content concerns a misattributed review note about p521_scalar_set_b66_wide, p521_scalar_set_b66, and p521_scalar_set_b66_seckey in scalar_impl, which is unrelated to cond_add usage. Any explanation of the direct reads versus the local copy would require the actual field-safegcd implementation, which was not supplied.

