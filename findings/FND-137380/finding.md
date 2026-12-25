---
id: "FND-137380"
type: "finding"
title: "src/p2mr/mod.rs:264-324 omits sign_shrincs (defined at L398-412)"
summary: "A merged finding on bdk-hashcover attributes src/p2mr/mod.rs lines 264-324 to sign_shrincs. Lines 264-324 actually cover sign_matching_keys (line 264) with zero occurrences of sign_shrincs; sign_shrincs is defined at lines 398-412."
authors: [1548902]
created: "2026-12-20T07:21:59Z"
updated: "2026-12-20T07:21:59Z"
license: "MIT"
baseline: "R4"
task: "TASK-935677"
lease: "LSE-153507"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "Objective symbol or line-range citation discrepancy in a merged finding record against pinned source; no runtime defect is claimed."
claim: "Merged record FND-047589 (line 26) attributes src/p2mr/mod.rs lines 264-324 to sign_shrincs, whereas lines 264-324 lie inside sign_matching_keys (line 264) with zero occurrences of sign_shrincs, and sign_shrincs is defined at lines 398-412."
targets:
  - "FND-047589"
  - "IMP-bdk-hashcover"
assumptions:
  - "Evaluation is strictly against SatoshiPortal/bdk-hashcover commit 30a15c6995f0318682f0fbda78baf60ad2d5305c."
evidence: "In SatoshiPortal/bdk-hashcover commit 30a15c6995f0318682f0fbda78baf60ad2d5305c, src/p2mr/mod.rs (blob c96086275f1d1e0e6af53d17aea50c12005951c6, 798 lines) covers sign_matching_keys (line 264) across lines 264-324 with zero occurrences of sign_shrincs, while sign_shrincs is defined at lines 398-412."
finder_confidence: 0.99
prior_art: "Cites merged record FND-047589 as the subject of this citation discrepancy; no prior finding reports this sign_shrincs discrepancy in FND-047589. Extends IMP-bdk-hashcover record hygiene beyond prior record FND-130543."
pins:
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "src/p2mr/mod.rs"
    blob: "c96086275f1d1e0e6af53d17aea50c12005951c6"
    lines: "264-324"
    symbol: "sign_matching_keys (sign_shrincs is defined at L398-412)"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/src/p2mr/mod.rs#L264-L324"
evidence_receipts:
  - claim: "src/p2mr/mod.rs lines 264-324 cover sign_matching_keys (line 264) (0 hits for sign_shrincs); sign_shrincs is defined at lines 398-412."
    pin_index: 0
    method: "source"
    result: "supports"
    limitations: "Static full-repository verification at commit 30a15c6995f0318682f0fbda78baf60ad2d5305c."
links:
  - type: "about"
    target: "IMP-bdk-hashcover"
  - type: "cites"
    target: "FND-047589"
  - type: "cites"
    target: "FND-130543"
follow_ups:
  - title: "Verify corrected function attribution for sign_shrincs in bdk-hashcover finding"
    question: "Does the finding's technical analysis remain accurate when re-attributed to the lines 398-412 definition of sign_shrincs, or does the analysis text describe behavior specific to sign_matching_keys? A side-by-side comparison of the finding's claims against both function bodies would resolve this."
    why: "Confirming whether the misattribution is purely a citation error or also a substantive analytical error is needed to close out the discrepancy."
    targets: ["IMP-bdk-hashcover"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
  - title: "Audit remaining bdk-hashcover findings for function-range citation accuracy"
    question: "Do other findings in the merged report cite line ranges whose endpoints match the actual definition sites of the named functions in src/p2mr/mod.rs? A consistency check of each cited range against the corresponding function definition would catch similar misattributions."
    why: "One confirmed range-to-function misattribution suggests the citation methodology may have produced other mismatches worth verifying."
    targets: ["IMP-bdk-hashcover"]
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

A merged finding on `bdk-hashcover` cites `src/p2mr/mod.rs` lines `264-324` and lists `sign_shrincs` as the symbol in that range.

## The issue

This is an objective line-range misattribution in a merged finding, not a runtime defect in `bdk-hashcover`. In `src/p2mr/mod.rs` at commit `30a15c6995f0318682f0fbda78baf60ad2d5305c`, lines `264-324` cover sign_matching_keys (line 264) and do not contain `sign_shrincs`; the actual definition of `sign_shrincs` is at lines 398-412.

## Does it matter

Low impact. Reviewers and indexers following the finding cannot locate `sign_shrincs` at `src/p2mr/mod.rs` lines `264-324` and instead land on `sign_matching_keys`.

## What would fix it

Cite `src/p2mr/mod.rs` lines 398-412 when referring to `sign_shrincs`, or attribute lines `264-324` to `sign_matching_keys`.

## Words I introduce

None.

## Method

1. Read `findings/FND-047589/finding.md` line 26 and extracted the `PIN-EXT-ext-bdk-hashcover` citation (`src/p2mr/mod.rs` lines `264-324`, symbol `sign_shrincs`).
2. Verified `git hash-object` on `src/p2mr/mod.rs` at commit `30a15c6995f0318682f0fbda78baf60ad2d5305c` matches blob `c96086275f1d1e0e6af53d17aea50c12005951c6`.
3. Audited `src/p2mr/mod.rs` lines `264-324` (sign_matching_keys (line 264)) and checked the full repository at commit `30a15c6995f0318682f0fbda78baf60ad2d5305c`.

## Task Question (TASK-935677)

The merged finding on bdk-hashcover misattributes the code range spanning lines 264-324 to sign_shrincs, but that range actually covers sign_matching_keys, which begins at line 264, and contains zero occurrences of sign_shrincs. The function sign_shrincs is instead defined at lines 398-412. Any analysis, description, or citation in the finding that relies on the lines 264-324 range therefore describes sign_matching_keys, not sign_shrincs, and the finding's attribution should be corrected accordingly.

