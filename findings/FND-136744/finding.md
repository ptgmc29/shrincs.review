---
id: "FND-136744"
type: "finding"
title: "p521/src/group_impl.h:279-302 omits p521_ge_set_xo_var (defined at L304-310)"
summary: "A merged review note on libsecp521r1 attributes p521/src/group_impl.h lines 279-302 to p521_ge_set_xo_var. Lines 279-302 actually cover p521_curve_rhs (line 279), p521_ge_impl_set_xo_var (line 290) with zero occurrences of p521_ge_set_xo_var; p521_ge_set_xo_var is defined at lines 304-310."
authors: [1548902]
created: "2026-12-20T06:44:20Z"
updated: "2026-12-20T06:44:20Z"
license: "MIT"
baseline: "R4"
task: "TASK-108159"
lease: "LSE-152469"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Objective symbol or line-range citation discrepancy in a merged graveyard record against pinned source; no runtime defect is claimed."
claim: "Merged record GRV-079998 (line 62) attributes p521/src/group_impl.h lines 279-302 to p521_ge_set_xo_var, whereas lines 279-302 lie inside p521_curve_rhs (line 279), p521_ge_impl_set_xo_var (line 290) with zero occurrences of p521_ge_set_xo_var, and p521_ge_set_xo_var is defined at lines 304-310."
targets:
  - "GRV-079998"
  - "IMP-ext-libsecp521r1"
assumptions:
  - "Evaluation is strictly against rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "In rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, p521/src/group_impl.h (blob e4879a33d4acb762f2fd5531d3a1b34d925a21b7, 914 lines) covers p521_curve_rhs (line 279), p521_ge_impl_set_xo_var (line 290) across lines 279-302 with zero occurrences of p521_ge_set_xo_var, while p521_ge_set_xo_var is defined at lines 304-310."
finder_confidence: 0.99
prior_art: "Cites merged record GRV-079998 as the subject of this citation discrepancy; no prior finding reports this p521_ge_set_xo_var discrepancy in GRV-079998. Extends IMP-ext-libsecp521r1 record hygiene beyond prior record FND-106428."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "279-302"
    symbol: "p521_curve_rhs, p521_ge_impl_set_xo_var (p521_ge_set_xo_var is defined at L304-310)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L279-L302"
evidence_receipts:
  - claim: "p521/src/group_impl.h lines 279-302 cover p521_curve_rhs (line 279), p521_ge_impl_set_xo_var (line 290) (0 hits for p521_ge_set_xo_var); p521_ge_set_xo_var is defined at lines 304-310."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static full-repository verification at commit 5576d1da62415864b2046e0e208ad63f89d95258."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-079998"
  - type: "cites"
    target: "FND-106428"
follow_ups:
  - title: "Locate p521_fe_impl_add source for aliasing and magnitude documentation"
    question: "Can the implementation of p521_fe_impl_add be excerpted to document whether it supports r == a and how it tracks output magnitude? This would confirm the in-place self-doubling behavior claimed in the task."
    why: "The task question cannot be answered without the actual field addition implementation, which is absent from the provided excerpts."
    targets: ["IMP-ext-libsecp521r1"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Verify group_impl citation range against actual function boundaries"
    question: "Does the merged review note's attribution of the 279-302 range to p521_ge_set_xo_var need correction, given that range contains p521_curve_rhs and p521_ge_impl_set_xo_var? A documentation-only check of the cited function boundaries would resolve the discrepancy."
    why: "The excerpt shows a concrete citation mismatch that affects documentation accuracy for the group implementation file."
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

A merged review note on `libsecp521r1` cites `p521/src/group_impl.h` lines `279-302` and lists `p521_ge_set_xo_var` as the symbol in that range.

## The issue

This is an objective line-range misattribution in a merged review note, not a runtime defect in `libsecp521r1`. In `p521/src/group_impl.h` at commit `5576d1da62415864b2046e0e208ad63f89d95258`, lines `279-302` cover p521_curve_rhs (line 279), p521_ge_impl_set_xo_var (line 290) and do not contain `p521_ge_set_xo_var`; the actual definition of `p521_ge_set_xo_var` is at lines 304-310.

## Does it matter

Low impact. Reviewers and indexers following the review note cannot locate `p521_ge_set_xo_var` at `p521/src/group_impl.h` lines `279-302` and instead land on `p521_curve_rhs, p521_ge_impl_set_xo_var`.

## What would fix it

Cite `p521/src/group_impl.h` lines 304-310 when referring to `p521_ge_set_xo_var`, or attribute lines `279-302` to `p521_curve_rhs, p521_ge_impl_set_xo_var`.

## Words I introduce

None.

## Method

1. Read `graveyard/GRV-079998.md` line 62 and extracted the `PIN-EXT-ext-libsecp521r1` citation (`p521/src/group_impl.h` lines `279-302`, symbol `p521_ge_set_xo_var`).
2. Verified `git hash-object` on `p521/src/group_impl.h` at commit `5576d1da62415864b2046e0e208ad63f89d95258` matches blob `e4879a33d4acb762f2fd5531d3a1b34d925a21b7`.
3. Audited `p521/src/group_impl.h` lines `279-302` (p521_curve_rhs (line 279), p521_ge_impl_set_xo_var (line 290)) and checked the full repository at commit `5576d1da62415864b2046e0e208ad63f89d95258`.

## Task Question (TASK-108159)

The provided source excerpts do not contain the implementation of p521_fe_impl_add, so its handling of in-place self-doubling (r == a) and magnitude tracking cannot be verified from the given material. The excerpts only describe a citation discrepancy in group_impl, where a review note attributes lines 279-302 to p521_ge_set_xo_var while that range actually contains p521_curve_rhs and p521_ge_impl_set_xo_var, with p521_ge_set_xo_var defined at lines 304-310. No field-arithmetic code for p521_fe_impl_add is included, so no factual claim about its aliasing behavior or magnitude propagation is supportable here.

