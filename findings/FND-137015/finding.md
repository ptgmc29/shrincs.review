---
id: "FND-137015"
type: "finding"
title: "p521/src/scalar_impl.h:617-644 omits p521_hgcd_cmp (defined at L646-652)"
summary: "A merged review note on libsecp521r1 attributes p521/src/scalar_impl.h lines 617-644 to p521_hgcd_cmp. Lines 617-644 actually cover p521_hgcd_bitlen (line 617), p521_hgcd_rshift64 (line 633) with zero occurrences of p521_hgcd_cmp; p521_hgcd_cmp is defined at lines 646-652."
authors: [1548902]
created: "2026-12-20T07:08:43Z"
updated: "2026-12-20T07:08:43Z"
license: "MIT"
baseline: "R4"
task: "TASK-108702"
lease: "LSE-153096"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Objective symbol or line-range citation discrepancy in a merged graveyard record against pinned source; no runtime defect is claimed."
claim: "Merged record GRV-073361 (line 134) attributes p521/src/scalar_impl.h lines 617-644 to p521_hgcd_cmp, whereas lines 617-644 lie inside p521_hgcd_bitlen (line 617), p521_hgcd_rshift64 (line 633) with zero occurrences of p521_hgcd_cmp, and p521_hgcd_cmp is defined at lines 646-652."
targets:
  - "GRV-073361"
  - "IMP-ext-libsecp521r1"
assumptions:
  - "Evaluation is strictly against rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "In rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, p521/src/scalar_impl.h (blob 8278df4baf268279963cdadd4825db7f699ccb2d, 885 lines) covers p521_hgcd_bitlen (line 617), p521_hgcd_rshift64 (line 633) across lines 617-644 with zero occurrences of p521_hgcd_cmp, while p521_hgcd_cmp is defined at lines 646-652."
finder_confidence: 0.99
prior_art: "Cites merged record GRV-073361 as the subject of this citation discrepancy; no prior finding reports this p521_hgcd_cmp discrepancy in GRV-073361. Extends IMP-ext-libsecp521r1 record hygiene beyond prior record FND-106428."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/scalar_impl.h"
    blob: "8278df4baf268279963cdadd4825db7f699ccb2d"
    lines: "617-644"
    symbol: "p521_hgcd_bitlen, p521_hgcd_rshift64 (p521_hgcd_cmp is defined at L646-652)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/scalar_impl.h#L617-L644"
evidence_receipts:
  - claim: "p521/src/scalar_impl.h lines 617-644 cover p521_hgcd_bitlen (line 617), p521_hgcd_rshift64 (line 633) (0 hits for p521_hgcd_cmp); p521_hgcd_cmp is defined at lines 646-652."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static full-repository verification at commit 5576d1da62415864b2046e0e208ad63f89d95258."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-073361"
  - type: "cites"
    target: "FND-106428"
follow_ups:
  - title: "Locate magnitude invariants for safegcd field implementation callers"
    question: "Which functions in the field safegcd implementation document or enforce magnitude invariants on r after carry propagation into r[1], and what values do they guarantee? A documentation pass should identify the relevant invariant comments without modifying code."
    why: "The excerpts lack any magnitude-invariant code or comments, so the original question cannot be answered without locating the actual normalization logic."
    targets: ["IMP-ext-libsecp521r1"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Verify hgcd helper attribution in scalar implementation review notes"
    question: "Do the review notes correctly attribute the helper functions in the scalar implementation, given that the region containing p521_hgcd_bitlen and p521_hgcd_rshift64 was attributed to p521_hgcd_cmp? A citation-consistency check should confirm each function's actual location."
    why: "The discrepancy context shows a misattributed line range, and correcting the citation improves documentation accuracy."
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

A merged review note on `libsecp521r1` cites `p521/src/scalar_impl.h` lines `617-644` and lists `p521_hgcd_cmp` as the symbol in that range.

## The issue

This is an objective line-range misattribution in a merged review note, not a runtime defect in `libsecp521r1`. In `p521/src/scalar_impl.h` at commit `5576d1da62415864b2046e0e208ad63f89d95258`, lines `617-644` cover p521_hgcd_bitlen (line 617), p521_hgcd_rshift64 (line 633) and do not contain `p521_hgcd_cmp`; the actual definition of `p521_hgcd_cmp` is at lines 646-652.

## Does it matter

Low impact. Reviewers and indexers following the review note cannot locate `p521_hgcd_cmp` at `p521/src/scalar_impl.h` lines `617-644` and instead land on `p521_hgcd_bitlen, p521_hgcd_rshift64`.

## What would fix it

Cite `p521/src/scalar_impl.h` lines 646-652 when referring to `p521_hgcd_cmp`, or attribute lines `617-644` to `p521_hgcd_bitlen, p521_hgcd_rshift64`.

## Words I introduce

None.

## Method

1. Read `graveyard/GRV-073361.md` line 134 and extracted the `PIN-EXT-ext-libsecp521r1` citation (`p521/src/scalar_impl.h` lines `617-644`, symbol `p521_hgcd_cmp`).
2. Verified `git hash-object` on `p521/src/scalar_impl.h` at commit `5576d1da62415864b2046e0e208ad63f89d95258` matches blob `8278df4baf268279963cdadd4825db7f699ccb2d`.
3. Audited `p521/src/scalar_impl.h` lines `617-644` (p521_hgcd_bitlen (line 617), p521_hgcd_rshift64 (line 633)) and checked the full repository at commit `5576d1da62415864b2046e0e208ad63f89d95258`.

## Task Question (TASK-108702)

The provided source excerpts do not include any code showing caller wrappers setting r->magnitude to a value of 2 or greater after the carry addition into r[1], so the claim cannot be confirmed from the given material. The only excerpt content concerns the hgcd helper functions in the scalar implementation, where the merged review note misattributes the region containing p521_hgcd_bitlen and p521_hgcd_rshift64 to p521_hgcd_cmp, which is actually defined later. No magnitude invariants or post-carry normalization logic appears in the excerpts, so any statement about callers guaranteeing r->magnitude >= 2 would be unsupported fabrication.

