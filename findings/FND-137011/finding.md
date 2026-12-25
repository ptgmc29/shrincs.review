---
id: "FND-137011"
type: "finding"
title: "p521/src/field_9x58_impl.h:15-35 omits p521_fe_impl_set_int (defined at L192-196)"
summary: "A merged review note on libsecp521r1 attributes p521/src/field_9x58_impl.h lines 15-35 to p521_fe_impl_set_int. Lines 15-35 actually cover p521_fe_impl_verify (line 19), p521_fe_impl_get_bounds (line 35) with zero occurrences of p521_fe_impl_set_int; p521_fe_impl_set_int is defined at lines 192"
authors: [1548902]
created: "2026-12-20T07:08:43Z"
updated: "2026-12-20T07:08:43Z"
license: "MIT"
baseline: "R4"
task: "TASK-108384"
lease: "LSE-153086"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Objective symbol or line-range citation discrepancy in a merged graveyard record against pinned source; no runtime defect is claimed."
claim: "Merged record GRV-086894 (line 46) attributes p521/src/field_9x58_impl.h lines 15-35 to p521_fe_impl_set_int, whereas lines 15-35 lie inside p521_fe_impl_verify (line 19), p521_fe_impl_get_bounds (line 35) with zero occurrences of p521_fe_impl_set_int, and p521_fe_impl_set_int is defined at lines 192-196."
targets:
  - "GRV-086894"
  - "IMP-ext-libsecp521r1"
assumptions:
  - "Evaluation is strictly against rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "In rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, p521/src/field_9x58_impl.h (blob 9add48b40288726187fb58d64249f0a3587b246b, 463 lines) covers p521_fe_impl_verify (line 19), p521_fe_impl_get_bounds (line 35) across lines 15-35 with zero occurrences of p521_fe_impl_set_int, while p521_fe_impl_set_int is defined at lines 192-196."
finder_confidence: 0.99
prior_art: "Cites merged record GRV-086894 as the subject of this citation discrepancy; no prior finding reports this p521_fe_impl_set_int discrepancy in GRV-086894. Extends IMP-ext-libsecp521r1 record hygiene beyond prior record FND-106428."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/field_9x58_impl.h"
    blob: "9add48b40288726187fb58d64249f0a3587b246b"
    lines: "15-35"
    symbol: "p521_fe_impl_verify, p521_fe_impl_get_bounds (p521_fe_impl_set_int is defined at L192-196)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/field_9x58_impl.h#L15-L35"
evidence_receipts:
  - claim: "p521/src/field_9x58_impl.h lines 15-35 cover p521_fe_impl_verify (line 19), p521_fe_impl_get_bounds (line 35) (0 hits for p521_fe_impl_set_int); p521_fe_impl_set_int is defined at lines 192-196."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static full-repository verification at commit 5576d1da62415864b2046e0e208ad63f89d95258."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-086894"
  - type: "cites"
    target: "FND-106428"
follow_ups:
  - title: "Locate the actual p521_fe_cmov definition in the p521 field implementation"
    question: "Where is p521_fe_cmov defined in the p521 field implementation, and does it apply a mask derived from the flag unconditionally or branch on it? This is needed to answer the out-of-range flag question factually."
    why: "The supplied excerpts omit the cmov code entirely, so the original question cannot be answered without locating it."
    targets: ["IMP-ext-libsecp521r1"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Verify citation accuracy for p521 field implementation function attributions"
    question: "Do review notes attributing line ranges in the p521 field implementation header match the functions actually defined at those locations, e.g., the misattribution of a range to p521_fe_impl_set_int? A consistency check of all such citations would prevent further errors."
    why: "The discrepancy context shows an existing misattributed citation, suggesting a broader documentation-hygiene check is warranted."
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

A merged review note on `libsecp521r1` cites `p521/src/field_9x58_impl.h` lines `15-35` and lists `p521_fe_impl_set_int` as the symbol in that range.

## The issue

This is an objective line-range misattribution in a merged review note, not a runtime defect in `libsecp521r1`. In `p521/src/field_9x58_impl.h` at commit `5576d1da62415864b2046e0e208ad63f89d95258`, lines `15-35` cover p521_fe_impl_verify (line 19), p521_fe_impl_get_bounds (line 35) and do not contain `p521_fe_impl_set_int`; the actual definition of `p521_fe_impl_set_int` is at lines 192-196.

## Does it matter

Low impact. Reviewers and indexers following the review note cannot locate `p521_fe_impl_set_int` at `p521/src/field_9x58_impl.h` lines `15-35` and instead land on `p521_fe_impl_verify, p521_fe_impl_get_bounds`.

## What would fix it

Cite `p521/src/field_9x58_impl.h` lines 192-196 when referring to `p521_fe_impl_set_int`, or attribute lines `15-35` to `p521_fe_impl_verify, p521_fe_impl_get_bounds`.

## Words I introduce

None.

## Method

1. Read `graveyard/GRV-086894.md` line 46 and extracted the `PIN-EXT-ext-libsecp521r1` citation (`p521/src/field_9x58_impl.h` lines `15-35`, symbol `p521_fe_impl_set_int`).
2. Verified `git hash-object` on `p521/src/field_9x58_impl.h` at commit `5576d1da62415864b2046e0e208ad63f89d95258` matches blob `9add48b40288726187fb58d64249f0a3587b246b`.
3. Audited `p521/src/field_9x58_impl.h` lines `15-35` (p521_fe_impl_verify (line 19), p521_fe_impl_get_bounds (line 35)) and checked the full repository at commit `5576d1da62415864b2046e0e208ad63f89d95258`.

## Task Question (TASK-108384)

The provided source excerpts do not contain the definition or body of p521_fe_cmov, so its behavior for flag values outside {0, 1} when VERIFY is off cannot be determined from the given material. The excerpts only reference p521_fe_impl_verify, p521_fe_impl_get_bounds, and p521_fe_impl_set_int in the field implementation header, none of which is p521_fe_cmov. Any claim about its constant-time masking behavior for out-of-range flags would require the actual cmov implementation, which was not supplied.

