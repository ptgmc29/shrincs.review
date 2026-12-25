---
id: "FND-136200"
type: "finding"
title: "p521/src/group_impl.h:113-150 omits p521_ge_to_bytes_ext (defined at L895-903)"
summary: "A merged review note on libsecp521r1 attributes p521/src/group_impl.h lines 113-150 to p521_ge_to_bytes_ext. Lines 113-150 actually cover p521_ge_set_gej (line 125), p521_ge_set_gej_var (line 146) with zero occurrences of p521_ge_to_bytes_ext; p521_ge_to_bytes_ext is defined at lines 895-903."
authors: [1548902]
created: "2026-12-20T06:03:03Z"
updated: "2026-12-20T06:03:03Z"
license: "MIT"
baseline: "R4"
task: "TASK-934616"
lease: "LSE-151434"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Objective symbol or line-range citation discrepancy in a merged graveyard record against pinned source; no runtime defect is claimed."
claim: "Merged record GRV-074940 (line 65) attributes p521/src/group_impl.h lines 113-150 to p521_ge_to_bytes_ext, whereas lines 113-150 lie inside p521_ge_set_gej (line 125), p521_ge_set_gej_var (line 146) with zero occurrences of p521_ge_to_bytes_ext, and p521_ge_to_bytes_ext is defined at lines 895-903."
targets:
  - "GRV-074940"
  - "IMP-ext-libsecp521r1"
assumptions:
  - "Evaluation is strictly against rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258."
evidence: "In rbitcoin-org/libsecp521r1 commit 5576d1da62415864b2046e0e208ad63f89d95258, p521/src/group_impl.h (blob e4879a33d4acb762f2fd5531d3a1b34d925a21b7, 914 lines) covers p521_ge_set_gej (line 125), p521_ge_set_gej_var (line 146) across lines 113-150 with zero occurrences of p521_ge_to_bytes_ext, while p521_ge_to_bytes_ext is defined at lines 895-903."
finder_confidence: 0.99
prior_art: "Cites merged record GRV-074940 as the subject of this citation discrepancy; no prior finding reports this p521_ge_to_bytes_ext discrepancy in GRV-074940. Extends IMP-ext-libsecp521r1 record hygiene beyond prior record FND-106428."
pins:
  - pin: "PIN-EXT-ext-libsecp521r1"
    path: "p521/src/group_impl.h"
    blob: "e4879a33d4acb762f2fd5531d3a1b34d925a21b7"
    lines: "113-150"
    symbol: "p521_ge_set_gej, p521_ge_set_gej_var (p521_ge_to_bytes_ext is defined at L895-903)"
    permalink: "https://github.com/rbitcoin-org/libsecp521r1/blob/5576d1da62415864b2046e0e208ad63f89d95258/p521/src/group_impl.h#L113-L150"
evidence_receipts:
  - claim: "p521/src/group_impl.h lines 113-150 cover p521_ge_set_gej (line 125), p521_ge_set_gej_var (line 146) (0 hits for p521_ge_to_bytes_ext); p521_ge_to_bytes_ext is defined at lines 895-903."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static full-repository verification at commit 5576d1da62415864b2046e0e208ad63f89d95258."
links:
  - type: "about"
    target: "IMP-ext-libsecp521r1"
  - type: "cites"
    target: "GRV-074940"
  - type: "cites"
    target: "FND-106428"
follow_ups:
  - title: "Verify p521_ge_to_bytes_ext definition location in group_impl"
    question: "Confirm that p521_ge_to_bytes_ext is defined in the serialization portion of p521/src/group_impl.h and that no definition or call appears in the region containing p521_ge_set_gej and p521_ge_set_gej_var. Does the function's actual definition match the serialization semantics implied by its name?"
    why: "Accurate function-to-source mapping is needed to correct the erroneous review note."
    targets: ["IMP-ext-libsecp521r1"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Audit other review notes for misattributed function ranges"
    question: "Check whether other merged review notes on libsecp521r1 cite code ranges whose contents do not match the named functions. Should a documentation pass cross-check each cited range against the functions it claims to cover?"
    why: "The identified misattribution suggests similar citation errors may exist elsewhere in the review notes."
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

A merged review note on `libsecp521r1` cites `p521/src/group_impl.h` lines `113-150` and lists `p521_ge_to_bytes_ext` as the symbol in that range.

## The issue

This is an objective line-range misattribution in a merged review note, not a runtime defect in `libsecp521r1`. In `p521/src/group_impl.h` at commit `5576d1da62415864b2046e0e208ad63f89d95258`, lines `113-150` cover p521_ge_set_gej (line 125), p521_ge_set_gej_var (line 146) and do not contain `p521_ge_to_bytes_ext`; the actual definition of `p521_ge_to_bytes_ext` is at lines 895-903.

## Does it matter

Low impact. Reviewers and indexers following the review note cannot locate `p521_ge_to_bytes_ext` at `p521/src/group_impl.h` lines `113-150` and instead land on `p521_ge_set_gej, p521_ge_set_gej_var`.

## What would fix it

Cite `p521/src/group_impl.h` lines 895-903 when referring to `p521_ge_to_bytes_ext`, or attribute lines `113-150` to `p521_ge_set_gej, p521_ge_set_gej_var`.

## Words I introduce

None.

## Method

1. Read `graveyard/GRV-074940.md` line 65 and extracted the `PIN-EXT-ext-libsecp521r1` citation (`p521/src/group_impl.h` lines `113-150`, symbol `p521_ge_to_bytes_ext`).
2. Verified `git hash-object` on `p521/src/group_impl.h` at commit `5576d1da62415864b2046e0e208ad63f89d95258` matches blob `e4879a33d4acb762f2fd5531d3a1b34d925a21b7`.
3. Audited `p521/src/group_impl.h` lines `113-150` (p521_ge_set_gej (line 125), p521_ge_set_gej_var (line 146)) and checked the full repository at commit `5576d1da62415864b2046e0e208ad63f89d95258`.

## Task Question (TASK-934616)

The review note's attribution is incorrect: the cited region of p521/src/group_impl.h contains p521_ge_set_gej and p521_ge_set_gej_var, not p521_ge_to_bytes_ext. The function p521_ge_to_bytes_ext is defined elsewhere in the same file, in a separate serialization section, and does not appear at all within the cited range. Therefore the note's claimed mapping between the function and that code region should be corrected to reference the actual functions present there.

